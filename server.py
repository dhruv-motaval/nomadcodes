"""Serves NomadCodes and proxies LeetCode's API (LeetCode blocks direct browser calls via CORS).
Run: python server.py  ->  http://localhost:5173
Full history: put LEETCODE_SESSION=<your leetcode.com cookie> in .env; otherwise only ~20 recent solves are visible.
The cookie stays in this process and is only sent to leetcode.com, never to the browser.
"""
import json, os, re, sys, urllib.request
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ENV_FILE = Path(__file__).with_name(".env")
if ENV_FILE.exists():  # minimal KEY=VALUE loader; real environment variables win
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

QUERY = "query($u:String!,$n:Int!){recentAcSubmissionList(username:$u,limit:$n){titleSlug timestamp}}"
ALL_SOLVED = "query($f:UserProgressQuestionListInput){userProgressQuestionList(filters:$f){totalNum questions{titleSlug lastSubmittedAt}}}"
SESSION = os.environ.get("LEETCODE_SESSION", "").strip()
# The cookie belongs to one account: only use it for that username, so other visitors of a public deploy get their own (public) data.
OWNER = os.environ.get("LEETCODE_USERNAME", "").strip().lower()


def graphql(query, variables, auth=False):
    headers = {"Content-Type": "application/json", "Referer": "https://leetcode.com", "User-Agent": "Mozilla/5.0"}
    if auth:
        headers["Cookie"] = f"LEETCODE_SESSION={SESSION}"
    req = urllib.request.Request("https://leetcode.com/graphql", data=json.dumps({"query": query, "variables": variables}).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)["data"]


def all_solved():
    out, skip = [], 0
    while True:
        page = graphql(ALL_SOLVED, {"f": {"skip": skip, "limit": 100, "questionStatus": "SOLVED"}}, auth=True)["userProgressQuestionList"]
        if page is None:
            raise PermissionError("LEETCODE_SESSION is invalid or expired; copy a fresh cookie and restart server.py")
        # lastSubmittedAt is the latest submission, not the first accept; the page keeps the first date it saw.
        out += [{"titleSlug": q["titleSlug"], "timestamp": int(datetime.fromisoformat(q["lastSubmittedAt"].replace("Z", "+00:00")).timestamp())} for q in page["questions"]]
        skip += 100
        if skip >= page["totalNum"] or not page["questions"]:
            return out


def solved_response(query_string):
    """Shared by this server and the Vercel function (api/solved.py). Returns (status, json body)."""
    user = parse_qs(query_string).get("u", [""])[0]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", user):
        return 400, {"error": "invalid username"}
    try:
        if SESSION and user.lower() == OWNER:  # OWNER unset -> cookie never used, so it can't leak to other usernames
            return 200, all_solved()
        return 200, graphql(QUERY, {"u": user, "n": 20})["recentAcSubmissionList"] or []
    except PermissionError as e:
        return 401, {"error": str(e)}
    except Exception as e:
        return 502, {"error": f"LeetCode request failed: {e}"}


class ApiReply:
    def reply(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class Handler(ApiReply, SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if Path(url.path).name.startswith("."):  # never serve .env or other dotfiles
            return self.send_error(404)
        if url.path != "/api/solved":
            return super().do_GET()
        self.reply(*solved_response(url.query))


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5173
    print(f"NomadCodes on http://localhost:{port}  ({'full history via LEETCODE_SESSION' if SESSION else 'recent solves only; set LEETCODE_SESSION for full history'})")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
