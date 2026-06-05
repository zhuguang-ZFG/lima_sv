## Stack

- **Python 3.6+** — no pyproject.toml; plain `requirements.txt`
- **requests** — HTTP fetching from kvenjoy.com
- **beautifulsoup4 + lxml** — HTML parsing for font link discovery
- **colorama** — terminal output coloring
- **tkinter** (stdlib) — GUI via `font_downloader_gui.py`

## Layout

- `font_downloader.py` — CLI entry point; `FontDownloader` class with ThreadPoolExecutor-based concurrent downloads
- `font_downloader_gui.py` — tkinter GUI; imports `FontDownloader` from the CLI module
- `enhanced_font_downloader.py`, `direct_kvenjoy_downloader.py`, `deep_font_miner.py`, etc. — alternate/experimental downloader scripts
- `download_fonts.sh` / `download_fonts.bat` — convenience wrapper scripts that pip-install deps then run the CLI or GUI
- `requirements.txt` — only dependency manifest
- `fonts/`, `kvenjoy_fonts/`, `dfm_output/` — download output directories (gitignored / transient)
- `docs/` — sparse; contains `superpowers/plans/` and `superpowers/specs/`
- `tools/` — unrelated (Apache Maven, Microsoft JDK)

## Commands

```
# Install deps
pip install -r requirements.txt

# CLI — download all fonts
python font_downloader.py

# CLI — list only (no download)
python font_downloader.py --list-only

# CLI — custom output dir and concurrency
python font_downloader.py --output my_fonts --workers 10

# GUI
python font_downloader_gui.py

# Wrapper (Unix) — handles pip install + run
./download_fonts.sh [--gui | --list-only | --output DIR | --workers N]

# Wrapper (Windows)
download_fonts.bat [--gui | --list-only | --output DIR | --workers N]
```

## Conventions

- Shebang: `#!/usr/bin/env python3` on all project `.py` files
- Coding declaration: `# -*- coding: utf-8 -*-` at line 2
- Type hints used (`List`, `Dict`, `Optional` from `typing`)
- Class-based architecture — main logic in classes with docstrings, then `if __name__ == "__main__"` guard at bottom

## Watch out for

- **No tests** — no test runner, no test files, no test directory. Every change is manual-verify only.
- **No lint/format config** — no `.pylintrc`, `.flake8`, `pyproject.toml`, or `.editorconfig` at project level.
- **Flat root** — all Python scripts live at the repo root, no `src/` directory. New scripts go in root unless you restructure.
- **requirements.txt is the only dependency source** — no lockfile, no virtualenv marker. Pin new deps there.
