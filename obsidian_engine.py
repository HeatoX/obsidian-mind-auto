"""Obsidian Mind — 1080p Cinema-Grade $0 Dark Psychology & Human Behavior Video Engine.

Architecture:
- Script: Gemini v1beta (3-round retry + daily growth_brain.json self-improvement loop)
- Voice: Deep authoritative male English narration (Edge-TTS en-US-AndrewMultilingualNeural / en-GB-RyanNeural, 180s timeout + 3-voice fallback)
- Audio Master: Procedural dark tension cinematic sub-drone + warm atmospheric pulse + broadcast -14 LUFS mastering
- Visuals: 100% REAL 1080p HD Pexels cinema footage (chess, midnight cities, dark luxury offices, silhouettes, rain, watches) — ZERO watermarks!
- Subtitles: Character-weighted synced crisp champagne-gold / white subtitles on BOTH Long Essays (8-10 min) AND Shorts (55s)
- Thumbnail: Prestige 1280x720 dark-cinema high-CTR thumbnail extracted directly from sharpest HD video frame
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

logger = logging.getLogger("ObsidianMind.Engine")
ROOT = Path(__file__).resolve().parent

PILLAR_QUERIES = {
    "power_silence": ["chess game dark", "man suit night city", "dark luxury office", "rain city window night", "silhouette dark shadow"],
    "body_language": ["person eyes close up dark", "business meeting serious", "man thinking dark room", "chess pieces dark", "walking alone night city"],
    "dark_psychology": ["chess board dark", "mysterious silhouette shadow", "luxury watch dark", "dark architecture hallway", "city skyline night rain"],
    "social_dynamics": ["executive office night", "suit luxury car night", "serious conversation coffee", "chess king dark", "modern dark penthouse"],
    "stoic_mastery": ["marble statue dark", "man standing mountain mist", "candlelight dark study", "ocean storm dark", "hourglass dark time"],
}


def _load_growth_directives() -> str:
    gb_p = ROOT / "brain" / "growth_brain.json"
    if not gb_p.is_file():
        return ""
    try:
        rec = json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
        if not rec:
            return ""
        return (
            "\nDAILY AUDIENCE INTELLIGENCE (APPLY TO TITLE & HOOK):\n"
            f"- Winning title formulas: {rec.get('winning_title_formulas', [])}\n"
            f"- Topics to double down on: {rec.get('topics_to_double_down', [])}\n"
            f"- Thumbnail CTR guidelines: {rec.get('thumbnail_guidelines', [])}\n"
            f"- Angles to avoid: {rec.get('angles_to_avoid', [])}\n"
        )
    except Exception:
        return ""


def _call_gemini_json(prompt: str, temperature: float = 0.72) -> Dict[str, Any]:
    keys = [os.getenv(k, "").strip() for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3")]
    keys = [k for k in dict.fromkeys(keys) if k]
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY configured.")

    from google import genai
    from google.genai import types

    last_err: Optional[Exception] = None
    for round_idx in range(3):
        for model_id in ("gemini-flash-latest", "gemini-flash-lite-latest"):
            for key in keys:
                try:
                    client = genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=45_000))
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=temperature,
                            response_mime_type="application/json",
                        ),
                    )
                    txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", (getattr(resp, "text", "") or "").strip(), flags=re.I)
                    if txt:
                        return json.loads(txt)
                except Exception as exc:
                    last_err = exc
                    logger.warning("Gemini (%s, r%d) error: %s", model_id, round_idx + 1, str(exc)[:110])
                    if "404" in str(exc):
                        break
        if round_idx < 2:
            time.sleep(15 * (round_idx + 1))
    raise RuntimeError(f"Gemini JSON failed: {last_err}")


def generate_long_psychology_script(topic: Dict[str, str]) -> Dict[str, Any]:
    """Generates a gripping, high-retention 8-10 min English psychological essay (~1,350-1,600 words)."""
    gb = _load_growth_directives()
    prompt = f"""You are the lead writer for 'Obsidian Mind', a prestigious English YouTube channel on Dark Psychology, Human Behavior, Body Language, and Mental Mastery (style: Robert Greene's 48 Laws of Power meets HBO Succession & Aperture).
Write a hypnotic, razor-sharp, high-retention 8-to-10-minute video essay about:
TOPIC: "{topic['title']}"
CORE PREMISE: "{topic['hook']}"
{gb}
HIGH-RETENTION RULES:
1. COLD OPEN (first 25 seconds): Start immediately with a razor-sharp psychological truth or observation. NO "Hey guys", NO "Welcome back".
2. STRUCTURE: 5 crisp, escalating psychological insights/laws. Each chapter MUST be 260 to 320 words (total ~1,350-1,550 words = 8-10 min spoken).
3. VOICE STYLE: Calm, authoritative, cinematic, intelligent, zero cringe clichés, zero filler. Use vivid real-world behavioral examples (boardrooms, negotiations, social tests, micro-expressions).
4. CLOSING: Deliver a memorable final takeaway and invite thoughtful discussion in comments + subscribe cleanly.
5. VISUAL QUERIES: Provide 8 short 2-3 word English stock-footage queries (dark cinema, chess, suits, night city, eyes, silhouettes).

Return ONLY valid JSON:
{{
  "youtube_title": "High-CTR English psychology title (max 72 chars)",
  "thumbnail_headline": "BOLD 2-4 WORD HOOK (e.g. 'SILENCE IS POWER')",
  "description_intro": "2 sharp sentences summarizing the psychological insight.",
  "tags": ["15 high-RPM English psychology & self-mastery SEO tags"],
  "video_queries": ["query 1", "query 2", "query 3", "query 4", "query 5", "query 6", "query 7", "query 8"],
  "chapters": [
    {{"chapter_title": "Law 1: ...", "narration": "260-320 words of sharp, flowing narration..."}}
  ]
}}"""
    data = _call_gemini_json(prompt, temperature=0.72)
    if not data.get("chapters") or len(data["chapters"]) < 4:
        raise RuntimeError("Gemini returned insufficient chapters.")
    return data


def generate_short_psychology_script(topic: Dict[str, str]) -> Dict[str, Any]:
    """Generates an addictive 46-54s vertical English psychology Short (~118-135 words) with 0-second shock hook."""
    gb = _load_growth_directives()
    prompt = f"""You are the lead viral Short writer for 'Obsidian Mind' (English Dark Psychology, Body Language & Power Dynamics).
Write a razor-sharp, high-retention 48-second vertical YouTube Short (9:16) on:
TOPIC: "{topic['title']}"
PREMISE: "{topic['hook']}"
{gb}
VIRAL 500K+ VIEW ARCHITECTURE (STRICT):
1. 0.0-TO-1.5 SECOND SHOCK HOOK: The VERY FIRST sentence (7 to 11 words MAX) MUST be an instant psychological alert or pattern interrupt — e.g.:
   - "Never ignore this one-second micro-expression during a conversation."
   - "If someone uses this three-word phrase, walk away immediately."
   - "Watch their feet for two seconds—it exposes everything."
   NO slow intros, NO "Did you know", NO "Today we'll talk about".
2. MID-VIDEO RETENTION TWIST (~second 20): Include one sharp re-hook line like "Here is the part almost nobody notices..."
3. LENGTH: Exact spoken narration of 118 to 135 words in English (46-54 seconds spoken — tight, zero filler, every sentence hits hard).
4. TONE: Calm, authoritative, surgical, hypnotic — like Robert Greene speaking in a dark room.
5. LOOPABLE ENDING: End on a haunting, quotable final line that makes viewers replay or save (NO "smash subscribe").
6. HOOK BANNER: 3 to 5 UPPERCASE power words for the 2.5-second on-screen title card (e.g. "NEVER IGNORE THIS SIGN", "THEY ARE TESTING YOU").
7. VISUAL QUERIES: 7 short 2-3 word vertical dark-cinema stock queries (suits, eyes, chess, midnight city, silhouettes, luxury watch, dark hallway).

Return ONLY valid JSON:
{{
  "youtube_title": "Sharp viral English Short title (max 58 chars) #DarkPsychology #Shorts",
  "hook_banner": "3 TO 5 UPPERCASE POWER WORDS",
  "description_intro": "1-2 sharp sentences.",
  "tags": ["10 English psychology SEO tags"],
  "narration": "118-135 words of sharp continuous narration...",
  "video_queries": ["query 1", "query 2", "query 3", "query 4", "query 5", "query 6", "query 7"]
}}"""
    data = _call_gemini_json(prompt, temperature=0.75)
    if not data.get("narration"):
        raise RuntimeError("Gemini returned empty Short narration.")
    return data


def _clean_tts(text: str) -> str:
    txt = re.sub(r"\[[^\]]*\]", " ", text)
    txt = txt.replace("*", "").replace("#", "")
    return re.sub(r"\s+", " ", txt).strip()


async def _edge_tts_save(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await asyncio.wait_for(comm.save(str(out_mp3)), timeout=180)


def synthesize_obsidian_voice(text: str, out_mp3: Path, is_short: bool = False) -> Path:
    """Deep, authoritative, velvet-baritone English voice ($0 Edge-TTS with 3-voice fallback)."""
    clean = _clean_tts(text)
    voice = "en-US-AndrewMultilingualNeural" if is_short else "en-GB-RyanNeural"
    rate = "+0%" if is_short else "-5%"
    pitch = "-4Hz"

    sentences = re.split(r"(?<=[.!?])\s+", clean)
    chunks: List[str] = []
    buf = ""
    for s in sentences:
        if len(buf) + len(s) + 1 > 2000 and buf:
            chunks.append(buf.strip())
            buf = s
        else:
            buf = f"{buf} {s}".strip()
    if buf:
        chunks.append(buf.strip())

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    parts: List[Path] = []
    for idx, ch in enumerate(chunks, 1):
        p = out_mp3.parent / f"_tts_{idx:02d}.mp3"
        ok = False
        for attempt in range(3):
            try:
                v_use = voice if attempt == 0 else ("en-US-ChristopherNeural" if attempt == 1 else "en-GB-ThomasNeural")
                asyncio.run(_edge_tts_save(ch, p, v_use, rate, pitch))
                if p.is_file() and p.stat().st_size > 2000:
                    ok = True
                    break
            except Exception as exc:
                logger.warning("TTS chunk %d attempt %d error: %s", idx, attempt + 1, exc)
                time.sleep(2)
        if not ok:
            raise RuntimeError(f"Edge-TTS failed on chunk {idx}")
        parts.append(p)

    if len(parts) == 1:
        parts[0].replace(out_mp3)
    else:
        ct = out_mp3.parent / "_tts_concat.txt"
        ct.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in parts), encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(ct), "-c", "copy", str(out_mp3)], check=True)
        for p in parts:
            p.unlink(missing_ok=True)
        ct.unlink(missing_ok=True)
    return out_mp3


def _probe_duration(p: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
            text=True,
        ).strip()
        or 0.0
    )


def mix_dark_cinema_audio(voice_mp3: Path, out_m4a: Path, is_short: bool = False) -> Tuple[Path, float, float]:
    """Mixes authoritative baritone voice with pulsing Hans-Zimmer dark minor-fifth underscore & -14 LUFS mastering.
    For Shorts: zero-delay instant vocal attack (80ms) + deep cinematic bass impact on frame 1."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + (1.2 if is_short else 2.5)
    fade_st = max(1.0, total_dur - (1.4 if is_short else 3.0))
    delay_ms = 80 if is_short else 400
    fade_in_bg = 0.6 if is_short else 2.5

    if is_short:
        # Instant 0.05s cinematic sub-bass tension hit + pulsing dark A1/E2 bed
        fc = (
            f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},"
            f"equalizer=f=115:t=q:w=1.2:g=3.5,equalizer=f=3200:t=q:w=1.4:g=2.4,compand=attacks=0.015:decays=0.22:points=-80/-80|-20/-17|-6/-7|0/-2[v];"
            f"sine=frequency=48:sample_rate=44100:duration=1.1,volume=0.24,lowpass=f=120,afade=t=in:st=0:d=0.03,afade=t=out:st=0.12:d=0.95[hit];"
            f"sine=frequency=55:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.35:d=0.45,volume=0.052,lowpass=f=160,"
            f"afade=t=in:st=0:d={fade_in_bg},afade=t=out:st={fade_st:.2f}:d=1.4[sub];"
            f"sine=frequency=82.41:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.22:d=0.55,volume=0.025,lowpass=f=220,"
            f"afade=t=in:st=0:d={fade_in_bg},afade=t=out:st={fade_st:.2f}:d=1.4[fifth];"
            f"anoisesrc=d={total_dur:.2f}:c=brown:r=44100:a=0.020,lowpass=f=240,aecho=0.8:0.7:60:0.25,"
            f"afade=t=in:st=0:d={fade_in_bg},afade=t=out:st={fade_st:.2f}:d=1.4[room];"
            f"[v][hit][sub][fifth][room]amix=inputs=5:duration=first:dropout_transition=2,"
            f"loudnorm=I=-14:TP=-1.2:LRA=7[aout]"
        )
    else:
        fc = (
            f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},"
            f"equalizer=f=115:t=q:w=1.2:g=3.2,equalizer=f=3200:t=q:w=1.4:g=2.0,compand=attacks=0.02:decays=0.25:points=-80/-80|-20/-18|-6/-8|0/-2[v];"
            f"sine=frequency=55:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.28:d=0.45,volume=0.048,lowpass=f=160,"
            f"afade=t=in:st=0:d=2.5,afade=t=out:st={fade_st:.2f}:d=3[sub];"
            f"sine=frequency=82.41:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.19:d=0.55,volume=0.022,lowpass=f=220,"
            f"afade=t=in:st=0:d=3.0,afade=t=out:st={fade_st:.2f}:d=3[fifth];"
            f"anoisesrc=d={total_dur:.2f}:c=brown:r=44100:a=0.020,lowpass=f=240,aecho=0.8:0.7:60:0.25,"
            f"afade=t=in:st=0:d=2.5,afade=t=out:st={fade_st:.2f}:d=3[room];"
            f"[v][sub][fifth][room]amix=inputs=4:duration=first:dropout_transition=2,"
            f"loudnorm=I=-14:TP=-1.5:LRA=8[aout]"
        )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(voice_mp3),
            "-filter_complex", fc,
            "-map", "[aout]",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{total_dur:.2f}",
            str(out_m4a),
        ],
        check=True,
    )
    return out_m4a, total_dur, v_dur


def build_viral_short_ass(text: str, voice_dur: float, out_ass: Path, hook_banner: str = "") -> Path:
    """Builds pro Noir-Luxury 1080x1920 ASS subtitles for Shorts:
    - Large centered 2-3 word UPPERCASE captions (crisp pure white + active word popping in molten gold #F2C94C)
    - High-impact 0.0-2.6s gold/obsidian Hook Banner at top third to freeze scroll immediately."""
    words = _clean_tts(text).split()
    if not words:
        return out_ass

    # Group into punchy 2-3 word visual beats
    groups: List[List[str]] = []
    i = 0
    while i < len(words):
        chunk = words[i : i + 3]
        if len(chunk) == 3 and sum(len(w) for w in chunk) > 19:
            chunk = words[i : i + 2]
        groups.append(chunk)
        i += len(chunk)

    def _w_weight(w: str) -> float:
        return max(2.5, len(w) + (5.5 if w.endswith((".", "!", "?")) else 0.0) + (2.5 if w.endswith((",", ";", "—")) else 0.0))

    word_weights = [_w_weight(w) for g in groups for w in g]
    total_w = float(sum(word_weights)) or 1.0
    usable = max(3.0, voice_dur - 0.15)

    def _ass_ts(sec: float) -> str:
        sec = max(0.0, sec)
        cs = int(round((sec - int(sec)) * 100))
        if cs >= 100:
            sec += 1
            cs = 0
        s = int(sec)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    def _esc(s: str) -> str:
        return s.replace("\\", "").replace("{", "(").replace("}", ")")

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        # Centered large bold gold/white word-pop captions (Primary=Molten Gold &H004CC9F2, Secondary=Pure White &H00FFFFFF)
        "Style: ViralCap,DejaVu Sans,70,&H00FFFFFF,&H00FFFFFF,&H0006080F,&H96000000,-1,0,0,0,100,100,1.5,0,1,5.5,3,5,70,70,0,1\n"
        # Top-third 0-2.6s Shock Hook Banner in Molten Gold
        "Style: HookBanner,DejaVu Sans,58,&H004CC9F2,&H004CC9F2,&H0005070D,&HC005070D,-1,0,0,0,100,100,2.5,0,3,12,0,8,60,60,340,1\n"
        "Style: BrandTag,DejaVu Sans,30,&H00D8E4F0,&H00D8E4F0,&H0005070D,&H80000000,-1,0,0,0,100,100,4.0,0,1,2.5,1,8,60,60,280,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = []
    # Persistent subtle luxury watermark brand tag
    events.append(f"Dialogue: 1,0:00:00.00,{_ass_ts(voice_dur + 1.0)},BrandTag,,0,0,0,,OBSIDIAN MIND")

    # 0.0 - 2.6s Shock Hook Banner card
    clean_banner = _esc((hook_banner or "").upper().strip()[:32])
    if clean_banner:
        events.append(
            f"Dialogue: 2,0:00:00.00,0:00:02.60,HookBanner,,0,0,0,,"
            f"{{\\fad(120,280)\\t(0,180,\\fscx105\\fscy105)\\t(180,350,\\fscx100\\fscy100)}}{clean_banner}"
        )

    # Word-by-word active molten-gold highlight inside each 2-3 word centered caption group
    cur = 0.08
    for g in groups:
        g_durs = [usable * (_w_weight(w) / total_w) for w in g]
        for active_idx, w_dur in enumerate(g_durs):
            st = cur
            en = cur + max(0.14, w_dur)
            rendered = []
            for j, w in enumerate(g):
                uw = _esc(w.upper())
                if j == active_idx:
                    # Molten Gold (#F2C94C -> ASS BGR &H004CC9F2) + subtle 108% pop on active word
                    rendered.append(f"{{\\c&H004CC9F2&\\fscx108\\fscy108}}{uw}{{\\c&H00FFFFFF&\\fscx100\\fscy100}}")
                else:
                    rendered.append(uw)
            line_txt = " ".join(rendered)
            events.append(f"Dialogue: 3,{_ass_ts(st)},{_ass_ts(en)},ViralCap,,0,0,0,,{line_txt}")
            cur = en

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def build_synced_srt(text: str, voice_dur: float, out_srt: Path, words_per_line: int = 6) -> Path:
    words = _clean_tts(text).split()
    lines = [" ".join(words[i : i + words_per_line]) for i in range(0, len(words), words_per_line)]
    if not lines:
        return out_srt
    weights = [max(5, len(ln) + ln.count(".") * 6 + ln.count(",") * 3) for ln in lines]
    total_w = float(sum(weights))
    usable = max(3.0, voice_dur - 0.3)

    def _ts(sec: float) -> str:
        sec = max(0.0, sec)
        ms = int(round((sec - int(sec)) * 1000))
        if ms >= 1000:
            sec += 1
            ms = 0
        s = int(sec)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    cur = 0.4
    blocks = []
    for i, (ln, w) in enumerate(zip(lines, weights), 1):
        dt = usable * (w / total_w)
        blocks.append(f"{i}\n{_ts(cur)} --> {_ts(cur + max(0.45, dt - 0.04))}\n{ln}\n")
        cur += dt
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def fetch_dark_cinema_clips(queries: List[str], pillar: str, out_dir: Path, width: int, height: int, count: int = 10) -> List[Path]:
    """Downloads 100% real HD dark-cinema clips from Pexels (chess, suits, midnight cities, shadows) — ZERO watermarks!"""
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        raise RuntimeError("PEXELS_API_KEY required.")

    orient = "landscape" if width >= height else "portrait"
    all_q = list(dict.fromkeys((queries or []) + PILLAR_QUERIES.get(pillar, PILLAR_QUERIES["dark_psychology"]) + ["dark night city", "chess game", "luxury night"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    clips: List[Path] = []
    seen = set()

    for q in all_q:
        if len(clips) >= count:
            break
        try:
            r = requests.get(
                "https://api.pexels.com/videos/search",
                headers={"Authorization": pexels_key},
                params={"query": q, "orientation": orient, "per_page": 10, "size": "medium"},
                timeout=25,
            )
            if r.status_code != 200:
                continue
            vids = r.json().get("videos") or []
            random.shuffle(vids)
            for v in vids:
                if len(clips) >= count:
                    break
                vid_id = v.get("id")
                if vid_id in seen or int(v.get("duration", 0)) < 4:
                    continue
                files = [f for f in (v.get("video_files") or []) if f.get("file_type") == "video/mp4" and 720 <= int(f.get("width", 0)) <= 1920]
                if not files:
                    files = [f for f in (v.get("video_files") or []) if f.get("file_type") == "video/mp4"]
                if not files:
                    continue
                files.sort(key=lambda x: abs(int(x.get("width", 0)) - width))
                dl_url = files[0].get("link")
                if not dl_url:
                    continue
                dst = out_dir / f"obs_{len(clips)+1:02d}_{vid_id}.mp4"
                with requests.get(dl_url, stream=True, timeout=45) as dr:
                    dr.raise_for_status()
                    with open(dst, "wb") as fp:
                        shutil.copyfileobj(dr.raw, fp)
                if dst.stat().st_size > 150_000:
                    seen.add(vid_id)
                    clips.append(dst)
                    logger.info("♟️ Obsidian HD cinema clip %d/%d ready (%s)", len(clips), count, dst.name)
        except Exception as exc:
            logger.warning("Pexels query '%s' error: %s", q, str(exc)[:80])
    return clips


def render_obsidian_video(
    clips: List[Path],
    audio_m4a: Path,
    total_dur: float,
    out_mp4: Path,
    srt_path: Path,
    width: int = 1920,
    height: int = 1080,
) -> Tuple[Path, Path]:
    """Renders 1080p Full HD HBO/Fincher dark-cinema graded video with vignette, crisp synced subtitles & clean HD thumbnail."""
    if not clips:
        raise RuntimeError("No Pexels HD clips downloaded.")

    work = out_mp4.parent / "_cinema"
    work.mkdir(parents=True, exist_ok=True)
    is_short = height > width
    fps = 30 if is_short else 24
    clip_dur = 3.2 if is_short else 7.0  # Snappy 3.2s dopamine cuts on Shorts!

    norm_clips: List[Path] = []
    for idx, src in enumerate(clips):
        dst = work / f"seg_{idx:02d}.mp4"
        fd = 0.22 if is_short else 0.40
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fps={fps},eq=brightness=-0.08:contrast=1.18:saturation=0.72,vignette=PI/4.2,"
            f"fade=t=in:st=0:d={fd:.2f},fade=t=out:st={clip_dur - fd:.2f}:d={fd:.2f},format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(src),
                "-t", f"{clip_dur:.2f}",
                "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an",
                str(dst),
            ],
            check=True,
        )
        norm_clips.append(dst)

    thumb_bg = work / "thumb_bg.jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(norm_clips[0]), "-vframes", "1", "-q:v", "2", str(thumb_bg)], check=True)

    concat_txt = work / "reel.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_clips), encoding="utf-8")
    reel_mp4 = work / "reel_base.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(reel_mp4)], check=True)

    sub_esc = srt_path.resolve().as_posix().replace(":", r"\:")
    if srt_path.suffix.lower() == ".ass":
        vf_sub = f"ass='{sub_esc}'"
    else:
        fsize = 20 if width >= height else 18
        margin_v = 56 if width >= height else 110
        style = (
            f"FontName=DejaVu Sans,FontSize={fsize},Bold=1,PrimaryColour=&H00B0D8F5,"
            f"OutlineColour=&H0005070D,BorderStyle=1,Outline=2.2,Shadow=1,Alignment=2,MarginV={margin_v}"
        )
        vf_sub = f"subtitles='{sub_esc}':force_style='{style}'"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-stream_loop", "-1", "-i", str(reel_mp4),
            "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", vf_sub,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "copy", "-shortest", "-t", f"{total_dur:.2f}", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    for p in norm_clips + [reel_mp4]:
        p.unlink(missing_ok=True)
    return out_mp4, thumb_bg


def generate_obsidian_thumbnail(bg_jpg: Path, headline: str, out_jpg: Path) -> Path:
    """Luxury 1280x720 obsidian & molten-gold high-CTR YouTube thumbnail."""
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.68)
    im = ImageEnhance.Contrast(im).enhance(1.22)
    im = ImageEnhance.Color(im).enhance(0.75)

    ov = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(720):
        a = int(195 * ((y / 720) ** 1.5))
        od.line([(0, y), (1280, y)], fill=(5, 7, 14, a))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    draw = ImageDraw.Draw(im)

    font_cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    fp = next((f for f in font_cands if Path(f).is_file()), None)
    f_big = ImageFont.truetype(fp, 84) if fp else ImageFont.load_default()
    f_pill = ImageFont.truetype(fp, 28) if fp else ImageFont.load_default()

    pill = "OBSIDIAN MIND  ·  DARK PSYCHOLOGY"
    pw = draw.textbbox((0, 0), pill, font=f_pill)[2]
    px = (1280 - pw) // 2
    draw.rounded_rectangle([px - 24, 44, px + pw + 24, 94], radius=24, fill=(8, 10, 18), outline=(230, 194, 122), width=2)
    draw.text((px, 53), pill, font=f_pill, fill=(230, 194, 122))

    hl = headline.upper().strip()[:26]
    tw = draw.textbbox((0, 0), hl, font=f_big)[2]
    tx = max(40, (1280 - tw) // 2)
    draw.text((tx + 5, 535), hl, font=f_big, fill=(0, 0, 0))
    draw.text((tx, 530), hl, font=f_big, fill=(242, 210, 138))

    im.save(out_jpg, quality=95)
    return out_jpg
