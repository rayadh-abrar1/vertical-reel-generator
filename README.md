# Vertical Reel Generator

Turn Python scene definitions into narrated 9:16 videos on your own machine. This standalone tool grew out of my JARVIS workflow and uses OpenJarvis Kokoro for local narration. Edit the visuals and narration in one place, then render an MP4 with timing driven by the generated speech. [View the generator](make_reel.py)

## Demo

The included six-scene reel walks through a Claude-assisted reporting workflow. It shows how to provide a source file, specify the analysis, and request a structured deliverable. The Claude report screens are scripted HTML/CSS illustrations, and the reel's timing and earnings claims are part of the script. [View the demo MP4](demo.mp4)

| Property | Verified output |
| --- | --- |
| Duration | 61.51 seconds |
| Frame size | 1080 × 1920 (9:16) |
| Frame rate | 30 fps |
| Video | H.264 |
| Audio | AAC, mono, 24 kHz |

The Python source passed a syntax check. FFmpeg confirmed the stream metadata and decoded the full video and audio streams successfully.

## Rendering pipeline

```mermaid
flowchart LR
    Scenes[Python scene definitions] --> HTML[HTML/CSS templates]
    Scenes --> Speech[OpenJarvis Kokoro narration]
    HTML --> Chrome[Headless Chrome PNG screenshots]
    Chrome --> Blend[NumPy RGB frame blending]
    Speech --> Timing[PCM audio and scene timing]
    Timing --> Blend
    Timing --> Encode[PyAV encoding and muxing]
    Blend --> Encode
    Encode --> MP4[H.264 and AAC MP4]
```

- **Visuals.** `scene_html()` builds the layout for each scene. Headless Chrome captures a 1080 × 1920 PNG, and PyAV decodes it to an RGB array for frame processing.
- **Narration and timing.** `synthesize_wav()` sends each scene's narration to the local Kokoro endpoint and reads 16-bit PCM audio. The generator converts multichannel responses to mono and holds each scene for the length of its narration plus 0.28 seconds of silence.
- **Transitions and export.** NumPy blends the final six frames of each outgoing scene into the next scene. PyAV encodes the frames at 30 fps and muxes them with the AAC narration into an MP4.

## Run locally

The commands below use Windows PowerShell. The tested setup uses Python 3.13, Google Chrome, and OpenJarvis with Kokoro enabled. Follow the upstream instructions to install OpenJarvis, then start its API server on `127.0.0.1:8000`. [OpenJarvis installation](https://github.com/open-jarvis/OpenJarvis/blob/main/docs/getting-started/installation.md)

In your OpenJarvis environment, start the service if it is not already running.

```powershell
jarvis serve --host 127.0.0.1 --port 8000
```

In a second PowerShell window, clone the project and render the demo.

```powershell
git clone https://github.com/rayadh-abrar1/vertical-reel-generator.git
cd vertical-reel-generator
curl.exe --fail http://127.0.0.1:8000/v1/speech/tts/health
python -m pip install -r requirements.txt
python make_reel.py
```

The health response should show `available: true` and `backend: kokoro`. The render writes `rendered/reel-01-claude-60s-report.mp4` and `rendered/caption.txt`. Kokoro voice and speed settings affect the duration of a new render.

Pass an output directory to keep renders separate. Use `--chrome` to specify a Chrome executable and `--tts-url` to specify a different OpenJarvis synthesis URL. The speech endpoint accepts JSON with `text` and returns 16-bit PCM WAV audio. [OpenJarvis speech endpoint implementation](https://github.com/open-jarvis/OpenJarvis/blob/main/src/openjarvis/server/api_routes.py)

```powershell
python make_reel.py my-reel --chrome 'C:\Program Files\Google\Chrome\Application\chrome.exe'
```

## Make your own reel

1. Edit `SCENES` in `make_reel.py`. Each scene defines its headline, supporting copy, card content, accent color, on-screen caption, and narration (`voice`).
2. Edit `CAPTION_TEXT` for the companion post caption.
3. Run `python make_reel.py my-reel`. The MP4 filename is set in `build_reel()`.

## License

The Python source is available under the MIT License. [Read the license](LICENSE)
