"""Prepare the native LuaLaTeX renderer, Gotham theme and renderer provenance."""

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys

from chartgen.style import Style, STYLE_DIR


ROOT = Path(__file__).resolve().parent
# The ablation heatmap needs one commit on top of the statistical-chart patch: a theme token for the
# luminance below which cell values are drawn light (PLOTTING.md).
CELL_TEXT_COMMIT = "f22c500fd22cb4022abf88904d6c151d8243d8ef"
LABEL_WRAP_PATCH_SHA256 = "42a40b94ec1fe6c421059761ec2f5fe6eb911f7c458dff6e493e3c52cc63f341"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=Path, required=True)
    parser.add_argument("--renderer-provenance", type=Path, required=True)
    args = parser.parse_args()
    module = args.module.resolve(strict=True)
    renderer = json.loads(args.renderer_provenance.read_text())
    wrap_patch = renderer.get("local_patch", {})
    if (renderer["base_commit"] != "b38c992fe7f5edcdfad99cad558517b9b8f3febb" or
            renderer["patch_sha256"] != "ab3808d0cb45c0330dfde9c90a03fc4eb17be7cffca5fca5ffd3e4cdd8dc713b" or
            [c["commit"] for c in renderer.get("additional_commits", [])] != [CELL_TEXT_COMMIT] or
            wrap_patch.get("applied_to") != CELL_TEXT_COMMIT or
            wrap_patch.get("sha256") != LABEL_WRAP_PATCH_SHA256 or
            digest(args.renderer_provenance.parent / wrap_patch["file"]) != LABEL_WRAP_PATCH_SHA256 or
            renderer["native_sha256"] != digest(module)):
        raise ValueError("Expected the statistical-chart renderer with heatmap cell text and label wrapping, "
                         "and its matching build identity")
    if any(c in str(module) for c in "{}%#\\&~^$"):
        raise ValueError("The LuaTeX module path contains TeX special characters")
    fonts = ROOT / "include/fonts"
    figures = ROOT / "figures"
    style_path = figures / "projected-chart.css"
    style_path.write_text(f'@import "{STYLE_DIR / "plain.css"}";\n'
                          ':root { --label-size: 13; --category-label-gap: 16; '
                          '--category-label-max: 0.3; --category-label-lines: 2; '
                          '--cell-text-light-below: 0.3; }\n'
                          '.prose { font-family: "Gotham Book"; font-size: 13; }\n')
    theme = Style(str(style_path)).to_theme()
    theme["font_family"] = "Gotham Book"
    theme_path = figures / "projected-chart.theme.json"
    theme_path.write_text(json.dumps(theme, indent=2) + "\n")
    distribution_style = figures / "distribution-chart.css"
    distribution_style.write_text(f'@import "{STYLE_DIR / "plain.css"}";\n'
                                  ':root { --label-size: 16; --category-label-gap: 16; }\n'
                                  '.prose { font-family: "Gotham Book"; font-size: 16; }\n')
    distribution_theme = Style(str(distribution_style)).to_theme()
    distribution_theme["font_family"] = "Gotham Book"
    distribution_path = figures / "distribution-chart.theme.json"
    distribution_path.write_text(json.dumps(distribution_theme, indent=2) + "\n")
    (ROOT / "chartgen-runtime.tex").write_text(
        r"\chartgenset{route=lua,module=" + str(module) + "}\n")
    manifest = {
        "input_sha256": digest(ROOT / "campaign/run-manifest.json"),
        "impact_provenance_sha256": digest(ROOT / "impact/provenance.json"),
        "latency_provenance_sha256": digest(ROOT / "latency/provenance.json"),
        "python": sys.executable,
        "chartgen_version": importlib.metadata.version("chartgen"),
        "native_binding": str(module), "native_sha256": digest(module),
        "renderer_source": renderer,
        "backend": "latex", "stage": "data-preparation",
        "measurement_engine": "LuaLaTeX (in-document)",
        "font_family": "Gotham Book",
        "font_sha256": {p.name: digest(p) for p in sorted(fonts.glob("Gotham-*.ttf"))},
        "stylesheet_sha256": digest(style_path), "theme_sha256": digest(theme_path),
        "distribution_stylesheet_sha256": digest(distribution_style),
        "distribution_theme_sha256": digest(distribution_path),
        "adapter_sha256": {n: digest(ROOT / n) for n in ("chartgen.sty", "chartgen.lua")},
        "preparation_sha256": digest(Path(__file__)),
        "charts": [{"id": name, "status": "prepared-for-latex"}
                   for name in ("campaign-categories", "campaign-classes-1", "campaign-classes-2",
                                "latency-ecdf", "latency-witness-median", "latency-witness-p95",
                                "ablation-survival", "ablation-capability")],
    }
    (figures / "figure-provenance.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
