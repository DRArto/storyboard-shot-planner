# Storyboard Shot Planner

Turn a script into a timed shot list, 10-second generation chunks and subtitles.

AI video tools generate short clips. Creators waste credits when a 30-second script does not fit the clips they can make. This planner splits your script first, so every generation has a job.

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

Roadmap: Hindi word-rate profiles, CSV storyboard import. MIT licensed.
