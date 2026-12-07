# Vercel Python serverless entry: exposes the same handler at /api/jobs (and /jobs via vercel.json rewrite).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jobfeed.server import JobsHandler as handler  # noqa: E402,F401
