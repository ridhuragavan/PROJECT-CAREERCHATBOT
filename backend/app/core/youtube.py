import os
import requests
from youtube_transcript_api import YouTubeTranscriptApi  # pyright: ignore[reportMissingImports]
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound  # pyright: ignore[reportMissingImports]
from dotenv import load_dotenv
import isodate  # pyright: ignore[reportMissingImports]
import urllib.parse as urlparse

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
YOUTUBE_KEY = os.getenv("YOUTUBE_API_KEY")

# -----------------------------
# Helper: Extract YouTube video ID
# -----------------------------
def extract_video_id(url: str):
    parsed = urlparse.urlparse(url)
    if parsed.hostname in ["www.youtube.com", "youtube.com"]:
        if parsed.path == "/watch":
            return urlparse.parse_qs(parsed.query).get("v", [None])[0]
        elif parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2]
        elif parsed.path.startswith("/v/"):
            return parsed.path.split("/")[2]
    elif parsed.hostname == "youtu.be":
        return parsed.path[1:]
    return None

# -----------------------------
# Fetch transcript of a video
# -----------------------------
def get_transcript(video_url: str) -> str:
    video_id = extract_video_id(video_url)
    if not video_id:
        return ""
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([t["text"] for t in transcript])
    except (TranscriptsDisabled, NoTranscriptFound):
        return ""
    except Exception as e:
        print("⚠️ Transcript error:", e)
        return ""

# -----------------------------
# Search YouTube videos
# -----------------------------
def search_videos(query: str, lang: str = "en") -> list:
    # Keep this function in case other parts of code use it
    return search_youtube(query, lang=lang)

# -----------------------------
# Search YouTube videos (corrected for router)
# -----------------------------
def search_youtube(query: str, lang: str = "en") -> list:
    if not YOUTUBE_KEY:
        print("⚠️ Missing YOUTUBE_KEY")
        return []

    try:
        search_url = "https://www.googleapis.com/youtube/v3/search"
        search_params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": 10,
            "key": YOUTUBE_KEY,
            "relevanceLanguage": lang,
            "videoDuration": "long"
        }
        search_resp = requests.get(search_url, params=search_params)
        search_resp.raise_for_status()
        search_data = search_resp.json()
        video_ids = [item["id"]["videoId"] for item in search_data.get("items", [])]
        if not video_ids:
            return []

        details_url = "https://www.googleapis.com/youtube/v3/videos"
        details_params = {
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(video_ids),
            "key": YOUTUBE_KEY
        }
        details_resp = requests.get(details_url, params=details_params)
        details_resp.raise_for_status()
        details_data = details_resp.json()

        videos = []
        for item in details_data.get("items", []):
            duration_iso = item["contentDetails"]["duration"]
            duration_seconds = isodate.parse_duration(duration_iso).total_seconds()
            videos.append({
                "title": item["snippet"]["title"],
                "url": f"https://www.youtube.com/watch?v={item['id']}",
                "views": int(item["statistics"].get("viewCount", 0)),
                "duration": duration_seconds,
                "description": item["snippet"].get("description", "")
            })
        videos.sort(key=lambda x: x["duration"], reverse=True)
        return videos
    except Exception as e:
        print("⚠️ YouTube search error:", e)
        return []

# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    query = "Python tutorial"
    videos = search_youtube(query)
    for idx, video in enumerate(videos, start=1):
        print(f"{idx}. {video['title']}")
        print(f"   URL: {video['url']}")
        print(f"   Views: {video['views']}")
        print(f"   Duration (seconds): {video['duration']}")
        print(f"   Description: {video['description'][:100]}...")
        print("-" * 50)
