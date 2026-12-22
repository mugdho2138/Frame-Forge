"""Text-only editorial checks. No renderer, network, or scene imports."""
import json
import textwrap
from pathlib import Path


def locked(plan):
    return {
        "script": plan["script"],
        "format": plan.get("format"),
        "fps": plan["fps"],
        "frames": plan["frames"],
        "story": [plan["hook"][key] for key in ("question", "resolution")],
        "dialogue": [[c["id"], c.get("speaker"), c["text"], c["start"], c["stop"]]
                     for c in plan["cues"]],
        "beats": plan.get("beats", []),
    }


def review(path, plan, *, freeze=False):
    """An adjacent snapshot survives edits to both cue text and the plan's script."""
    baseline = Path(path).with_suffix(".approved.json")
    if freeze:
        if baseline.exists():
            raise ValueError(f"Approval already exists: {baseline}. Preserve it and version a new plan.")
        with baseline.open("x", encoding="utf8") as out:
            json.dump(plan, out, ensure_ascii=False, indent=2)
        return [f"Saved approved plan in {baseline.name}"]
    if not baseline.exists():
        if plan.get("require_approval"):
            raise ValueError(f"Missing approved plan: {baseline.name}")
        return []
    old = json.loads(baseline.read_text(encoding="utf8"))
    before, after = locked(old), locked(plan)
    changed = [key for key in before if before[key] != after[key]]
    if changed:
        raise ValueError("Approved plan changed: " + ", ".join(changed) +
                         ". Restore the approved material or request a revised brief.")
    prior = {s["id"]: s for s in old["shots"]}
    current = {s["id"]: s for s in plan["shots"]}
    touched = [sid for sid in current if current[sid] != prior.get(sid)]
    removed = sorted(prior.keys() - current.keys())
    notes = []
    if touched or removed:
        notes.append(f"Review cuts {touched}, removed {removed}. Check adjoining continuity.")
    if [c.get("captions") for c in old["cues"]] != [c.get("captions") for c in plan["cues"]]:
        notes.append("Subtitle timings or breaks changed. Update subtitles separately.")
    if not touched and not removed:
        notes.append("No shot plan changes. Check scene code separately before reusing footage.")
    return notes


def direction(plan):
    """Use the actual evidence windows, including silent reactions."""
    fps = plan["fps"]
    notes = []
    windows = {}
    for shot in plan["shots"]:
        for item in shot["evidence"]:
            windows.setdefault(item["event"], []).append((item["start"], item["stop"], shot["id"]))
    for beat in plan.get("beats", []):
        keys = [beat[k] for k in ("cause", "action", "reaction")]
        if len(set(keys)) != 3 or any(k not in windows for k in keys):
            raise ValueError(f"{beat['id']}: map three distinct visible events to cause, action, reaction")
        spans = [min(windows[k]) for k in keys]
        if not spans[0][0] < spans[1][0] < spans[2][0]:
            raise ValueError(f"{beat['id']}: check cause, action, reaction order in {[s[2] for s in spans]}")
        for key, (a, b, sid), minimum in zip(keys, spans, (.35, .5, .6)):
            if b-a < minimum*fps:
                notes.append(f"{sid} {a/fps:.2f}s: {key} visible for {(b-a)/fps:.2f}s. "
                             "Check readability before moving the camera.")
    if plan.get("format") != "longform":
        return notes
    for c in plan["cues"]:
        if len(c["text"].split()) >= 4 and len(c["text"].split())*fps > 3.3*(c["stop"]-c["start"]):
            notes.append(f"{c['id']}: fast speech. Verify against the voice track before changing timing.")
    return notes


def timestamp(frame, fps):
    seconds, ms = divmod(round(frame*1000/fps), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def subtitles(plan):
    """Use measured phrase timings only. Never infer word times from character counts."""
    fps = plan["fps"]
    blocks, notes = [], []
    for cue in plan["cues"]:
        key = cue["id"]
        parts = cue.get("captions", [cue])
        clean = lambda text: " ".join(text.split())
        if not parts or clean(" ".join(p["text"] for p in parts)) != clean(cue["text"]):
            raise ValueError(f"{key}: caption text differs from dialogue")
        previous = cue["start"]
        for part in parts:
            a, b = part["start"], part["stop"]
            text = clean(part["text"])
            if not text or type(a) is not int or type(b) is not int or not previous <= a < b <= cue["stop"]:
                raise ValueError(f"{key}: empty or overlapping caption, or timing outside dialogue")
            previous = b
            lines = textwrap.wrap(text, 42, break_long_words=False, break_on_hyphens=False)
            if len(lines) > 2 or any(len(line) > 42 for line in lines):
                raise ValueError(f"{key}: split at a recorded phrase boundary, maximum two lines of 42")
            duration = (b-a)/fps
            if duration < .8 or duration > 7 or len(text)/duration > 19:
                notes.append(f"{key} {a/fps:.2f}s: review caption duration and reading speed")
            if len(lines) == 2:
                words = text.split()
                pairs = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
                lines = min((pair for pair in pairs if max(map(len, pair)) <= 42),
                            key=lambda pair: abs(len(pair[0])-len(pair[1])) -
                            12*pair[0].endswith((",", ".", "?", "!")))
            blocks.append(f"{len(blocks)+1}\n{timestamp(a,fps)} --> {timestamp(b,fps)}\n" + "\n".join(lines))
    return "\n\n".join(blocks) + "\n", notes
