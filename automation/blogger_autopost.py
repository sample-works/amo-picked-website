"""
Amo Picked Photography — Google Blogger API v3 Auto-Scheduler & Publisher.

Uses 100% Python standard library (zero pip install required, compatible with
Windows Application Control policies). Reads SEO HTML posts from
../blog-posts/*.html and publishes or schedules them via Google Blogger API v3.
"""

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import time
from typing import Dict, List, Optional
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

SCOPES = "https://www.googleapis.com/auth/blogger"
DEFAULT_BLOG_URL = "https://amopickedarugambay.blogspot.com/"
SL_TZ = timezone(timedelta(hours=5, minutes=30))

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
POSTS_DIR = PROJECT_DIR / "blog-posts"
DEFAULT_SECRETS = BASE_DIR / "client_secrets.json"
DEFAULT_TOKEN = BASE_DIR / "token.json"


@dataclass
class BlogPostDraft:
    """Parsed metadata and HTML body from a blog-posts/*.html file."""

    path: Path
    title: str
    labels: List[str]
    search_description: str
    content: str


def parse_post_file(path: Path) -> BlogPostDraft:
    """Parse Title, Labels, Search Description comment header and HTML body."""
    raw = path.read_text(encoding="utf-8")
    header_match = re.match(r"^\s*<!--(.*?)-->\s*(.*)$", raw, flags=re.S)
    if not header_match:
        raise ValueError(f"Missing metadata header comment in {path.name}")

    header_text, body = header_match.group(1), header_match.group(2).strip()
    title_m = re.search(r"^\s*Title:\s*(.+)$", header_text, flags=re.M)
    labels_m = re.search(r"^\s*Labels:\s*(.+)$", header_text, flags=re.M)
    desc_m = re.search(r"^\s*Search Description:\s*(.+)$", header_text, flags=re.M)

    if not title_m:
        raise ValueError(f"Missing 'Title:' in {path.name}")

    title = title_m.group(1).strip()
    labels = (
        [item.strip() for item in labels_m.group(1).split(",") if item.strip()]
        if labels_m
        else []
    )
    search_description = desc_m.group(1).strip() if desc_m else ""
    return BlogPostDraft(
        path=path,
        title=title,
        labels=labels,
        search_description=search_description,
        content=body,
    )


def load_all_posts(posts_dir: Path) -> List[BlogPostDraft]:
    """Load all .html post drafts sorted by filename."""
    return [parse_post_file(p) for p in sorted(posts_dir.glob("*.html"))]


def _http_json(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    data: Optional[bytes] = None,
) -> dict:
    req = urllib.request.Request(url, data=data, method=method)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code} calling {url}:\n{detail}") from exc


def _oauth_flow(secrets_path: Path) -> dict:
    """Run local loopback OAuth 2.0 authorization flow using Python stdlib."""
    if not secrets_path.exists():
        raise SystemExit(
            f"OAuth secrets file not found at: {secrets_path}\n"
            f"Follow {BASE_DIR / 'SETUP-BLOGGER-API.md'} to download client_secrets.json."
        )

    raw_secrets = json.loads(secrets_path.read_text(encoding="utf-8"))
    cfg = raw_secrets.get("installed") or raw_secrets.get("web")
    if not cfg:
        raise SystemExit("Invalid client_secrets.json: missing 'installed' or 'web' key.")

    client_id = cfg["client_id"]
    client_secret = cfg["client_secret"]
    auth_uri = cfg.get("auth_uri", "https://accounts.google.com/o/oauth2/v2/auth")
    token_uri = cfg.get("token_uri", "https://oauth2.googleapis.com/token")

    auth_code: Dict[str, Optional[str]] = {"code": None, "error": None}

    class CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            auth_code["code"] = (qs.get("code") or [None])[0]
            auth_code["error"] = (qs.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(
                b"<html><body style='font-family:sans-serif;padding:2rem;'>"
                b"<h2>Authorization complete</h2>"
                b"<p>You can close this tab and return to PowerShell.</p>"
                b"</body></html>"
            )

        def log_message(self, format, *args):
            return

    server = HTTPServer(("127.0.0.1", 0), CallbackHandler)
    port = server.server_address[1]
    redirect_uri = f"http://127.0.0.1:{port}"

    params = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": SCOPES,
            "access_type": "offline",
            "prompt": "consent",
        }
    )
    url = f"{auth_uri}?{params}"
    print(f"\nOpening Google sign-in in your browser...\nIf it does not open, paste this URL:\n{url}\n")
    webbrowser.open(url)

    server.handle_request()
    server.server_close()

    if auth_code["error"] or not auth_code["code"]:
        raise SystemExit(f"OAuth authorization failed: {auth_code['error']}")

    form = urllib.parse.urlencode(
        {
            "code": auth_code["code"],
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }
    ).encode("utf-8")
    tok = _http_json(
        token_uri,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data=form,
    )
    tok["client_id"] = client_id
    tok["client_secret"] = client_secret
    tok["token_uri"] = token_uri
    tok["expires_at"] = int(time.time()) + int(tok.get("expires_in", 3600))
    return tok


def get_access_token(secrets_path: Path, token_path: Path) -> str:
    """Return a valid OAuth access token, refreshing or prompting as needed."""
    tok = json.loads(token_path.read_text(encoding="utf-8")) if token_path.exists() else None

    if not tok or not tok.get("access_token"):
        tok = _oauth_flow(secrets_path)
        token_path.write_text(json.dumps(tok, indent=2), encoding="utf-8")
        return tok["access_token"]

    if int(time.time()) >= int(tok.get("expires_at", 0)) - 60:
        refresh_token = tok.get("refresh_token")
        if not refresh_token:
            tok = _oauth_flow(secrets_path)
        else:
            form = urllib.parse.urlencode(
                {
                    "client_id": tok["client_id"],
                    "client_secret": tok["client_secret"],
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                }
            ).encode("utf-8")
            refreshed = _http_json(
                tok.get("token_uri", "https://oauth2.googleapis.com/token"),
                method="POST",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data=form,
            )
            tok["access_token"] = refreshed["access_token"]
            tok["expires_at"] = int(time.time()) + int(refreshed.get("expires_in", 3600))
        token_path.write_text(json.dumps(tok, indent=2), encoding="utf-8")

    return tok["access_token"]


def blogger_api(token: str, path: str, method: str = "GET", body: Optional[dict] = None) -> dict:
    url = f"https://www.googleapis.com/blogger/v3{path}"
    headers = {"Authorization": f"Bearer {token}"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
        data = json.dumps(body).encode("utf-8")
    return _http_json(url, method=method, headers=headers, data=data)


def resolve_blog_id(token: str, blog_url: str) -> str:
    q = urllib.parse.urlencode({"url": blog_url})
    blog = blogger_api(token, f"/blogs/byurl?{q}")
    return blog["id"]


def fetch_existing_titles(token: str, blog_id: str) -> dict:
    existing = {}
    for status in ("live", "scheduled", "draft"):
        page_token = None
        while True:
            params = {"status": status, "maxResults": 100}
            if page_token:
                params["pageToken"] = page_token
            q = urllib.parse.urlencode(params)
            resp = blogger_api(token, f"/blogs/{blog_id}/posts?{q}")
            for item in resp.get("items", []):
                existing[item["title"].strip().lower()] = {
                    "id": item["id"],
                    "status": status,
                    "url": item.get("url", ""),
                    "published": item.get("published", ""),
                }
            page_token = resp.get("nextPageToken")
            if not page_token:
                break
    return existing


def insert_post(
    token: str,
    blog_id: str,
    draft: BlogPostDraft,
    published_iso: Optional[str] = None,
    is_draft: bool = False,
) -> dict:
    body: Dict[str, object] = {
        "kind": "blogger#post",
        "title": draft.title,
        "content": draft.content,
        "labels": draft.labels,
    }
    if published_iso:
        body["published"] = published_iso

    q = urllib.parse.urlencode({"isDraft": "true" if is_draft else "false"})
    return blogger_api(token, f"/blogs/{blog_id}/posts?{q}", method="POST", body=body)


def compute_schedule(posts: List[BlogPostDraft], interval_days: int, hour_ist: int) -> List[tuple]:
    now = datetime.now(SL_TZ)
    plan = []
    future_step = 1
    for idx, post in enumerate(posts):
        if idx < 2:
            plan.append((post, None, "PUBLISH NOW"))
        else:
            target = (now + timedelta(days=future_step * interval_days)).replace(
                hour=hour_ist, minute=0, second=0, microsecond=0
            )
            plan.append((post, target.isoformat(), f"SCHEDULE {target.strftime('%Y-%m-%d %H:%M %Z')}"))
            future_step += 1
    return plan


def main() -> None:
    parser = argparse.ArgumentParser(description="Amo Picked Blogger API v3 Auto-Scheduler")
    parser.add_argument("--blog-url", default=os.environ.get("BLOGGER_URL", DEFAULT_BLOG_URL))
    parser.add_argument("--secrets", type=Path, default=DEFAULT_SECRETS)
    parser.add_argument("--token", type=Path, default=DEFAULT_TOKEN)
    parser.add_argument("--list", action="store_true", help="List local and remote Blogger posts")
    parser.add_argument("--publish-all", action="store_true", help="Publish/schedule all unposted files")
    parser.add_argument("--post", type=Path, help="Publish or schedule one specific HTML file")
    parser.add_argument("--schedule", help="Future RFC3339 timestamp, e.g. 2026-12-15T07:00:00+05:30")
    parser.add_argument("--draft", action="store_true", help="Save single post as Blogger draft")
    parser.add_argument("--interval-days", type=int, default=3, help="Days between scheduled posts")
    parser.add_argument("--hour", type=int, default=7, help="Local Sri Lanka hour (0-23) for scheduled posts")
    parser.add_argument("--dry-run", action="store_true", help="Preview schedule without calling Blogger API")
    args = parser.parse_args()

    posts = load_all_posts(POSTS_DIR)
    if not posts:
        raise SystemExit(f"No .html posts found in {POSTS_DIR}")

    if args.dry_run:
        print(f"[DRY RUN] Found {len(posts)} local posts in {POSTS_DIR}:\n")
        for post, iso_time, action in compute_schedule(posts, args.interval_days, args.hour):
            print(f"- {post.path.name}")
            print(f"  Title:  {post.title}")
            print(f"  Labels: {', '.join(post.labels)}")
            print(f"  Action: {action}" + (f" ({iso_time})" if iso_time else ""))
        return

    token = get_access_token(args.secrets, args.token)
    blog_id = resolve_blog_id(token, args.blog_url)
    existing = fetch_existing_titles(token, blog_id)
    print(f"Connected to blogId={blog_id} ({args.blog_url}) — {len(existing)} existing posts found.")

    if args.list:
        for post in posts:
            match = existing.get(post.title.lower())
            state = f"{match['status'].upper()} ({match['url'] or match['published']})" if match else "NOT POSTED"
            print(f"- {post.title} -> {state}")
        return

    if args.post:
        draft = parse_post_file(args.post.resolve())
        if draft.title.lower() in existing:
            print(f"Skipped (already exists on Blogger): {draft.title}")
            return
        res = insert_post(token, blog_id, draft, published_iso=args.schedule, is_draft=args.draft)
        print(f"Created post id={res['id']} status={res.get('status')} url={res.get('url', '(scheduled/draft)')}")
        return

    if args.publish_all:
        for post, iso_time, action in compute_schedule(posts, args.interval_days, args.hour):
            if post.title.lower() in existing:
                print(f"[SKIP] Already exists: {post.title}")
                continue
            res = insert_post(token, blog_id, post, published_iso=iso_time, is_draft=False)
            print(f"[{action}] id={res['id']} -> {post.title} ({res.get('url', 'scheduled')})")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
