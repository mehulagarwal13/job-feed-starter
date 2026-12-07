"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path=DEFAULT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1

def _canonical_url(url):
    """Drop query string and fragment (utm_* etc.) so tracked links match the original."""
    if not url:
        return None
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), "", ""))

def _key(job):
    return (" ".join(job.get("company", "").split()).casefold(),
            " ".join(job.get("title", "").split()).casefold(),
            normalize_city(job.get("city", "")).casefold())

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case,
    or the same URL once tracking params are stripped). Keeps the first one seen."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k, u = _key(j), _canonical_url(j.get("url"))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out

def fresher_feed(jobs):
    # Filter before deduping, so a senior post sharing company/title/city can't hide a fresher one.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed by city (alias/case-insensitive) and a substring of the
    title (case-insensitive). Returns newest first (posted_on is ISO YYYY-MM-DD)."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        pool = [j for j in pool if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).casefold()
        pool = [j for j in pool if q in j["title"].casefold()]
    return sorted(pool, key=lambda j: (j.get("posted_on", ""), j.get("id", "")), reverse=True)
