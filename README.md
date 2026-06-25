# DVLPD Labs — Label & Catalogue Generator

A simple web app for generating print-ready product labels (PDF) and digital catalogue cards (PNG).

## Features

- Text input form with live preview
- Automatic molecular formula subscript conversion (`C212H350` → `C₂₁₂H₃₅₀`)
- PDF labels at exact print sizes: 1.5"×0.75", 1.75"×0.75", 3.4"×0.94"
- PNG catalogue cards at 800×600 or 1200×900 (4:3)
- DVLPD Labs branded UI

## Local development

```bash
cd label-generator
uv sync
uv run label-generator
```

Open http://localhost:8000

## Run tests

```bash
uv run pytest
```

## Docker deployment

```bash
docker build -t dvlpd-label-generator .
docker run -p 8000:8000 dvlpd-label-generator
```

## Production hosting

1. Build and run the Docker container on your VPS or PaaS (Railway, Render, etc.)
2. Point your domain to the server
3. Put a reverse proxy (Caddy or Nginx) in front with HTTPS (Let's Encrypt)

Example Caddyfile:

```
labels.yourdomain.com {
    reverse_proxy localhost:8000
}
```

No database is required. The app is open (no login) — restrict access via network or reverse-proxy auth if needed.

## Logo

Place a `logo.png` in `src/label_generator/static/` and update the header template when the client provides the final DVLPD Labs logo asset.
