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
                    client = genai.Client(api_key=key, http_options={"api_version": "v1beta"})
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
    """Generates an addictive 50-58s vertical English psychology Short (~125-145 words)."""
    gb = _load_growth_directives()
    prompt = f"""You are the writer for 'Obsidian Mind' (English Dark Psychology, Body Language & Power Dynamics).
Write a viral, razor-sharp 55-second vertical YouTube Short (9:16) on:
TOPIC: "{topic['title']}"
{gb}
RULES:
1. SECOND-ZERO HOOK: First 7 words must hit like a psychological revelation.
2. LENGTH: Exact spoken narration of 125 to 145 words in English (50-58 seconds spoken).
3. TONE: Calm, authoritative, surgical, hypnotic — like Robert Greene speaking in a dark room.
4. ENDING: Punchy closing line that makes viewers save/comment (NO "smash subscribe").
5. VISUAL QUERIES: 5 short 2-3 word vertical dark-cinema stock queries.

Return ONLY valid JSON:
{{
  "youtube_title": "Sharp viral English Short title (max 60 chars) #DarkPsychology #Shorts",
  "description_intro": "1-2 sharp sentences.",
  "tags": ["10 English psychology SEO tags"],
  "narration": "125-145 words of sharp continuous narration...",
  "video_queries": ["query 1", "query 2", "query 3", "query 4", "query 5"]
}}"""
    data = _call_gemini_json(prompt, temperature=0.72)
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


def mix_dark_cinema_audio(voice_mp3: Path, out_m4a: Path) -> Tuple[Path, float, float]:
    """Mixes authoritative baritone voice with pulsing Hans-Zimmer dark minor-fifth underscore & -14 LUFS mastering."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + 2.5
    fade_st = max(1.0, total_dur - 3.0)

    # Pulsing dark A1 (55Hz) + E2 (82.4Hz) cinematic minor fifth with slow breathing tremolo + warm room air
    fc = (
        f"[0:a]aresample=44100,adelay=400|400,"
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
    fps = 24
    clip_dur = 7.0 if width >= height else 4.8  # Tighter high-retention cinema pacing!

    norm_clips: List[Path] = []
    for idx, src in enumerate(clips):
        dst = work / f"seg_{idx:02d}.mp4"
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fps={fps},eq=brightness=-0.08:contrast=1.15:saturation=0.72,vignette=PI/4.5,"
            f"fade=t=in:st=0:d=0.40,fade=t=out:st={clip_dur - 0.40:.2f}:d=0.40,format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(src),
                "-t", f"{clip_dur:.2f}",
                "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-an",
                str(dst),
            ],
            check=True,
        )
        norm_clips.append(dst)

    thumb_bg = work / "thumb_bg.jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2.0", "-i", str(norm_clips[0]), "-vframes", "1", "-q:v", "2", str(thumb_bg)], check=True)

    concat_txt = work / "reel.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_clips), encoding="utf-8")
    reel_mp4 = work / "reel_base.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(reel_mp4)], check=True)

    srt_esc = srt_path.resolve().as_posix().replace(":", r"\:")
    fsize = 20 if width >= height else 18
    margin_v = 56 if width >= height else 110
    style = (
        f"FontName=DejaVu Sans,FontSize={fsize},Bold=1,PrimaryColour=&H00B0D8F5,"
        f"OutlineColour=&H0005070D,BorderStyle=1,Outline=2.2,Shadow=1,Alignment=2,MarginV={margin_v}"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-stream_loop", "-1", "-i", str(reel_mp4),
            "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", f"subtitles='{srt_esc}':force_style='{style}'",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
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
