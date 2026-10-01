# RNG Lab

Educational simulator: a CSPRNG (HMAC_DRBG), a market-style tick generator, and a
commit-reveal tick server. Prices are simulated and say nothing about any real market.

    backend/    FastAPI on Render: tick stream + commit-reveal + replay endpoint
    frontend/   static site on Vercel: candle/tick chart, Local sim or Server feed
    lab/        original Python scripts (attack_seed, attack_state, attack_secure, demo)

## Run locally
    cd backend && pip install -r requirements.txt && uvicorn app:app --reload
    # then open frontend/index.html in VS Code Live Server (API_URL defaults to localhost:8000)

## Deploy
1. Push this folder to a GitHub repo.
2. **Render**: New > Blueprint > pick the repo (uses render.yaml). Copy the service URL.
3. Edit `frontend/config.js`: set `window.API_URL` to that URL, commit and push.
4. **Vercel**: Add New Project > import the repo > set Root Directory to `frontend` > Deploy.
5. In Render, set `ALLOWED_ORIGINS` to your Vercel URL.

## API
- `GET /health`, `GET /api/round`, `GET /api/rounds` (revealed history)
- `GET /api/replay?seed=<64 hex>&start=<price>&beta=<n>&n=<ticks>` regenerate a revealed round
- `WS /ws/ticks` messages: `round` (commit hash), `tick`, `reveal` (seed)

Env vars: `ROUND_LENGTH` (120), `TICK_SECONDS` (1), `BETA` (1), `ALLOWED_ORIGINS` (*).
Render's free tier sleeps when idle, so the first connection can take ~30s.
