import os
import json
import re
from dotenv import load_dotenv
import google.generativeai as genai  # pyright: ignore[reportMissingImports]
from youtube_transcript_api import YouTubeTranscriptApi  # pyright: ignore[reportMissingImports]
import requests
import asyncio
# -----------------------------
# Load .env
# -----------------------------
load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
YOUTUBE_KEY = os.getenv("YOUTUBE_API_KEY")

if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)
    print("✅ GEMINI_API_KEY loaded successfully")
else:
    print("⚠️ GEMINI_API_KEY missing in .env")

if YOUTUBE_KEY:
    print("YT_KEY loaded successfully")
else:
    print("⚠️ YOUTUBE_API_KEY missing in .env")

# -----------------------------
# Cache setup
# -----------------------------
CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)

SUMMARIES_CACHE_FILE = os.path.join(CACHE_DIR, "summaries.json")
MCQ_CACHE_FILE = os.path.join(CACHE_DIR, "mcqs.json")

def load_cache(file_path):
    if os.path.exists(file_path):
        try:
            return json.load(open(file_path, "r", encoding="utf-8"))
        except:
            return {}
    return {}

summaries_cache = load_cache(SUMMARIES_CACHE_FILE)
mcq_cache = load_cache(MCQ_CACHE_FILE)

def save_cache(cache, file_path):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)

# -----------------------------
# Robust JSON parser
# -----------------------------
def robust_json_parse(text: str):
    # Handle markdown code fences like ```json ... ``` or ``` ... ```
    fenced_match = re.search(r"```(?:json)?\n([\s\S]*?)\n```", text, re.IGNORECASE)
    if fenced_match:
        fenced_content = fenced_match.group(1).strip()
        try:
            return json.loads(fenced_content)
        except Exception:
            # Fall through to further attempts
            pass

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try extracting the first JSON object/array span
        match = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', text)
        if match:
            candidate = match.group(1)
            try:
                return json.loads(candidate)
            except Exception:
                return {"error": "Invalid JSON inside text", "raw": text}
        return {"error": "No JSON found", "raw": text}

# -----------------------------
# Gemini API call wrapper
# -----------------------------
def _call_gemini(prompt: str, model_name: str = "gemini-1.5-flash", json_mode: bool = True):
    if not GEMINI_KEY:
        return {"error": "Missing Gemini API key"}
    try:
        model = genai.GenerativeModel(model_name)
        resp = model.generate_content(prompt)

        text = resp.text.strip() if resp and resp.text else ""

        if json_mode:
            return robust_json_parse(text)  # try JSON parsing
        else:
            return text  # return raw text for chat
    except Exception as e:
        print("❌ Gemini API error:", e)
        return {"error": str(e)}


# -----------------------------
# Chat reply generation
# -----------------------------
def generate_chat_reply(prompt: str):
    prompt_text = f"""
You are a helpful, friendly educational assistant.
Answer the question in a natural, conversational way — not too robotic.
Use short, engaging bullet points. 
- Each bullet should "bold the key idea" and then explain it simply, like how a tutor explains to a beginner.
- Add variety in phrasing (not just "Key concept").
- Keep answers crisp, but slightly detailed so it feels human.

Query: {prompt}
"""
    try:
        result = _call_gemini(prompt_text, model_name="gemini-1.5-flash", json_mode=False)

        if isinstance(result, str) and result.strip():
            return {"reply": result.strip()}
        return {"reply": "⚠️ AI returned an empty response."}
    except Exception as e:
        return {"reply": f"⚠️ Internal error: {str(e)}"}




# -----------------------------
# Video ranking
# -----------------------------
def rank_videos(query: str, candidates: list):
    if not GEMINI_KEY:
        return candidates

    prompt = f"""
You are an expert educational curator.
Rank the following candidate YouTube videos for a learner searching for: {query}.
Return a JSON array of objects with fields:
title, url, views, score (0-100), reason.
Candidates:
{json.dumps(candidates, indent=2)}
"""
    result = _call_gemini(prompt)
    return result if isinstance(result, list) else candidates

# -----------------------------
# Extract YouTube video ID
# -----------------------------
def extract_video_id(url: str):
    import urllib.parse as urlparse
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
# Fetch YouTube metadata
# -----------------------------
def fetch_video_metadata(video_id: str):
    if not YOUTUBE_KEY:
        return {"title": "Unknown", "description": "No description (missing YOUTUBE_API_KEY)"}
    url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={video_id}&key={YOUTUBE_KEY}"
    try:
        resp = requests.get(url)
        data = resp.json()
        if "items" in data and len(data["items"]) > 0:
            snippet = data["items"][0]["snippet"]
            return {
                "title": snippet.get("title", "Unknown"),
                "description": snippet.get("description", "")
            }
    except Exception as e:
        print("⚠️ Metadata fetch failed:", e)
    return {"title": "Unknown", "description": ""}

# -----------------------------
# Video summarization
# -----------------------------
def summarize_video(video_url: str, topics: list[str] = []):
    if video_url in summaries_cache:
        return summaries_cache[video_url]

    video_id = extract_video_id(video_url)
    transcript_text = ""
    if video_id:
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            transcript_text = " ".join([t["text"] for t in transcript])
        except:
            transcript_text = ""

    if transcript_text:
        content_to_summarize = transcript_text
    else:
        meta = fetch_video_metadata(video_id)
        content_to_summarize = meta.get("description", "")

    prompt = f"""
You are an expert educational summarizer.
Summarize the content below in a slightly detailed manner:
- Format JSON with: topic (string), subtopics (list), points (list of detailed bullets)
- Each bullet should clearly explain the idea.
- Only return JSON. Do not include extra text.

Content:
{content_to_summarize}
"""
    result = _call_gemini(prompt)
    if isinstance(result, dict):
        summaries_cache[video_url] = result
        save_cache(summaries_cache, SUMMARIES_CACHE_FILE)
        return result
    return {"topic": "Unknown", "subtopics": [], "points": ["No summary available"]}

# -----------------------------
# Streaming summarize generator
# -----------------------------
async def summarize_video_stream(video_url: str):
    summary = summarize_video(video_url)
    for key in ["topic", "subtopics", "points"]:
        value = summary.get(key, "")
        yield json.dumps({key: value})
        await asyncio.sleep(0.01)

async def generate_chat_reply_stream(prompt: str):
    prompt_text = f"""
You are a helpful educational assistant.
Provide a detailed and friendly answer in simple terms to the query below.
Return a JSON object with field: 'reply'.
Query: {prompt}
"""
    result = _call_gemini(prompt_text)
    reply = result.get('reply', "Sorry, I couldn't generate a reply.")
    chunk_size = 50
    for i in range(0, len(reply), chunk_size):
        yield reply[i:i+chunk_size]
        await asyncio.sleep(0.01)

# -----------------------------
# Multiple Choice Question (MCQ) generation
# -----------------------------
def generate_mcq(text: str, level: str = "basic"):
    """
    Generate 3 multiple choice questions from given text.
    Always returns a list of questions.
    """
    prompt = f"""
Generate 3 multiple choice questions (4 options each) from the following material.
Level: {level}.
Questions must be unique and varied each time, even if the same text is given.
Use different wording, examples, and explanations each time.
Return ONLY a JSON array with fields: q, options, answer, explanation.

Material:
{text}
"""
    result = _call_gemini(prompt)
    if isinstance(result, list):
        return result

    # fallback if parsing fails
    return [{
        "q": "Sample question?",
        "options": ["A","B","C","D"],
        "answer": 0,
        "explanation": "⚠️ Generated output invalid, showing fallback."
    }]

def evaluate_mcq(text: str, level: str):
    # Ideally, integrate OpenAI API to evaluate the input intelligently
    # Example dummy evaluation logic
    return f"Based on the provided text, this content suits {level} learners with clear explanations."