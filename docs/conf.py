import os
import tomllib
from pathlib import Path
from urllib.parse import urlsplit

project = "RPIO Screw Detection"
release = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text())["project"]["version"]
extensions = ["sphinx.ext.autodoc", "myst_parser", "notfound.extension", "sphinx_rtd_theme"]
html_theme = "sphinx_rtd_theme"
html_theme_options = {"collapse_navigation": False}
html_baseurl = os.environ.get("CI_PAGES_URL", "")
notfound_urls_prefix = urlsplit(html_baseurl or "/").path.rstrip("/") + "/"
exclude_patterns = ["_build", "paper/**", "slides/**", "talks/**", "evaluation/**", "trustworthiness_specs/**"]
