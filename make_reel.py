"""Local 1080x1920 vertical Reel generator using OpenJarvis Kokoro TTS, headless Chrome, and PyAV."""

import argparse
import io
import json
import shutil
import subprocess
import tempfile
import urllib.request
import wave
from pathlib import Path

import av
import numpy as np

CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
TTS_URL = "http://127.0.0.1:8000/v1/speech/synthesize"
WIDTH, HEIGHT, FPS = 1080, 1920, 30

SCENES = [
    {
        "kicker": "AI INCOME WORKFLOW · BD",
        "accent": "#7CC4FA",
        "badge": "3 HOURS → 60 SECONDS",
        "headline": "Stop spending 3 hours on client reports.",
        "sub": "Bangladeshi freelancers are finishing this in 60 seconds with Claude.",
        "card_title": "Q4 Client Report · Ready",
        "card_lines": [
            "✓ Executive Summary Table",
            "✓ Regional Margin Breakdown",
            "✓ 3 Key Risk Callouts",
        ],
        "caption": "3 hours of client work → 60 seconds with Claude.",
        "voice": "This client report normally takes three hours. With Claude, you can finish it in sixty seconds, and Bangladeshi freelancers are already getting paid for this.",
    },
    {
        "kicker": "THE #1 MISTAKE",
        "accent": "#E67E78",
        "badge": "WHY CLIENTS DON'T PAY",
        "headline": "Stop using AI like Google.",
        "sub": "Vague 3-word prompts create generic output nobody pays for.",
        "card_title": "✗ Bad Prompt",
        "card_lines": [
            "\"Write a sales report for my client\"",
            "→ Generic fluff & filler",
            "→ Zero real numbers or structure",
        ],
        "caption": "Most people use AI like Google and get generic garbage.",
        "voice": "Most people use AI like Google. They type write a report, get generic garbage, and wonder why clients will not pay.",
    },
    {
        "kicker": "STEP 01 OF 03",
        "accent": "#7CC4FA",
        "badge": "REAL CONTEXT",
        "headline": "Attach the raw file first.",
        "sub": "Never summarize by hand—drop the messy CSV, brief, or notes straight in.",
        "card_title": "Claude · Attached Context",
        "card_lines": [
            "📎 Q4-Sales-Raw.csv (142 KB)",
            "📎 Client-Brief-Notes.txt",
            "Mode: Deep Analysis",
        ],
        "caption": "Step 1: Attach the client's raw CSV, brief, or messy notes.",
        "voice": "Here is the exact three-part workflow that works. First, attach the real raw file: your client's CSV, brief, or messy notes.",
    },
    {
        "kicker": "STEP 02 OF 03",
        "accent": "#E5A95C",
        "badge": "SHARP ROLE",
        "headline": "Assign a senior expert role.",
        "sub": "Tell Claude exactly who to think like—and ban filler.",
        "card_title": "Claude · System Role",
        "card_lines": [
            "\"Act as a senior financial analyst.\"",
            "\"Skip all intro fluff and filler.\"",
            "\"Highlight margins, variance & top 3 risks.\"",
        ],
        "caption": "Step 2: Give Claude a senior role and ban filler.",
        "voice": "Second, give Claude a sharp role. Tell it: act as a senior analyst, skip filler, and highlight the key risks.",
    },
    {
        "kicker": "STEP 03 OF 03",
        "accent": "#5CC993",
        "badge": "LOCK THE FORMAT",
        "headline": "Demand a ready-to-send file.",
        "sub": "Specify the exact structure so you don't spend an hour reformatting.",
        "card_title": "✓ Deliverable Generated",
        "card_lines": [
            "DOCX  Executive-Briefing.docx",
            "• 1-Page Executive Table",
            "• Actionable Next Steps · Ready to send",
        ],
        "caption": "Step 3: Lock the format for agency-grade client work.",
        "voice": "Third, lock the format. Ask for a clean executive summary table and a ready-to-send Word doc. In seconds, you have agency-grade work.",
    },
    {
        "kicker": "START EARNING FASTER",
        "accent": "#7CC4FA",
        "badge": "FREE PROMPT TEMPLATE",
        "headline": "Comment \"CLAUDE\" below.",
        "sub": "Upwork · Fiverr · Dhaka Corporate Jobs — speed like this prints money.",
        "card_title": "What You Get Free",
        "card_lines": [
            "→ Exact 3-Part Claude Prompt Template",
            "→ Client Report & Upwork Proposal Pack",
            "→ Follow for daily AI income workflows",
        ],
        "caption": "Comment CLAUDE for the free prompt template & follow!",
        "voice": "Whether you are on Upwork, Fiverr, or a Dhaka office job, speed like this prints money. Comment CLAUDE for the free prompt template, and follow for daily workflows.",
    },
]

CAPTION_TEXT = """Turn 3 hours of client work into 60 seconds with Claude ⚡

Most people use AI like Google and get generic output nobody pays for. Use this 3-part Claude workflow instead:
1. Attach the raw file (CSV, brief, or messy notes)
2. Assign a sharp senior role (ban filler)
3. Lock the exact deliverable format (table + ready-to-send Word doc)

👇 Comment "CLAUDE" and I'll send you the exact copy-paste prompt template!

Follow for daily practical AI & Claude workflows for Bangladeshi freelancers, students, and professionals.

#ClaudeAI #AITools #FreelancingBangladesh #UpworkBangladesh #FiverrBangladesh #AIWorkflow #ProductivityTips #MakeMoneyWithAI #BangladeshTech #Dhaka

---
PINNED COMMENT TO POST RIGHT AFTER UPLOADING:
Comment "CLAUDE" below and I'll reply with the free 3-part prompt template! 🚀
"""


def synthesize_wav(text, tts_url):
    data = json.dumps({"text": text}).encode("utf-8")
    req = urllib.request.Request(tts_url, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = resp.read()
    with wave.open(io.BytesIO(raw), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        frames = wf.readframes(wf.getnframes())
    assert sw == 2, f"Expected 16-bit PCM WAV, got {sw}"
    pcm = np.frombuffer(frames, dtype=np.int16)
    if ch > 1:
        pcm = pcm.reshape(-1, ch).mean(axis=1).astype(np.int16)
    return sr, pcm


def scene_html(scene, index, total):
    accent = scene["accent"]
    lines_html = "".join(f'<div class="card-line">{line}</div>' for line in scene["card_lines"])
    dots_html = "".join(
        f'<span class="dot{" active" if i == index else ""}"></span>' for i in range(total)
    )
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #090B10; color: #ECEFF5;
    font-family: "Segoe UI Variable Display", "Segoe UI", system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  body {{
    background:
      radial-gradient(circle at 50% 24%, {accent}28, transparent 48%),
      radial-gradient(circle at 80% 78%, rgba(229,169,92,0.10), transparent 45%),
      #090B10;
    display: flex; flex-direction: column; justify-content: space-between;
    padding: 150px 76px 260px;
  }}
  .top {{
    display: flex; align-items: center; justify-content: space-between;
  }}
  .kicker {{
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 28px; font-weight: 600; letter-spacing: 0.16em;
    color: {accent}; text-transform: uppercase;
  }}
  .dots {{ display: flex; gap: 12px; }}
  .dot {{
    width: 14px; height: 14px; border-radius: 999px;
    background: rgba(255,255,255,0.16);
  }}
  .dot.active {{
    width: 44px; background: {accent};
    box-shadow: 0 0 18px {accent}88;
  }}
  .hero {{
    display: flex; flex-direction: column; gap: 36px; margin-top: 20px;
  }}
  .badge {{
    align-self: flex-start;
    padding: 14px 28px; border-radius: 999px;
    background: {accent}1E; border: 2px solid {accent}66;
    color: {accent};
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 28px; font-weight: 700; letter-spacing: 0.08em;
  }}
  h1 {{
    font-size: 86px; line-height: 1.08; font-weight: 800;
    letter-spacing: -0.025em; color: #FFFFFF;
  }}
  .sub {{
    font-size: 38px; line-height: 1.4; color: #A9B4C4; font-weight: 400;
  }}
  .card {{
    margin-top: 12px;
    padding: 44px 46px; border-radius: 34px;
    background: rgba(17, 21, 30, 0.86);
    border: 2px solid rgba(255,255,255,0.11);
    border-top: 4px solid {accent};
    box-shadow: 0 32px 72px rgba(0,0,0,0.55);
    display: flex; flex-direction: column; gap: 24px;
  }}
  .card-title {{
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 30px; font-weight: 700; color: {accent};
    letter-spacing: 0.04em;
  }}
  .card-line {{
    font-size: 36px; line-height: 1.38; color: #ECEFF5;
    padding: 20px 26px; border-radius: 18px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    font-weight: 500;
  }}
  .caption-bar {{
    padding: 30px 36px; border-radius: 26px;
    background: rgba(9, 11, 16, 0.92);
    border: 2px solid {accent}55;
    text-align: center;
    font-size: 40px; line-height: 1.3; font-weight: 700; color: #FFFFFF;
    box-shadow: 0 18px 44px rgba(0,0,0,0.55);
  }}
</style>
</head>
<body>
  <div class="top">
    <span class="kicker">{scene["kicker"]}</span>
    <div class="dots">{dots_html}</div>
  </div>
  <div class="hero">
    <div class="badge">{scene["badge"]}</div>
    <h1>{scene["headline"]}</h1>
    <p class="sub">{scene["sub"]}</p>
    <div class="card">
      <div class="card-title">{scene["card_title"]}</div>
      {lines_html}
    </div>
  </div>
  <div class="caption-bar">{scene["caption"]}</div>
</body>
</html>"""


def render_png(html_path, png_path, chrome_path):
    result = subprocess.run(
        [
            str(chrome_path),
            "--headless=new",
            "--disable-gpu",
            f"--user-data-dir={html_path.parent / 'chrome-profile'}",
            f"--window-size={WIDTH},{HEIGHT}",
            "--force-device-scale-factor=1",
            "--hide-scrollbars",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=30,
    )
    if result.returncode or not png_path.is_file():
        details = result.stderr.strip()
        raise RuntimeError(f"Chrome did not render {html_path.name} (exit {result.returncode}). {details}")


def load_rgb(png_path):
    with av.open(str(png_path)) as container:
        frame = next(container.decode(video=0))
        arr = frame.to_ndarray(format="rgb24")
    return arr[:HEIGHT, :WIDTH, :]


def build_reel(out_dir, *, chrome_path=CHROME, tts_url=TTS_URL):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4_path = out_dir / "reel-01-claude-60s-report.mp4"

    with tempfile.TemporaryDirectory(dir=out_dir.resolve()) as tmp_name:
        tmp = Path(tmp_name)
        staged_mp4 = tmp / mp4_path.name
        sample_rate = None
        segments = []
        audio_chunks = []

        for idx, scene in enumerate(SCENES):
            sr, pcm = synthesize_wav(scene["voice"], tts_url)
            if sample_rate is None:
                sample_rate = sr
            assert sr == sample_rate, f"Sample rate mismatch: {sr} vs {sample_rate}"

            pad = np.zeros(int(sample_rate * 0.28), dtype=np.int16)
            seg_pcm = np.concatenate([pcm, pad])
            audio_chunks.append(seg_pcm)

            html_path = tmp / f"scene_{idx}.html"
            png_path = tmp / f"scene_{idx}.png"
            html_path.write_text(scene_html(scene, idx, len(SCENES)), encoding="utf-8")
            render_png(html_path, png_path, chrome_path)
            rgb = load_rgb(png_path)
            segments.append((rgb, len(seg_pcm) / sample_rate))
            print(f"Scene {idx + 1}/{len(SCENES)}: {len(seg_pcm) / sample_rate:.2f}s", flush=True)

        full_audio = np.concatenate(audio_chunks)
        total_seconds = len(full_audio) / sample_rate
        print(f"Total duration: {total_seconds:.2f}s @ {sample_rate}Hz", flush=True)

        with av.open(str(staged_mp4), mode="w") as out:
            vstream = out.add_stream("libx264", rate=FPS)
            vstream.width = WIDTH
            vstream.height = HEIGHT
            vstream.pix_fmt = "yuv420p"
            vstream.options = {"crf": "20", "preset": "medium", "movflags": "+faststart"}

            astream = out.add_stream("aac", rate=sample_rate)
            astream.layout = "mono"
            astream.bit_rate = 128000

            # Encode video with smooth 6-frame crossfades between scenes
            fade_frames = 6
            for s_idx, (rgb, dur) in enumerate(segments):
                n_frames = max(1, int(round(dur * FPS)))
                next_rgb = segments[s_idx + 1][0] if s_idx + 1 < len(segments) else None
                for f in range(n_frames):
                    if next_rgb is not None and f >= n_frames - fade_frames:
                        alpha = (f - (n_frames - fade_frames) + 1) / (fade_frames + 1)
                        blended = (rgb.astype(np.float32) * (1.0 - alpha) + next_rgb.astype(np.float32) * alpha).astype(np.uint8)
                        frame = av.VideoFrame.from_ndarray(blended, format="rgb24")
                    else:
                        frame = av.VideoFrame.from_ndarray(rgb, format="rgb24")
                    for pkt in vstream.encode(frame):
                        out.mux(pkt)

            for pkt in vstream.encode():
                out.mux(pkt)

            # Encode audio in 1024-sample chunks
            chunk_size = 1024
            pts = 0
            for start in range(0, len(full_audio), chunk_size):
                chunk = full_audio[start : start + chunk_size]
                aframe = av.AudioFrame.from_ndarray(chunk.reshape(1, -1), format="s16", layout="mono")
                aframe.sample_rate = sample_rate
                aframe.pts = pts
                pts += len(chunk)
                for pkt in astream.encode(aframe):
                    out.mux(pkt)

            for pkt in astream.encode():
                out.mux(pkt)

        staged_mp4.replace(mp4_path)
        (out_dir / "caption.txt").write_text(CAPTION_TEXT.strip() + "\n", encoding="utf-8")

    print("DONE:", mp4_path, mp4_path.stat().st_size, "bytes", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "out_dir", nargs="?", type=Path, default=Path("rendered"),
        help="Output directory (default: rendered)",
    )
    parser.add_argument("--chrome", type=Path, help="Path to the Chrome executable")
    parser.add_argument("--tts-url", default=TTS_URL, help="OpenJarvis speech synthesis URL")
    args = parser.parse_args()

    chrome_path = args.chrome
    if chrome_path is None:
        discovered = shutil.which("chrome") or shutil.which("google-chrome")
        chrome_path = Path(discovered) if discovered else CHROME
    if not chrome_path.is_file():
        parser.error("Chrome executable not found. Pass its path with --chrome.")

    build_reel(args.out_dir, chrome_path=chrome_path.resolve(), tts_url=args.tts_url)


if __name__ == "__main__":
    main()
