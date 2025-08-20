# Trestle Document Extraction Agent

## Quick Start
1. Install Python 3.10+, Git, Tesseract, Poppler.
2. `python -m venv venv && .\venv\Scripts\Activate`
3. `pip install -r requirements.txt`
4. Create `.env` with `OPENAI_API_KEY=...` (don't commit).
5. Run: `streamlit run ui/streamlit_app.py`

## Folders
- `src/` code
- `ui/` Streamlit app
- `data/` sample docs (local only)
- `outputs/` extracted JSON, screenshots

## Notes
- Uses OpenAI + OCR (Tesseract) + Poppler (`pdf2image`) on Windows.
