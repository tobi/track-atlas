/* Track Atlas viewer: a world map of every circuit with a live preview of the
   outline and corners, a quality ledger card per circuit, and filters. */
import { LitElement, html, nothing } from "https://esm.sh/lit@3.2.1";
import L from "https://esm.sh/leaflet@1.9.4";
import { FLAGS, TIERS, cornerName, km, m1, place, tierOf, turnCode } from "./lib.js";

class Light extends LitElement { createRenderRoot() { return this; } }

const TIER_HEX = { survey: "#2dd4bf", measured: "#60a5fa", coarse: "#a78bfa", traced: "#6b7280" };
const DIR_HEX = { left: "#7dd3fc", right: "#fbbf24" };
const DIM_MAX = { geometry: 40, naming: 30, placement: 15, layers: 15 };
const DIM_LABEL = { geometry: "Geometry", naming: "Names", placement: "Placement", layers: "Layers" };
const ll = (c) => [c[1], c[0]];

const bestLayout = (a) => a.layouts.reduce((b, l) =>
  (l.measured && l.ce95_m != null && (!b.measured || b.ce95_m == null || l.ce95_m < b.ce95_m) ? l : b), a.layouts[0]);
const tierHex = (s) => TIER_HEX[tierOf(s).id] || TIER_HEX.traced;

export class AtlasViewer extends Light {
  static properties = { data: { state: true }, q: { state: true }, tier: { state: true }, sort: { state: true },
                        sel: { state: true }, layoutId: { state: true }, loadError: { state: true }, ready: { state: true } };
  constructor() {
    super();
    this.q = ""; this.tier = "all"; this.sort = "quality";
    this.sel = null; this.layoutId = null; this.loadError = null; this.ready = false;
    fetch("atlas.json").then((r) => r.json()).then((d) => (this.data = d));
  }

  firstUpdated() {
    const el = this.querySelector("#vmap");
    this.map = L.map(el, { zoomControl: false, worldCopyJump: true, minZoom: 2, zoomSnap: 0.5, attributionControl: true });
    L.control.zoom({ position: "bottomright" }).addTo(this.map);
    L.control.scale({ position: "bottomleft", imperial: false, maxWidth: 160 }).addTo(this.map);
    this.bases = {
      dark: L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        { maxZoom: 21, maxNativeZoom: 16, attribution: "Basemap © Esri, HERE, Garmin, © OpenStreetMap contributors" }),
      satellite: L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        { maxZoom: 21, maxNativeZoom: 19, attribution: "Imagery © Esri (view only, never traced)" }),
    };
    this.baseId = "dark";
    this.bases.dark.addTo(this.map);
    this.markerGroup = L.layerGroup().addTo(this.map);
    this.preview = null;
    this.markers = new Map();
    this.map.setView([28, 8], 2.4);
    this.ready = true;
    this.drawMarkers();
    this.requestUpdate();
  }

  disconnectedCallback() { super.disconnectedCallback(); this.map?.remove(); this.map = null; }

  drawMarkers() {
    if (!this.map || !this.data) return;
    this.markerGroup.clearLayers();
    this.markers.clear();
    for (const a of this.data) {
      if (a.lat == null || a.lon == null) continue;
      const s = bestLayout(a);
      const m = L.circleMarker([a.lat, a.lon], {
        radius: 6, color: "#0a0d11", weight: 2, fillColor: tierHex(s), fillOpacity: 0.95,
      }).bindTooltip(`${a.name} · score ${a.quality?.score?.toFixed?.(0) ?? "—"}`, { direction: "top", className: "tip" });
      m.on("click", () => this.select(a.slug));
      m.addTo(this.markerGroup);
      this.markers.set(a.slug, m);
    }
    this.highlight();
  }

  highlight() {
    for (const [slug, m] of this.markers || []) {
      m.setStyle({ radius: slug === this.sel ? 9 : 6, weight: slug === this.sel ? 3 : 2,
                   color: slug === this.sel ? "#ffffff" : "#0a0d11" });
    }
  }

  setBase(id) {
    if (!this.map || id === this.baseId) return;
    this.map.removeLayer(this.bases[this.baseId]);
    this.bases[id].addTo(this.map).bringToBack();
    this.baseId = id;
  }

  async select(slug) {
    const a = this.data?.find((x) => x.slug === slug);
    if (!a) return;
    const lo = bestLayout(a);
    this.sel = slug;
    this.layoutId = lo.id;
    this.loadError = null;
    this.highlight();
    await this.drawPreview(a);
  }

  async setLayout(id) {
    const a = this.data?.find((x) => x.slug === this.sel);
    if (!a) return;
    this.layoutId = id;
    await this.drawPreview(a);
  }

  async drawPreview(a) {
    if (!this.map || !this.layoutId) return;
    if (this.preview) this.map.removeLayer(this.preview);
    const g = L.layerGroup().addTo(this.map);
    this.preview = g;
    const lo = a.layouts.find((l) => l.id === this.layoutId) || a.layouts[0];
    const base = `geojson/${a.slug}_${lo.id}`;
    let gj = null;
    try {
      const r = await fetch(`${base}.geojson`);
      if (r.ok) gj = await r.json();
    } catch { /* handled below */ }
    if (!gj) { this.loadError = "Could not load this layout's geometry."; return; }
    if (this.sel !== a.slug || this.layoutId !== lo.id) return;   // a newer selection won

    const outline = gj.features.find((f) => f.properties?.role === "outline");
    if (outline) {
      const line = L.polyline(outline.geometry.coordinates.map(ll), {
        color: "#0b0f14", weight: 7, opacity: 0.7, interactive: false }).addTo(g);
      L.polyline(outline.geometry.coordinates.map(ll), {
        color: tierHex(lo), weight: 3, opacity: 0.95, interactive: false }).addTo(g);
      this.map.flyToBounds(line.getBounds(), { paddingTopLeft: [40, 40], paddingBottomRight: [40, 180], maxZoom: 16, duration: 0.7 });
    }

    if (lo.measured) {
      try {
        const r = await fetch(`${base}.surface.geojson`);
        if (r.ok) {
          const surf = await r.json();
          for (const f of surf.features || []) {
            const role = f.properties?.role;
            if (role === "edge_left" || role === "edge_right") {
              L.geoJSON(f, { style: { color: "#f4f1e8", weight: 1.3, opacity: 0.75 }, interactive: false }).addTo(g);
            } else if (role === "surface") {
              L.geoJSON(f, { style: { stroke: false, fillColor: "#ffffff", fillOpacity: 0.1 }, interactive: false }).addTo(g);
            }
          }
        }
      } catch { /* surface is optional */ }
    }

    const labels = lo.corners > 0 && lo.corners <= 40;
    for (const f of gj.features.filter((f) => f.properties?.role === "corner")) {
      const p = f.properties || {}, at = f.geometry.coordinates;
      const cm = L.circleMarker(ll(at), {
        radius: 4.5, color: "#0a0d11", weight: 1.5, fillColor: DIR_HEX[p.direction] || "#94a3b8", fillOpacity: 1,
      });
      const code = p.code ? `T${p.code}` : (p.id || "").toUpperCase();
      const name = p.display && p.display !== code ? `${code} · ${p.display}` : code;
      cm.bindTooltip(name, { direction: "top", className: "tip" });
      cm.on("click", () => cm.openTooltip?.());
      cm.addTo(g);
      if (labels) {
        const icon = L.divIcon({ className: "", iconSize: null,
          html: `<div class="pin vpin ${p.direction || ""}">${code}</div>` });
        L.marker(ll(at), { icon, keyboard: false, interactive: false }).addTo(g);
      }
    }
  }

  view() {
    const q = this.q.toLowerCase().trim();
    let xs = (this.data || []).filter((a) => {
      const s = bestLayout(a), t = tierOf(s).id;
      if (this.tier === "measured" && !s.measured) return false;
      if (this.tier === "traced" && s.measured) return false;
      if (this.tier === "survey" && t !== "survey") return false;
      if (!q) return true;
      const hay = [a.name, a.slug, a.country, a.locality, a.region, ...(a.aka || []), ...(a.series || [])].join(" ").toLowerCase();
      return q.split(/\s+/).every((w) => hay.includes(w));
    });
    const score = (a) => a.quality?.score ?? a.layouts[0]?.score ?? 0;
    const cmp = {
      quality: (a, b) => score(b) - score(a) || a.name.localeCompare(b.name),
      name: (a, b) => a.name.localeCompare(b.name),
      country: (a, b) => (a.country || "").localeCompare(b.country || "") || a.name.localeCompare(b.name),
    }[this.sort];
    return xs.sort(cmp);
  }

  side(a) {
    if (!this.data) return html`<div class="loading">Loading the atlas…</div>`;
    const all = this.data, checked = all.filter((a) => bestLayout(a).measured);
    const list = this.view();
    return html`
      <div class="vside-head">
        <div class="vsearch">
          <input type="search" placeholder="Search circuit, country, series…" .value=${this.q}
                 @input=${(e) => (this.q = e.target.value)}>
        </div>
        <div class="seg small">
          ${[["all", "All", all.length], ["measured", "Measured", checked.length],
             ["survey", "Survey", all.filter((a) => tierOf(bestLayout(a)).id === "survey").length],
             ["traced", "OSM trace", all.length - checked.length]].map(([id, label, n]) =>
            html`<button class=${this.tier === id ? "on" : ""} @click=${() => (this.tier = id)}>${label} <span>${n}</span></button>`)}
        </div>
        <label class="sort">Sort <select @change=${(e) => (this.sort = e.target.value)}>
          <option value="quality" ?selected=${this.sort === "quality"}>by quality depth</option>
          <option value="name" ?selected=${this.sort === "name"}>by name</option>
          <option value="country" ?selected=${this.sort === "country"}>by country</option>
        </select></label>
      </div>
      <div class="vlist">
        ${list.map((a) => {
          const s = bestLayout(a), t = tierOf(s), sc = a.quality?.score ?? s.score;
          const named = (a.quality?.driver ?? s.driver ?? 0), total = (a.quality?.corners ?? s.corners ?? 0);
          return html`<button class="vrow ${this.sel === a.slug ? "on" : ""}" @click=${() => this.select(a.slug)}>
            <span class="vdot" style="--c:${t.color}"></span>
            <span class="vrow-main">
              <span class="vname">${a.name}</span>
              <span class="vsub">${FLAGS(a.country)} ${place(a.locality, a.country)} · ${s.corners} corners${total ? ` · ${Math.round(100 * named / total)}% named` : ""}</span>
            </span>
            <span class="vscore" title="quality depth score">${sc != null ? Number(sc).toFixed(0) : "—"}</span>
          </button>`;
        })}
        ${list.length ? nothing : html`<p class="muted small" style="padding:12px 16px">No circuit matches.</p>`}
      </div>`;
  }

  card(a) {
    const lo = a.layouts.find((l) => l.id === this.layoutId) || bestLayout(a);
    const t = tierOf(lo);
    const q = a.quality;
    const dims = q?.dims || lo.dims || {};
    return html`
      <div class="vcard">
        <button class="vclose" title="Close" @click=${() => { this.sel = null; this.highlight();
          if (this.preview) { this.map.removeLayer(this.preview); this.preview = null; } }}>×</button>
        <p class="eyebrow">${FLAGS(a.country)} ${place(a.locality, a.region, a.country)}</p>
        <h2>${a.name}</h2>
        <div class="vcard-row">
          ${a.layouts.length > 1 ? html`<select @change=${(e) => this.setLayout(e.target.value)}>
              ${a.layouts.map((l) => html`<option value=${l.id} ?selected=${l.id === lo.id}>${l.name}</option>`)}</select>`
            : html`<span class="muted small">${lo.name}</span>`}
          <span class="tier" style="--c:${t.color}">${t.label}${lo.measured ? html` <b>${m1(lo.ce95_m)}</b>` : nothing}</span>
        </div>
        <div class="vcard-facts">
          <span>${km(lo.length_m)}</span><span>${lo.corners} corners</span>
          ${(a.series || []).map((x) => html`<span class="series">${x}</span>`)}
        </div>
        ${q ? html`
          <div class="vdims">
            ${Object.keys(DIM_MAX).map((k) => html`
              <div class="vdim" title="${DIM_LABEL[k]} ${dims[k] ?? 0} / ${DIM_MAX[k]}">
                <span>${DIM_LABEL[k]}</span>
                <span class="vbar"><i style="width:${Math.max(0, Math.min(100, ((dims[k] ?? 0) / DIM_MAX[k]) * 100))}%"></i></span>
                <b class="mono">${Number(dims[k] ?? 0).toFixed(0)}</b>
              </div>`)}
            <div class="vdim total"><span>Depth score</span><span></span><b class="mono">${Number(q.score).toFixed(0)} / 100</b></div>
          </div>
          ${q.gaps?.length ? html`<div class="vgaps"><h4>What is left</h4>
            <ul class="plain small">${q.gaps.slice(0, 6).map((g) => html`<li>${g}</li>`)}</ul></div>` : nothing}
        ` : nothing}
        ${this.loadError ? html`<p class="warn-text small">${this.loadError}</p>` : nothing}
        <a class="btn primary small-btn" href="#/${a.slug}/${lo.id}">Open the full track page →</a>
      </div>`;
  }

  render() {
    const a = this.sel ? this.data?.find((x) => x.slug === this.sel) : null;
    return html`
      <div class="viewer">
        <aside class="vside">
          ${this.side()}
          <div class="vside-foot muted small">${this.data ? `${this.data.length} circuits · one map · click any circuit for its outline, corners and quality ledger.` : ""}</div>
        </aside>
        <div class="vmain">
          <div id="vmap"></div>
          <div class="vmap-tools">
            <div class="seg small">
              <button class=${this.baseId === "dark" ? "on" : ""} @click=${() => { this.setBase("dark"); this.requestUpdate(); }}>Dark</button>
              <button class=${this.baseId === "satellite" ? "on" : ""} @click=${() => { this.setBase("satellite"); this.requestUpdate(); }} title="Esri World Imagery: viewing only, never traced">Satellite</button>
            </div>
          </div>
          ${a ? this.card(a) : html`<div class="vhint"><p>Pick a circuit on the map or in the list.</p></div>`}
          <div class="vlegend">
            ${TIERS.map((t) => html`<span><i style="background:${TIER_HEX[t.id]}"></i>${t.label}</span>`)}
          </div>
        </div>
      </div>`;
  }

  updated(ch) {
    if (this.ready && this.data && ch.has("data") && !this.sel) this.drawMarkers();
  }
}

customElements.define("atlas-viewer", AtlasViewer);
