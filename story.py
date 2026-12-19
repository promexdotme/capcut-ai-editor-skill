"""Compile a story and optionally call a user-configured WAV service."""
import argparse
import io
import json
import os
import re
import urllib.request
import wave
from pathlib import Path

from edit import compile_plan


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Use the final speech endpoint directly")


def speak(row):
    url = os.environ["STORY_TTS_URL"]
    if not url.startswith("https://"):
        raise ValueError("Use HTTPS")
    payload = {k: row[k] for k in ("voice", "text")}
    headers = {"Content-Type": "application/json", "Accept": "audio/wav",
               "Authorization": "Bearer " + os.environ["STORY_TTS_TOKEN"]}
    request = urllib.request.Request(url, json.dumps(payload).encode(), headers)
    with urllib.request.build_opener(NoRedirect).open(request, timeout=90) as response:
        data = response.read(32000001)
    if len(data) > 32000000:
        raise ValueError("WAV exceeds 32 MB")
    with wave.open(io.BytesIO(data)) as wav:
        count = wav.getnframes()
        if not count or len(wav.readframes(count)) != count*wav.getsampwidth()*wav.getnchannels():
            raise ValueError("Empty or truncated WAV")
    return data


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("script", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--tts", action="store_true")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--no-subs", action="store_true")
    args = cli.parse_args()
    story = json.loads(args.script.read_text(encoding="utf-8-sig"))
    root = args.output
    scenes, seen = [], set()
    notes = ["# " + story["title"]]
    for row in story["lines"]:
        key, shot = row["id"], row["shot"]
        if not all(re.fullmatch("[a-z0-9_-]+", x) for x in (key, shot)) or key in seen:
            cli.error("Use unique lowercase line IDs and simple shot names")
        seen.add(key)
        motion = row.get("motion", "hold")
        pause = row.get("pause_ms", 0)
        if motion not in ("hold","push","pull") or type(pause) is not int or pause < 0:
            cli.error("Check motion and pause_ms")
        if not row["voice"].strip() or not row["text"].strip():
            cli.error("Missing voice or spoken text")
        scene = dict(png=shot+".png", wav=key+".wav", motion=motion, pause_ms=pause)
        if not args.no_subs:
            scene["srt"] = key+".srt"
        scenes.append(scene)
        notes.extend(["", f"## {key} - {row['voice']}", row["text"], "",
                      f"{shot}.png - {story['shots'][shot]}", "",
                      f"{key}.wav" + ("" if args.no_subs else f" + {key}.srt"),
                      f"{motion}, then {pause} ms pause"])
    plan = dict(ratio=story.get("ratio","9:16"), scenes=scenes)
    if not scenes or plan["ratio"] not in ("9:16","16:9","1:1"):
        cli.error("Check scenes and ratio")
    root.mkdir(parents=True, exist_ok=True)
    snapshot = root/"script.json"
    if snapshot.exists():
        if json.loads(snapshot.read_bytes()) != story:
            cli.error("Script changed. Use a fresh output directory to avoid stale audio.")
    elif any(root.iterdir()):
        cli.error("Start with an empty output directory")
    for name, content in [("script.json",json.dumps(story,indent=2)),
                          ("shots.md","\n".join(notes)),("plan.json",json.dumps(plan,indent=2))]:
        path = root/name
        if path.exists():
            if path.read_text(encoding="utf8") != content:
                cli.error("Existing output differs. Use a fresh directory.")
        else:
            with path.open("x",encoding="utf8") as f:
                f.write(content)
    if args.tts:
        for row, scene in zip(story["lines"], scenes):
            path = root/scene["wav"]
            if not path.exists():
                data = speak(row)
                with path.open("xb") as f:
                    f.write(data)
    missing = sorted({s[k] for s in scenes for k in ("wav","png","srt")
                      if k in s and not (root/s[k]).is_file()})
    print(root/"plan.json", len(scenes), "lines. Missing:", ", ".join(missing) or "none")
    if args.check:
        if missing:
            cli.error("Supply the listed media first")
        draft = compile_plan((root/"plan.json").resolve(), {"materials": {}, "tracks": []})
        print(draft["duration"]/1000000, "seconds including pauses")


if __name__ == "__main__":
    main()
