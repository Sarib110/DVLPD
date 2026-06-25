# DVLPD Labs — Label & Catalogue Generator

Generate print-ready product labels (PDF) and digital catalogue cards (PNG).

## GitHub Pages (recommended — free, no card)

The static app in `docs/` runs entirely in the browser. Deploy to GitHub Pages at no cost.

### One-time setup

1. Push this repo to GitHub
2. Go to **Settings → Pages**
3. Under **Build and deployment**:
   - **Source:** GitHub Actions
4. Push to `main` — the workflow deploys `docs/` automatically

Your site will be live at:

`https://<username>.github.io/<repo-name>/`

For this repo: `https://sarib110.github.io/DVLPD/`

### Local preview (static)

```bash
cd docs
python -m http.server 8080
```

Open http://localhost:8080

## Features

- Text input form with live preview
- Automatic molecular formula subscript conversion (`C212H350` → `C₂₁₂H₃₅₀`)
- PDF labels at exact print sizes: 1.5"×0.75", 1.75"×0.75", 3.4"×0.94"
- PNG catalogue cards at 800×600 or 1200×900 (4:3)
- DVLPD Labs branded UI
- No server, no login, no credit card

## Python server version (optional)

The `src/` folder contains an optional FastAPI server (for Docker/VPS hosting).

```bash
uv sync
uv run label-generator
```

## Run tests (Python server)

```bash
uv run pytest
```

## Docker (optional server deploy)

```bash
docker build -t dvlpd-label-generator .
docker run -p 8000:8000 dvlpd-label-generator
```

## Logo

Place `logo.png` in `docs/` and update the header in `docs/index.html` when the client provides the final DVLPD Labs logo.
