"""Obsidian Mind (@ObsidianMindHQ) — Autonomous $0 Cloud Runner."""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from obsidian_engine import (
    build_synced_srt,
    build_viral_short_ass,
    fetch_dark_cinema_clips,
    generate_long_psychology_script,
    generate_obsidian_thumbnail,
    generate_short_psychology_script,
    mix_dark_cinema_audio,
    render_obsidian_video,
    synthesize_obsidian_voice,
)
from topics_catalog import PSYCHOLOGY_TOPICS

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("ObsidianMind.Runner")

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "brain" / "state.json"
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"used_titles": [], "total_published": 0}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _pick_topic(state: Dict[str, Any], forced: str = "") -> Dict[str, str]:
    if forced:
        return {"pillar": "dark_psychology", "title": forced, "hook": "Every room is a chessboard."}
    used = {u.lower().strip() for u in state.get("used_titles", [])}
    fresh = [t for t in PSYCHOLOGY_TOPICS if t["title"].lower().strip() not in used]
    if fresh:
        try:
            _gb_p = ROOT / "brain" / "growth_brain.json"
            if _gb_p.is_file():
                _rec = json.loads(_gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
                _win = {w.lower() for s in (_rec.get("topics_to_double_down") or []) for w in re.findall(r"[a-zA-Z]{4,}", str(s))}
                _bad = {w.lower() for s in (_rec.get("angles_to_avoid") or []) for w in re.findall(r"[a-zA-Z]{4,}", str(s))}
                if _win or _bad:
                    scored = []
                    for item in fresh:
                        tw = {w.lower() for w in re.findall(r"[a-zA-Z]{4,}", f"{item.get('title','')} {item.get('pillar','')} {item.get('hook','')}")}
                        scored.append((max(0.2, 1.0 + 2.2 * len(tw & _win) - 0.8 * len(tw & _bad)), item))
                    scored.sort(key=lambda x: x[0], reverse=True)
                    top = scored[:5]
                    return random.choices([x[1] for x in top], weights=[x[0] for x in top], k=1)[0]
        except Exception:
            pass
        return random.choice(fresh)
    # Infinite original topic generator via Gemini once catalog finishes (zero repetition forever!)
    try:
        from obsidian_engine import _call_gemini_json
        avoid = list(used)[-20:]
        gen = _call_gemini_json(
            f"Generate 1 brand-new, high-CTR English Dark Psychology / Body Language / Mental Power YouTube topic NOT in {avoid}. "
            f'Return JSON: {{"pillar": "dark_psychology", "title": "sharp title", "hook": "1 sentence premise"}}',
            temperature=0.85,
        )
        if gen.get("title"):
            return gen
    except Exception:
        pass
    return random.choice(PSYCHOLOGY_TOPICS)


def _upload_to_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_path: Optional[Path] = None,
    privacy: str = "public",
) -> str:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        logger.info("No OAuth token found; skipping upload.")
        return ""

    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": title[:98],
            "description": description[:4900],
            "tags": tags[:25],
            "categoryId": "27",  # Education
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            "embeddable": True,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    fails = 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except Exception as exc:
            fails += 1
            if fails > 6:
                raise
            logger.warning("Upload retry %d: %s", fails, str(exc)[:100])
            time.sleep(5 * fails)

    vid = resp["id"]
    url = f"https://youtu.be/{vid}"
    logger.info("✅ Uploaded to YouTube: %s", url)

    if thumbnail_path and thumbnail_path.is_file():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg")).execute()
            logger.info("🖼️ Thumbnail applied.")
        except Exception as exc:
            logger.warning("Thumbnail skipped: %s", exc)
    return url


def _notify_telegram(title: str, url: str, mode: str, dur_min: float, podcast_url: str = "") -> None:
    tok, cid = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not tok or not cid:
        return
    tag = "♟️🧠 *OBSIDIAN MIND — Psychology Essay*" if mode == "long" else "♟️✨ *OBSIDIAN MIND — Psychology Short*"
    msg = f"{tag}\n\n🎬 *{title}*\n⏱️ Duración: {dur_min:.1f} min\n" + (f"🔗 YouTube: {url}\n" if url else "") + (f"🎙️ Podcast RSS (Spotify/Apple): {podcast_url}" if podcast_url else "")
    try:
        r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": msg, "parse_mode": "Markdown"}, timeout=25)
        if r.status_code != 200:
            requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": msg.replace("*", "")}, timeout=25)
    except Exception as exc:
        logger.warning("Telegram error: %s", exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="Obsidian Mind — $0 Autonomous Psychology Studio")
    parser.add_argument("--mode", choices=["long", "short"], default="short")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", type=str, default=os.getenv("YOUTUBE_PRIVACY", "public"))
    args = parser.parse_args()

    t0 = time.time()
    state = _load_state()
    topic = _pick_topic(state, forced=args.title)
    out_dir = ROOT / "output" / f"{args.mode}_{int(t0)}"
    out_dir.mkdir(parents=True, exist_ok=True)

    ai_ht = ""
    gb_p = ROOT / "brain" / "growth_brain.json"
    if gb_p.is_file():
        try:
            rec_ht = (json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}).get("recommended_hashtags") or []
            ai_ht = " " + " ".join(h if str(h).startswith("#") else f"#{h}" for h in rec_ht[:4])
        except Exception:
            pass

    if args.mode == "long":
        logger.info("♟️ Producing Long Psychology Essay: %s", topic["title"])
        pkg = generate_long_psychology_script(topic)
        narration = "\n\n".join(c["narration"] for c in pkg["chapters"])
        voice_mp3 = synthesize_obsidian_voice(narration, out_dir / "voice.mp3", is_short=False)
        audio_m4a, total_dur, v_dur = mix_dark_cinema_audio(voice_mp3, out_dir / "master.m4a")
        srt_file = build_synced_srt(narration, v_dur, out_dir / "subs.srt", words_per_line=7)
        clips = fetch_dark_cinema_clips(pkg.get("video_queries") or [], topic.get("pillar", "dark_psychology"), out_dir / "clips", 1920, 1080, count=12)
        video_mp4, thumb_bg = render_obsidian_video(clips, audio_m4a, total_dur, out_dir / "obsidian_essay.mp4", srt_file, 1920, 1080)
        thumb_jpg = generate_obsidian_thumbnail(thumb_bg, pkg.get("thumbnail_headline") or "SILENCE IS POWER", out_dir / "thumb.jpg")

        ch_lines = []
        ch_step = max(60, int(v_dur // max(1, len(pkg["chapters"]))))
        for ci, ch in enumerate(pkg["chapters"]):
            mm, ss = divmod(ci * ch_step, 60)
            ch_lines.append(f"{mm:02d}:{ss:02d} {ch.get('chapter_title', f'Law {ci+1}')}")
        chapters_txt = "\n".join(ch_lines)

        yt_title = pkg.get("youtube_title") or topic["title"]
        yt_desc = (
            f"♟️ {pkg.get('description_intro', topic['hook'])}\n\n"
            f"📘 GET THE OBSIDIAN FIELD MANUAL (9 Covert Manipulation Counter-Scripts + Body Language Decoding + 30-Day Drills):\n"
            f"👉 https://pablogon4.gumroad.com/l/obsidian-field-manual\n\n"
            f"🎧 Listen on Spotify: https://open.spotify.com/show/4VbStMhS49kiXYzuhmYoa7\n\n"
            f"💼 Trade & manage crypto globally on Binance (partner link):\n"
            f"👉 https://www.binance.com/register?ref=62934241\n\n"
            f"⏱️ CHAPTERS:\n{chapters_txt}\n\n"
            f"Master your mind, read any room, and never be outplayed again.\n"
            f"🔔 Subscribe to @ObsidianMindHQ for weekly dark psychology & behavioral mastery essays.\n\n"
            f"Disclosure: Some links above are affiliate links (no extra cost to you). Educational content only, not financial advice.\n\n"
            f"#DarkPsychology #HumanBehavior #BodyLanguage #Stoicism #ObsidianMind{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["dark psychology", "human behavior", "body language", "stoicism", "power dynamics", "obsidian mind"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, thumb_jpg, privacy=args.privacy) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Long Psychology Essay.")
        podcast_url = ""
        try:
            from podcast_publisher import publish_podcast_episode
            podcast_url = publish_podcast_episode(
                root_dir=ROOT,
                source_media=audio_m4a,
                title=yt_title,
                description=yt_desc,
                duration_sec=total_dur,
                youtube_url=yt_url,
                config={
                    "slug": "obsidian-mind",
                    "title": "Obsidian Mind — Dark Psychology, Power & Human Behavior",
                    "author": "Obsidian Mind",
                    "description": "Sharp audio essays on dark psychology, body language, stoicism, persuasion, and strategic human behavior. Master your mind and read every room.",
                    "category": "Education",
                    "subcategory": "Self-Improvement",
                    "language": "en-us",
                    "email": "pablogonzalez1515@gmail.com",
                    "github_repo": "HeatoX/obsidian-mind-auto",
                    "pages_base": "https://heatox.github.io/obsidian-mind-auto",
                    "website": "https://www.youtube.com/@ObsidianMindHQ",
                },
            ) or ""
        except Exception as _pe:
            logger.warning("Podcast hook skipped: %s", _pe)
        _notify_telegram(yt_title, yt_url, "long", total_dur / 60.0, podcast_url=podcast_url)
    else:
        logger.info("♟️ Producing Viral Shock-Hook Psychology Short: %s", topic["title"])
        pkg = generate_short_psychology_script(topic)
        narration = pkg["narration"]
        hook_banner = pkg.get("hook_banner") or "NEVER IGNORE THIS"
        voice_mp3 = synthesize_obsidian_voice(narration, out_dir / "voice_s.mp3", is_short=True)
        audio_m4a, total_dur, v_dur = mix_dark_cinema_audio(voice_mp3, out_dir / "master_s.m4a", is_short=True)
        ass_file = build_viral_short_ass(narration, v_dur, out_dir / "subs_s.ass", hook_banner=hook_banner)
        clips = fetch_dark_cinema_clips(pkg.get("video_queries") or [], topic.get("pillar", "dark_psychology"), out_dir / "clips_s", 1080, 1920, count=10)
        video_mp4, _ = render_obsidian_video(clips, audio_m4a, total_dur, out_dir / "obsidian_short.mp4", ass_file, 1080, 1920)

        yt_title = pkg.get("youtube_title") or f"{topic['title'][:58]} #DarkPsychology #Shorts"
        if "#shorts" not in yt_title.lower():
            yt_title = f"{yt_title[:86]} #Shorts"
        yt_desc = (
            f"♟️ {pkg.get('description_intro', topic['hook'])}\n\n"
            f"📘 Get The Obsidian Field Manual (9 Manipulation Counter-Scripts + 30-Day Drills):\n"
            f"👉 https://pablogon4.gumroad.com/l/obsidian-field-manual\n\n"
            f"🧠 Watch full psychology deep dives on @ObsidianMindHQ.\n\n"
            f"#DarkPsychology #BodyLanguage #ObsidianMind #Shorts{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["dark psychology", "body language", "psychology tricks", "obsidian mind", "shorts"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, None, privacy=args.privacy) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Psychology Short.")
        _notify_telegram(yt_title, yt_url, "short", total_dur / 60.0)

    state.setdefault("used_titles", []).append(topic["title"])
    state["total_published"] = int(state.get("total_published", 0)) + 1
    _save_state(state)
    logger.info("✨ Obsidian Mind %s complete in %.1fs", args.mode, time.time() - t0)


if __name__ == "__main__":
    main()
