# Storyboard Shot Planner

Turn a script into a timed shot list, 10-second generation chunks and subtitles.

AI video tools generate short clips. Creators waste credits when a 30-second script does not fit the clips they can make. This planner splits your script first, so every generation has a job.

## How to use (step by step)

No install and no dependencies — you only need Python 3.9+.

1. Clone the repo and enter it:
   ```bash
   git clone https://github.com/DRArto/storyboard-shot-planner.git
   cd storyboard-shot-planner
   ```
2. Check Python is available: `python3 --version` (3.9 or newer).
3. Write your script as a plain text file, one narration line per shot (see `examples/script.txt`). A line containing only `[pause]` or `[pause 2.5]` is a silent beat.
4. Plan it for your target length and generation chunk size:
   ```bash
   python3 shot_planner.py examples/script.txt --duration 30 --chunk 10
   ```
5. Read the timed shot list — each shot shows its start-end time and which generation chunk it belongs to:
   ```text
   | Shot | Time | Chunk | Line |
   | 1 | 0.0-5.1s | 1 | You scroll for seven hours a day. |
   | 2 | 5.1-10.2s | 1 | Ancient humans had no phone at all. |
   ```
6. Generate one clip per chunk, in order, then join them. If the plan warns the script is too long, cut lines before generating.
7. Optional exports:
   ```bash
   python3 shot_planner.py examples/script.txt --duration 30 --srt output.srt --md shots.md
   ```

### Options
- `--duration SECONDS` — target video length.
- `--chunk SECONDS` — generation chunk size (default 10).
- `--language english|hindi` — narration pace profile (English 2.5 wps, Hindi 2.0 wps, since Hindi voiceover usually lands slower).
- `--wps N` — narration pace in words per second; overrides the `--language` profile.
- `--srt FILE` / `--md FILE` — also write subtitles / Markdown shot list.
- `--json` — whole plan as JSON for pipelines.
- `python3 shot_planner.py --help` — full help. Tests: `python3 -m unittest discover -s tests -v`.

## Quick start
```bash
python3 shot_planner.py examples/script.txt --duration 30 --chunk 10
python3 shot_planner.py examples/script.txt --duration 30 --srt output.srt --md shots.md
python3 shot_planner.py examples/script.txt --duration 30 --json   # pipe into your pipeline
```

One line in the script = one shot / narration line. A line that is only `[pause]` (1 second) or `[pause 2.5]` is a silent beat: it keeps its exact seconds in the plan, the narration lines share the remaining time, and it gets no subtitle cue in the `.srt`.

## What it does
- Estimates speaking time per line (words per second) and warns if the script is too long for the target duration.
- Allocates start/end times that sum to your target.
- Groups shots into generation chunks (default 10s) for Veo-style tools.
- Exports a Markdown shot list and an `.srt` subtitle file you can upload.
- `--json` prints the whole plan (shots, chunks, natural runtime, warning) for scripts and schedulers; invalid durations, chunk sizes, pace or an empty script fail with a clear error instead of a traceback.

## Who this helps
Short-video creators planning before generating: stickman explainers, story Shorts, boss-battle episodes, tutorials.

Roadmap: CSV storyboard import. MIT licensed.
