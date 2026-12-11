"""
Amo Picked Photography — Google Blogger API v3 Auto-Scheduler & Publisher.

Reads SEO HTML posts from ../blog-posts/*.html and publishes or schedules
them to your Blogger site via the official Google Blogger API v3 (OAuth 2.0).
"""

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import re
from typing import List, Optional

SCOPES = ["https://www.googleapis.com/auth/blogger"]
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
    files = sorted(posts_dir.glob("*.html"))
    return [parse_post_file(p) for p in files]


def get_blogger_service(secrets_path: Path, token_path: Path):
    """Authenticate with OAuth 2.0 and return a Blogger v3 API client."""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise SystemExit(
            "Missing Google API dependencies. Run:\n"
            f"  pip install -r {BASE_DIR / 'requirements.txt'}"
        ) from exc

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secrets_path.exists():
                raise SystemExit(
                    f"OAuth secrets file not found at: {secrets_path}\n"
                    f"Follow {BASE_DIR / 'SETUP-BLOGGER-API.md'} to download client_secrets.json."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
            creds = flow.run_local_server(port=0)

        token_path.write_text(creds.to_json(), encoding="utf-8")

    return build("blogger", "v3", credentials=creds)


def resolve_blog_id(service, blog_url: str) -> str:
    """Resolve Blogger blogId from the public blog URL."""
    blog = service.blogs().getByUrl(url=blog_url).execute()
    return blog["id"]


def fetch_existing_titles(service, blog_id: str) -> dict:
    """Fetch existing live, scheduled, and draft post titles to prevent duplicates."""
    existing = {}
    for status in ("live", "scheduled", "draft"):
        req = service.posts().list(blogId=blog_id, status=status, maxResults=100)
        while req is not None:
            resp = req.execute()
            for item in resp.get("items", []):
                existing[item["title"].strip().lower()] = {
                    "id": item["id"],
                    "status": status,
                    "url": item.get("url", ""),
                    "published": item.get("published", ""),
                }
            req = service.posts().list_next(req, resp)
    return existing


def insert_post(
    service,
    blog_id: str,
    draft: BlogPostDraft,
    published_iso: Optional[str] = None,
    is_draft: bool = False,
) -> dict:
    """Publish or schedule a single post via Blogger API v3."""
    body = {
        "kind": "blogger#post",
        "title": draft.title,
        "content": draft.content,
        "labels": draft.labels,
    }
    if published_iso:
        body["published"] = published_iso

    return (
        service.posts()
        .insert(blogId=blog_id, body=body, isDraft=is_draft)
        .execute()
    )


def compute_schedule(posts: List[BlogPostDraft], interval_days: int, hour_ist: int) -> List[tuple]:
    """Publish first 2 posts immediately; schedule the rest every interval_days."""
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

    service = get_blogger_service(args.secrets, args.token)
    blog_id = resolve_blog_id(service, args.blog_url)
    existing = fetch_existing_titles(service, blog_id)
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
        res = insert_post(service, blog_id, draft, published_iso=args.schedule, is_draft=args.draft)
        print(f"Created post id={res['id']} status={res.get('status')} url={res.get('url', '(scheduled/draft)')}")
        return

    if args.publish_all:
        for post, iso_time, action in compute_schedule(posts, args.interval_days, args.hour):
            if post.title.lower() in existing:
                print(f"[SKIP] Already exists: {post.title}")
                continue
            res = insert_post(service, blog_id, post, published_iso=iso_time, is_draft=False)
            print(f"[{action}] id={res['id']} -> {post.title} ({res.get('url', 'scheduled')})")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
