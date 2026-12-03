#!/usr/bin/env python3
"""
Convert an explainer storyboard (`beats.json`) + optional measured voice timings (`lines.json`
from ~/.claude/skills/gemini-tts-video/scripts/voice.py) into a deterministic, frame-accurate
Blender 5.2 animation schedule (`shot_plan.json`).

Usage:
  # Voice-synced mode (recommended — voice first, 3D second):
  python3 storyboard_to_blender_plan.py \
      --beats beats.json \
      --lines lines.json \
      --fps 24 \
      --offset 0.05 \
      --lead 0.10 \
      --tail 1.30 \
      --out shot_plan.json

  # Manual duration mode (no voice yet — uses `duration_sec` on each beat, default 3.0s):
  python3 storyboard_to_blender_plan.py \
      --beats beats.json \
      --fps 24 \
      --out shot_plan.json
"""
import argparse
import json
import math
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    p = argparse.ArgumentParser(description="Build frame-accurate Blender shot_plan.json from beats & voice timings.")
    p.add_argument("--beats", required=True, help="Path to beats.json (list of beat dicts with 'id', optional 'duration_sec', 'shot_type', 'focus_target', 'action', 'text').")
    p.add_argument("--lines", default=None, help="Optional path to lines.json from gemini-tts-video/scripts/voice.py.")
    p.add_argument("--fps", type=int, default=24, help="Blender render FPS (24/30 for Cycles, 60 for Eevee/motion graphics).")
    p.add_argument("--offset", type=float, default=0.05, help="Voice-over start offset in seconds (default 0.05).")
    p.add_argument("--lead", type=float, default=0.10, help="Visual lead time before spoken line in seconds (default 0.10).")
    p.add_argument("--tail", type=float, default=1.30, help="Hold duration after final spoken line in seconds (default 1.30).")
    p.add_argument("--out", required=True, help="Output path for shot_plan.json.")
    args = p.parse_args()

    beats = load_json(args.beats)
    if not isinstance(beats, list) or not beats:
        sys.exit("ERROR: beats.json must be a non-empty JSON array.")

    line_map = {}
    if args.lines:
        raw_lines = load_json(args.lines)
        for item in raw_lines:
            if "id" in item:
                line_map[item["id"]] = item

    plan_beats = []
    cursor_sec = args.offset

    for idx, beat in enumerate(beats):
        bid = beat.get("id", f"beat_{idx + 1:02d}")
        if bid in line_map:
            speech_start = round(args.offset + float(line_map[bid]["start"]), 4)
            speech_end = round(args.offset + float(line_map[bid]["end"]), 4)
        else:
            dur = float(beat.get("duration_sec", 3.0))
            speech_start = round(cursor_sec, 4)
            speech_end = round(cursor_sec + dur, 4)
            cursor_sec = speech_end + float(beat.get("pause_sec", 0.25))

        visual_start_sec = max(0.0, round(speech_start - args.lead, 4))
        visual_start_frame = max(1, int(round(visual_start_sec * args.fps)) + 1)
        speech_start_frame = max(1, int(round(speech_start * args.fps)) + 1)
        speech_end_frame = max(speech_start_frame + 1, int(round(speech_end * args.fps)) + 1)

        entry = {
            "index": idx,
            "id": bid,
            "text": beat.get("text", line_map.get(bid, {}).get("text", "")),
            "shot_type": beat.get("shot_type", "smooth_glide"),
            "focus_target": beat.get("focus_target", ""),
            "action": beat.get("action", "none"),
            "overlay_card": beat.get("overlay_card", ""),
            "speech_start_sec": speech_start,
            "speech_end_sec": speech_end,
            "visual_start_sec": visual_start_sec,
            "visual_start_frame": visual_start_frame,
            "speech_start_frame": speech_start_frame,
            "speech_end_frame": speech_end_frame,
        }
        plan_beats.append(entry)

    # Compute contiguous shot end frames so every beat fills seamlessly until next beat's visual start
    total_sec = round(plan_beats[-1]["speech_end_sec"] + args.tail, 4)
    total_frames = int(math.ceil(total_sec * args.fps))

    for i, b in enumerate(plan_beats):
        if i + 1 < len(plan_beats):
            b["visual_end_frame"] = max(b["visual_start_frame"] + 1, plan_beats[i + 1]["visual_start_frame"] - 1)
        else:
            b["visual_end_frame"] = total_frames
        b["frame_count"] = b["visual_end_frame"] - b["visual_start_frame"] + 1

    out_doc = {
        "fps": args.fps,
        "voice_offset_sec": args.offset,
        "visual_lead_sec": args.lead,
        "tail_hold_sec": args.tail,
        "total_duration_sec": total_sec,
        "total_frames": total_frames,
        "beats": plan_beats,
    }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out_doc, f, ensure_ascii=False, indent=2)

    print(f"Wrote {args.out}: {len(plan_beats)} beats, {total_frames} frames ({total_sec:.2f}s @ {args.fps} fps)")


if __name__ == "__main__":
    main()
