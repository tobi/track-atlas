# The Python environment exactly as uv.lock pins it (uv2nix).
{
  inputs,
  pkgs,
  lib,
  root,
}:
let
  workspace = inputs.uv2nix.lib.workspace.loadWorkspace { workspaceRoot = root; };

  # cairocffi (under cairosvg, the poster renderer) dlopens libcairo by name.
  nativeLibraries = _final: prev: {
    cairocffi = prev.cairocffi.overrideAttrs (old: {
      postInstall = (old.postInstall or "") + ''
        substituteInPlace "$out"/lib/python*/site-packages/cairocffi/__init__.py \
          --replace-fail "'libcairo.so.2'" "'${lib.getLib pkgs.cairo}/lib/libcairo.so.2'" \
          --replace-fail "'libcairo.2.dylib'" "'${lib.getLib pkgs.cairo}/lib/libcairo.2.dylib'"
      '';
    });
  };

  pythonSet =
    (pkgs.callPackage inputs.pyproject-nix.build.packages { python = pkgs.python312; }).overrideScope
      (
        lib.composeManyExtensions [
          inputs.pyproject-build-systems.overlays.wheel
          (workspace.mkPyprojectOverlay { sourcePreference = "wheel"; })
          nativeLibraries
        ]
      );
in
pythonSet.mkVirtualEnv "track-atlas-env" workspace.deps.default
