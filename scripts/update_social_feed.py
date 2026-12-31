#!/usr/bin/env python3
"""Refresh Anega Sarees' public social feed for the static website."""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEED_PATH = ROOT / "social-feed.json"


def get_json(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "AnegaSareesSocialFeed/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def youtube_latest():
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        raise RuntimeError("YOUTUBE_API_KEY is not configured")
    base = "https://www.googleapis.com/youtube/v3/"
    channel_query = urllib.parse.urlencode({
        "part": "contentDetails,snippet",
        "forHandle": "@anegasarees",
        "key": key
    })
    channels = get_json(base + "channels?" + channel_query).get("items", [])
    if not channels:
        raise RuntimeError("Could not find YouTube channel @anegasarees")
    channel = channels[0]
    uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    videos_query = urllib.parse.urlencode({
        "part": "snippet,contentDetails",
        "playlistId": uploads,
        "maxResults": 1,
        "key": key
    })
    videos = get_json(base + "playlistItems?" + videos_query).get("items", [])
    if not videos:
        raise RuntimeError("No public uploads found on the YouTube channel")
    video = videos[0]
    snippet = video.get("snippet", {})
    video_id = (
        video.get("contentDetails", {}).get("videoId")
        or snippet.get("resourceId", {}).get("videoId")
    )
    if not video_id:
        raise RuntimeError("Latest YouTube upload did not include a video ID")
    return {
        "id": video_id,
        "title": snippet.get("title", "Latest Anega Sarees video"),
        "url": "https://www.youtube.com/watch?v=" + video_id,
        "publishedAt": snippet.get("publishedAt")
    }


def instagram_latest_reel():
    token = os.environ.get("META_PAGE_ACCESS_TOKEN")
    ig_id = os.environ.get("META_IG_USER_ID")
    if not token or not ig_id:
        raise RuntimeError("Instagram API secrets are not configured")
    version = os.environ.get("META_GRAPH_API_VERSION", "v27.0")
    fields = "id,caption,media_type,media_product_type,media_url,permalink,thumbnail_url,timestamp"
    query = urllib.parse.urlencode({
        "fields": fields,
        "limit": 25,
        "access_token": token
    })
    url = "https://graph.facebook.com/{}/{}/media?{}".format(
        version, urllib.parse.quote(ig_id, safe=""), query
    )
    posts = get_json(url).get("data", [])
    reels = [
        post for post in posts
        if post.get("media_product_type") == "REELS"
        or (post.get("media_type") == "VIDEO" and not post.get("media_product_type"))
    ]
    if not reels:
        raise RuntimeError("No recent Instagram Reels were returned by the API")
    reels.sort(key=lambda item: item.get("timestamp", ""), reverse=True)
    reel = reels[0]
    if not reel.get("permalink"):
        raise RuntimeError("Latest Instagram Reel has no permalink")
    return {
        "id": reel.get("id"),
        "title": "Latest Instagram Reel",
        "caption": reel.get("caption", ""),
        "mediaType": reel.get("media_type", ""),
        "mediaUrl": reel.get("media_url"),
        "thumbnailUrl": reel.get("thumbnail_url"),
        "url": reel["permalink"],
        "publishedAt": reel.get("timestamp")
    }


def main():
    try:
        current = json.loads(FEED_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        current = {"youtube": None, "instagram": None}

    successes = 0
    for key, fetcher in (
        ("youtube", youtube_latest),
        ("instagram", instagram_latest_reel)
    ):
        try:
            current[key] = fetcher()
            successes += 1
            print("Updated {} feed.".format(key))
        except Exception as exc:
            # Keep the last known good post if a provider is temporarily unavailable.
            print("Could not refresh {}: {}".format(key, exc), file=sys.stderr)

    current["updatedAt"] = datetime.now(timezone.utc).isoformat()
    FEED_PATH.write_text(
        json.dumps(current, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    if successes == 0:
        print("No provider refreshed; retained any previous feed entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
