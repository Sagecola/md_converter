# AGENTS.md - Markdown to Document Converter

## Project Overview

This is a Python tool that converts Markdown files to Word (.docx), PDF, or HTML documents using pandoc and typst. Single-file project with no package dependencies.

**Main script**: `md_converter.py`
**Templates**: `template.docx`, `template.typ`, `template.html.css`, `template.html.header`

## Build & Run Commands

```bash
# Run conversion (default: docx output)
python md_converter.py input.md docx

# Convert to PDF (requires typst installed)
python md_converter.py input.md pdf

# Convert to HTML
python md_converter.py input.md html

# Windows batch file (interactive)
convert_md.bat

# Package as exe (requires pyinstaller)
pip install pyinstaller
pyinstaller --onefile --name "md_converter" \
  --add-data "pandoc.exe;." \
  --add-data "template.docx;." \
  --add-data "template.typ;." \
  --add-data "template.html.css;." \
  --add-data "template.html.header;." \
  md_converter.py
```

## Testing

No automated tests exist. Manual testing workflow:

1. Edit `input.md` with test content
2. Run conversion for each format
3. Verify output files in same directory
4. Check pandoc/typst stderr for warnings

## External Dependencies

- **pandoc** - Required for all conversions. Must be in PATH or `pandoc.exe` in project dir.
- **typst** - Required only for PDF output. Install from https://github.com/typst/typst/releases
- **Python 3.x** - No pip packages required

## Code Style Guidelines

### Imports
- Standard library only: `subprocess`, `os`, `sys`
- Import order: stdlib alphabetical, one per line
- No third-party imports

### Naming Conventions
- Functions: `snake_case` (e.g., `convert_markdown_to_word`, `get_output_path`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `INPUT_MD`, `OUTPUT_DOCX`)
- Variables: `snake_case` with Chinese comments allowed
- File paths: lowercase with underscores

### Function Structure
- Every function has a docstring with parameters and return value
- Docstrings in Chinese (matching project language)
- Return `bool` for success/failure
- Early return on validation failure

### Error Handling
- Check file existence before operations
- Catch `FileNotFoundError` for missing external tools
- Catch `subprocess.CalledProcessError` for command failures
- Generic `Exception` catch-all at end
- Print error messages in Chinese with context
- Return `False` on failure, never raise uncaught exceptions

### Code Formatting
- 4-space indentation
- Lines up to 120 chars acceptable
- Spaces around operators
- No trailing whitespace
- UTF-8 encoding for file operations (`encoding='utf-8'`)

### Patterns
- Use `os.path.join()` for path construction
- Use `os.path.exists()` for file checks
- Use `subprocess.run()` with `check=True, text=True, capture_output=True`
- Template files located in script directory (`SCRIPT_DIR`)

## File Responsibilities

| File | Purpose |
|------|---------|
| `md_converter.py` | Main converter script |
| `convert_md.bat` | Windows batch launcher |
| `input.md` | Sample/test input file |
| `template.docx` | Word样式模板 |
| `template.typ` | Typst样式模板 |
| `template.html.css` | HTML样式模板 |
| `template.html.header` | HTML页眉 |

## Important Notes

- Script directory auto-detected via `os.path.dirname(os.path.abspath(__file__))`
- Output files named `output.{format}` by default
- HTML conversion includes TOC via `--toc` flag
- PDF conversion uses two-step process: pandoc → typst
- Temporary `.typ` files cleaned up after PDF generation
