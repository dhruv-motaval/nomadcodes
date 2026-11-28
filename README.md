# NomadCodes

A mobile-friendly DSA roadmap with 100 curated LeetCode problems.

## Run locally
Run `python server.py`, then open http://localhost:5173. No build tools, dependencies or API keys are required.
(Opening `index.html` directly still works, but LeetCode sync needs the server: LeetCode blocks direct browser requests.)

## LeetCode sync
Enter your LeetCode username in the progress card. The page checks LeetCode's public API on load and whenever you switch back to the tab, then marks matching problems solved (dated by submission time) with a "verified on LeetCode" tag. LeetCode's public API only returns your ~20 most recent accepted solves.

### Full history (all solved problems)
1. Log in on leetcode.com, open DevTools → Application → Cookies → `https://leetcode.com`, copy the value of `LEETCODE_SESSION`.
2. Paste it into `.env` in this folder: `LEETCODE_SESSION=<paste value>`
3. Restart `python server.py`.

`.env` is git-ignored and never served to the browser; the cookie is only sent to leetcode.com.

### On Vercel
`api/solved.py` serves the same endpoint as a serverless function. In Vercel → Project → Settings → Environment Variables add:
- `LEETCODE_SESSION` — your cookie (full history)
- `LEETCODE_USERNAME` — your LeetCode username; the cookie is only used for this username, other visitors get their own public recent solves.

Redeploy after changing them. Treat it like a password: anyone with it is logged in as you. It expires every few weeks; when sync says "invalid or expired", copy a fresh one. Dates for older solves use your latest submission on that problem.

## Features
- Click a topic card to open its problem list.
- Open any problem directly on LeetCode.
- Mark a problem solved or unsolved.
- Search and filter by difficulty and completion status.
- Progress is stored in this browser using `localStorage`.

## Important limitation
This is a frontend starter. Progress is saved only in the current browser/device. It is not yet synced between devices or accounts. For multi-device persistence, add authentication and a hosted database (for example Supabase/PostgreSQL), then replace the localStorage functions with authenticated API calls.

LeetCode handles code execution and accepted submissions. NomadCodes reads accepted submissions through `server.py`; it does not verify private or older-than-recent submissions.
