# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and searches it.

```bash
pip install pytest && pytest -q          # 6 tests
python -m jobfeed.server                 # http://localhost:8000/jobs?city=Pune&q=analyst
```

`GET /jobs?city=<city>&q=<title substring>[&all=1]` returns JSON sorted newest first. City aliases work (`bangalore` → Bengaluru, `gurgaon` → Gurugram).
Deploy: `vercel --prod` (uses `api/jobs.py` + `vercel.json`, no dependencies). See `ISSUE.md` and `NOTES.md`.
