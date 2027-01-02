#!/usr/bin/env python3
"""Turn a script into a timed shot list, generation chunks and subtitles."""
import argparse
import json
import re
import sys

PAUSE_RE = re.compile(r"^\[pause(?:\s+(\d+(?:\.\d+)?))?\]$", re.IGNORECASE)

# Narration pace differs by language: Hindi voiceover typically lands
# slower than English at the same delivery energy, so a Hindi script
# planned at the English rate overruns its target. Profiles are starting
# points only -- an explicit --wps always wins.
LANGUAGE_WPS = {"english": 2.5, "hindi": 2.0}


def resolve_wps(language="english", wps=None):
    """Effective words-per-second: explicit --wps beats the profile."""
    if language not in LANGUAGE_WPS:
        raise ValueError(
            f"unknown language {language!r}: "
            f"choose from {', '.join(sorted(LANGUAGE_WPS))}")
    if wps is not None:
        if wps <= 0:
            raise ValueError("--wps must be greater than 0")
        return wps
    return LANGUAGE_WPS[language]


def plan(lines, duration=30.0, chunk=10.0, wps=2.5):
    if duration <= 0:
        raise ValueError("--duration must be greater than 0")
    if chunk <= 0:
        raise ValueError("--chunk must be greater than 0")
    if wps <= 0:
        raise ValueError("--wps must be greater than 0")
    lines = [l.strip() for l in lines if l.strip()]
    if not lines:
        raise ValueError("script is empty: add one narration line per shot")
    # A line that is only "[pause]" or "[pause 2.5]" is a silent beat. It
    # keeps its exact seconds (a beat you planned should not shrink when the
    # script is scaled); speech lines share the remaining target time.
    pauses = []
    for line in lines:
        m = PAUSE_RE.match(line)
        pauses.append(float(m.group(1)) if m and m.group(1) else
                      1.0 if m else None)
    pause_total = sum(p for p in pauses if p is not None)
    if pause_total >= duration:
        raise ValueError(
            f"pauses total {pause_total:g}s, leaving no room in a "
            f"{duration:g}s target")
    if all(p is not None for p in pauses):
        raise ValueError("script is only pauses: add a narration line")
    raw = [p if p is not None else max(1.2, len(l.split()) / wps)
           for l, p in zip(lines, pauses)]
    total = sum(raw)
    speech_raw = total - pause_total
    scale = (duration - pause_total) / speech_raw
    shots, t = [], 0.0
    for i, (line, r, p) in enumerate(zip(lines, raw, pauses), 1):
        d = round(p, 2) if p is not None else round(r * scale, 2)
        shots.append({"shot": i, "start": round(t, 2), "end": round(t + d, 2),
                      "seconds": d, "chunk": int(t // chunk) + 1, "line": line,
                      "pause": p is not None})
        t += d
    return shots, total


def ts(sec):
    total_ms = int(round(sec * 1000))
    s, ms = divmod(total_ms, 1000)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d},{ms:03d}"


def to_srt(shots):
    # Pauses are silence, so they get no subtitle cue; renumber the rest.
    spoken = [s for s in shots if not s.get("pause")]
    return "\n\n".join(
        f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['line']}"
        for i, s in enumerate(spoken, 1)) + "\n"


def to_md(shots):
    rows = "\n".join(
        f"| {s['shot']} | {s['start']:.1f}-{s['end']:.1f}s | {s['chunk']} "
        f"| {s['line'].replace('|', chr(92) + '|')} |" for s in shots)
    return "| Shot | Time | Chunk | Line |\n|---|---|---|---|\n" + rows + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script", help="text file, one narration line per shot")
    p.add_argument("--duration", type=float, default=30, help="target seconds")
    p.add_argument("--chunk", type=float, default=10,
                   help="generation chunk size in seconds")
    p.add_argument("--language", choices=sorted(LANGUAGE_WPS),
                   default="english",
                   help="narration language profile (hindi plans at a "
                        "slower default pace)")
    p.add_argument("--wps", type=float, default=None,
                   help="narration words per second "
                        "(overrides the --language profile)")
    p.add_argument("--srt", help="also write subtitles to this .srt path")
    p.add_argument("--md", help="also write the shot list to this .md path")
    p.add_argument("--json", action="store_true",
                   help="print the plan as JSON for pipelines instead of Markdown")
    a = p.parse_args(argv)
    try:
        with open(a.script, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError as exc:
        print(f"error: cannot read {a.script}: {exc.strerror}", file=sys.stderr)
        return 2
    try:
        wps = resolve_wps(a.language, a.wps)
        shots, raw = plan(lines, a.duration, a.chunk, wps=wps)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    warning = None
    if raw > a.duration * 1.15:
        warning = (f"script naturally runs ~{raw:.0f}s for a {a.duration:.0f}s "
                   "target. Cut words or speak faster.")
    if a.json:
        print(json.dumps({"duration": a.duration, "chunk": a.chunk,
                          "language": a.language, "wps": wps, "natural_seconds": round(raw, 2),
                          "warning": warning, "shots": shots}, indent=2))
    else:
        if warning:
            print(f"WARNING: {warning}")
        print(to_md(shots))
    if a.srt:
        with open(a.srt, "w", encoding="utf-8") as fh:
            fh.write(to_srt(shots))
        print("Wrote", a.srt, file=sys.stderr if a.json else sys.stdout)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as fh:
            fh.write(to_md(shots))
        print("Wrote", a.md, file=sys.stderr if a.json else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
