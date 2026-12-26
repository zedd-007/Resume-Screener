# Resume Screener
React + FastAPI. Matches skills with spaCy's PhraseMatcher and compares text with TF-IDF cosine similarity.
Score = 70% skill coverage + 30% similarity (weights are a design choice, not validated).
Limits: fixed skill list and aliases, no score under 3 job skills, no scanned PDFs. Not for real hiring decisions.

## Run locally
Backend:  cd backend && python -m venv .venv && source .venv/bin/activate   (Windows: .venv\Scripts\activate)
          pip install -r requirements.txt && uvicorn main:app --reload
Frontend: cd frontend && npm install && npm run dev      -> http://localhost:5173

## Deploy
1. Push this folder to GitHub.
2. Render: New > Web Service. Root directory `backend`, build `pip install -r requirements.txt`,
   start `uvicorn main:app --host 0.0.0.0 --port $PORT`, Free instance, env var PYTHON_VERSION=3.12.8.
3. Vercel: import the repo, root directory `frontend`, env var VITE_API_URL=<Render URL, no trailing slash>.
4. Render: env var ALLOWED_ORIGINS=<Vercel URL, no trailing slash>, then redeploy.
