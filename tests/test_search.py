import json, threading, urllib.request
from http.server import ThreadingHTTPServer

from jobfeed.feed import load, search, fresher_feed, min_years
from jobfeed.server import JobsHandler

JOBS = load()

def test_search_filters_city_alias_and_role_case_insensitively():
    res = search(JOBS, city="bangalore", role_contains="ENGINEER")
    assert res and all(j["city"] == "Bengaluru" and "engineer" in j["title"].lower() for j in res)
    assert all(min_years(j["experience"]) <= 1 for j in res)

def test_search_sorted_newest_first_and_defaults_to_fresher_feed():
    res = search(JOBS)
    assert len(res) == len(fresher_feed(JOBS))
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)
    assert len(search(JOBS, fresher_only=False)) > len(res)

def test_http_endpoint():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), JobsHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{srv.server_port}/jobs?city=Pune&q=analyst"
        body = json.load(urllib.request.urlopen(url))
        assert body == search(JOBS, city="Pune", role_contains="analyst")
    finally:
        srv.shutdown()
