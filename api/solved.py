# Vercel serverless function for /api/solved (Vercel doesn't run server.py). Set LEETCODE_SESSION and
# LEETCODE_USERNAME in Vercel → Project → Settings → Environment Variables for full history.
import os, sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import ApiReply, solved_response  # noqa: E402


class handler(ApiReply, BaseHTTPRequestHandler):
    def do_GET(self):
        self.reply(*solved_response(urlparse(self.path).query))
