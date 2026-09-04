"""Ingestion helpers for authorized exports and deterministic demo data."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

DEMO_ROWS = [
    ("Philips airfryer is brilliant for weeknight dinners!", "#airfryer #philips", "positive"),
    ("The new Sonicare is gentle and my teeth feel cleaner.", "#sonicare #oralcare", "positive"),
    ("Love the design, but delivery took longer than expected.", "#philips", "neutral"),
    ("My blender stopped working after two weeks. Very disappointed.", "#kitchen", "negative"),
    ("Can someone share the warranty details for this model?", "#help #philips", "neutral"),
    ("Amazing coffee every morning with this machine.", "#coffee #philips", "positive"),
    ("Customer support never replied to my message.", "#support", "negative"),
    ("The light is bright and easy to control from the app.", "#smartlighting", "positive"),
    ("Where can I buy replacement filters?", "#airpurifier", "neutral"),
    ("Air purifier is noisy and the filter is expensive.", "#airpurifier", "negative"),
]


def demo_frame(repeats: int = 20) -> pd.DataFrame:
    rows = DEMO_ROWS * repeats
    return pd.DataFrame(rows, columns=["text", "hashtags", "sentiment"]).assign(
        post_id=lambda frame: range(1, len(frame) + 1),
        source="demo",
        created_at=pd.Timestamp.utcnow(),
    )


def load_csv(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "text" not in frame.columns:
        text_parts = [column for column in ["caption", "comment", "comments"] if column in frame.columns]
        if not text_parts:
            raise ValueError("Input must contain text, caption, comment, or comments")
        frame["text"] = frame[text_parts].fillna("").agg(" ".join, axis=1)
    return frame


def static_frame() -> pd.DataFrame:
    return load_csv(Path("data/static/reddit_posts.csv"))


def reddit_access_token(client_id: str, client_secret: str, user_agent: str) -> str:
    response = requests.post(
        "https://www.reddit.com/api/v1/access_token",
        auth=(client_id, client_secret),
        data={"grant_type": "client_credentials"},
        headers={"User-Agent": user_agent},
        timeout=30,
    )
    if response.status_code >= 400:
        raise RuntimeError(f"Reddit token request failed ({response.status_code}): {response.text[:500]}")
    return response.json()["access_token"]


def reddit_frame(client_id: str, client_secret: str, user_agent: str,
                 subreddit: str = "Philips", query: str | None = None,
                 limit: int = 100) -> pd.DataFrame:
    """Fetch authorized Reddit posts from a subreddit or Reddit search."""
    token = reddit_access_token(client_id, client_secret, user_agent)
    session = requests.Session()
    headers = {"Authorization": f"bearer {token}", "User-Agent": user_agent}
    endpoint = f"https://oauth.reddit.com/r/{subreddit}/search" if query else f"https://oauth.reddit.com/r/{subreddit}/new"
    params = {"limit": min(limit, 100), "raw_json": 1}
    if query:
        params.update({"q": query, "restrict_sr": "on", "sort": "new"})
    response = session.get(endpoint, headers=headers, params=params, timeout=30)
    if response.status_code >= 400:
        raise RuntimeError(f"Reddit API request failed ({response.status_code}): {response.text[:500]}")
    children = response.json().get("data", {}).get("children", [])
    rows = []
    for child in children:
        post = child.get("data", {})
        rows.append({
            "text": " ".join(part for part in [post.get("title", ""), post.get("selftext", "")] if part).strip(),
            "hashtags": "",
            "post_id": post.get("id"),
            "created_at": pd.to_datetime(post.get("created_utc"), unit="s", utc=True),
            "permalink": f"https://www.reddit.com{post.get('permalink', '')}",
            "subreddit": post.get("subreddit"),
            "score": post.get("score", 0),
            "source": "reddit_api",
        })
    return pd.DataFrame(rows)


def collect(output: str | Path, demo: bool = False, input_path: str | None = None,
            reddit: bool = False,
            reddit_subreddit: str = "Philips", reddit_query: str | None = None) -> Path:
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if demo:
        frame = demo_frame()
    elif reddit:
        client_id = os.getenv("REDDIT_CLIENT_ID")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        user_agent = os.getenv("REDDIT_USER_AGENT", "socialpulse-ai/0.1 by local-user")
        if not client_id or not client_secret:
            raise ValueError("Reddit collection requires REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET")
        frame = reddit_frame(client_id, client_secret, user_agent, reddit_subreddit, reddit_query)
    else:
        frame = load_csv(input_path or destination)
    frame.to_csv(destination, index=False)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Generate a small synthetic dataset")
    parser.add_argument("--static", action="store_true", help="Use the bundled Reddit dataset")
    parser.add_argument("--reddit", action="store_true", help="Fetch authorized Reddit posts")
    parser.add_argument("--subreddit", default="Philips")
    parser.add_argument("--query", help="Search within the subreddit, for example Philips airfryer")
    parser.add_argument("--input")
    parser.add_argument("--output", default="data/raw/philips_social.csv")
    args = parser.parse_args()
    if args.static:
        static_frame().to_csv(args.output, index=False)
        print(f"Wrote {args.output}")
    else:
        print(f"Wrote {collect(args.output, args.demo, args.input, reddit=args.reddit, reddit_subreddit=args.subreddit, reddit_query=args.query)}")
