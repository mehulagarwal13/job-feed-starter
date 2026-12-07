# Vercel Python serverless entry for GET /jobs (and /api/jobs).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jobfeed.server import JobsHandler  # noqa: E402


class handler(JobsHandler):
    """Vercel looks for a top-level class named `handler`."""
    pass
