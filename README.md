# PDF Watermark Tool

Add a diagonal Space Grotesk watermark to PDF files. Watermarked files are
tagged with a `/Watermarked` metadata flag, so re-running **skips files that
already have a watermark** instead of stacking another one on top.

## Setup

Requires [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`).

```bash
uv sync          # creates the env and installs deps (downloads Python if needed)
```

All commands run inside the project env via `uv run …` — no manual venv activation.

## Usage

```bash
# Single folder: ./pdfs -> ./outputs (originals kept)
uv run pdf-watermark

# Recursive, in-place (⚠️ replaces originals)
uv run recur-watermark <folder> [watermark_text]
uv run recur-watermark ./docs "CONFIDENTIAL"
```

Already-watermarked PDFs are detected via metadata and skipped automatically.

## Configuration

Edit the constants at the top of `pdf_watermark.py` / `recur_watermark.py`:

| Constant | Meaning | Example |
|----------|---------|---------|
| `WATERMARK_TEXT` | Text to stamp | `"Roger Fan"` |
| `FONT_NAME` | Weight: Light/Regular/Medium/SemiBold/Bold | `"Space Grotesk Medium"` |
| `FONT_SIZE` | Text size | `170` |
| `WATERMARK_OPACITY` | Transparency 0.0–1.0 | `0.06` |
| `WATERMARK_ANGLE` | Rotation (degrees) | `55` |
| `COLOR` | Text color | `colors.grey` |

Position is the `c.translate(x, y)` call inside `create_watermark()`.

## Fonts

Static font files live in `fonts/` and ship with the repo, so the watermark
scripts work out of the box. To regenerate them from the Space Grotesk variable
font:

```bash
uv run generate-fonts
```

It searches for the variable font in this order, using the first one found:

1. `$SPACE_GROTESK_VF` (explicit override)
2. macOS user fonts (`~/Library/Fonts/`)
3. common Linux paths (`/usr/share/fonts/...`, `~/.local/share/fonts/`)
4. the copy bundled in `fonts/` (always present, so this never fails)

## Project structure

```
pdf-watermark/
├── fonts/                 # static weights + bundled variable font
├── pdf_watermark.py       # single-folder mode
├── recur_watermark.py     # recursive in-place mode
├── generate_fonts.py      # regenerate static fonts
├── pyproject.toml         # metadata + deps
└── uv.lock                # pinned versions (commit this)
```

## License

Utility script. Space Grotesk is licensed under the SIL Open Font License.
Libraries: pypdf, ReportLab, fontTools.
