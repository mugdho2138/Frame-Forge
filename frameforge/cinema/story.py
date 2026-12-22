"""Narrative preflight: validate a timed director's plan before expensive renders.

This checks the declared plan and edit, not whether pixels actually depict it.
Review the rough cut and the final movie separately.
"""
import argparse
import json
import re
from pathlib import Path


def validate(plan, manifest=None):
    """Return editorial warnings; raise ValueError for broken plan contracts."""
    errors, warnings = [], []
    def require(ok, message):
        if not ok:
            errors.append(message)

    fps, total = plan["fps"], plan["frames"]
    require(type(fps) is int and fps > 0, "positive integer fps required")
    require(type(total) is int and total > 0, "positive integer frame count required")
    if errors:
        raise ValueError("; ".join(errors))

    def span(row, label):
        a, b = row["start"], row["stop"]
        require(type(a) is int and type(b) is int and 0 <= a < b <= total,
                f"{label}: invalid half-open frame range")
        return a, b

    def words(s):
        return re.findall(r"\w+", s.casefold())

    cues, events = {}, {}
    previous = 0
    for cue in plan["cues"]:
        key = cue["id"]
        a, b = span(cue, key)
        require(key not in cues, f"duplicate cue {key}")
        require(a >= previous, f"{key}: narration out of order or overlapping")
        require(bool(cue["text"].strip()), f"{key}: missing narration")
        require(bool(cue["events"]), f"{key}: no visible evidence specified")
        previous = b
        cues[key] = cue
        for event in cue["events"]:
            eid = event["id"]
            require(eid not in events, f"duplicate evidence id {eid}")
            require(bool(event["visible"].strip()), f"{eid}: describe the visible event")
            events[eid] = key
    require(bool(cues), "no narration cues")
    require(words(plan["script"]) == words(" ".join(c["text"] for c in plan["cues"])),
            "cue text does not cover the complete locked script")

    references = {}
    for ref in plan["research"]:
        key = ref["id"]
        require(key not in references, f"duplicate reference {key}")
        require(ref["url"].startswith(("https://", "http://")) and
                bool(ref["observation"].strip()), f"{key}: source and observation required")
        references[key] = ref
    keys = set(plan["state_keys"])
    require(bool(keys), "declare tracked continuity state keys")
    seen, covered, cursor, prior, edit = {}, set(), 0, None, []
    for shot in plan["shots"]:
        sid = shot["id"]
        a, b = span(shot, sid)
        require(sid not in seen, f"duplicate cut id {sid}")
        seen[sid] = shot
        require(a == cursor, f"{sid}: edit gap or overlap at frame {cursor}")
        cursor = b
        for field in ("take", "scene", "location", "camera", "visual", "purpose", "role"):
            require(bool(shot[field].strip()), f"{sid}: missing {field}")
        require(set(shot["enter"]) == keys and set(shot["exit"]) == keys,
                f"{sid}: incomplete continuity state")
        if prior:
            changed = {k for k in keys if prior["exit"].get(k) != shot["enter"].get(k)}
            transition = shot.get("transition", {})
            reset = set(transition.get("resets", []))
            require(changed == reset, f"{sid}: unexplained continuity change {sorted(changed ^ reset)}")
            if reset or transition:
                require(bool(transition.get("reason", "").strip()) and
                        bool(transition.get("kind", "").strip()),
                        f"{sid}: explain transition and its on-screen cue")
            if prior["location"] != shot["location"]:
                require(bool(transition.get("reason", "").strip()),
                        f"{sid}: explain location change")
            if prior["purpose"] == shot["purpose"]:
                warnings.append(f"{sid}: same dramatic purpose as previous cut")
        if b-a > 5*fps and not shot.get("hold_reason"):
            warnings.append(f"{sid}: long shot; confirm evolving action or intentional hold")
        if not shot["evidence"] and not shot.get("hold_reason"):
            warnings.append(f"{sid}: no mapped narration event; justify visual-only beat")
        for item in shot["evidence"]:
            eid = item["event"]
            x, y = span(item, f"{sid}/{eid}")
            require(a <= x < y <= b, f"{sid}/{eid}: evidence outside cut")
            if eid not in events:
                errors.append(f"{sid}: unknown event {eid}")
                continue
            cue = cues[events[eid]]
            require(x < cue["stop"] and y > cue["start"] or bool(item.get("timing_reason", "").strip()),
                    f"{sid}/{eid}: evidence misses narration; explain deliberate lead/lag")
            covered.add(eid)
        for item in shot["research"]:
            require(item["ref"] in references and bool(item["application"].strip()),
                    f"{sid}: missing research reference or application")
        require(bool(shot["research"]) or bool(shot.get("reality_note", "").strip()),
                f"{sid}: document realism or established fictional rule")
        edit.append((shot["take"], b-a, shot.get("source_start", 0),
                     shot.get("source_stop"), shot.get("reverse", False)))
        prior = shot
    require(cursor == total, "shots do not cover complete timeline")
    require(covered == set(events), f"missing visual evidence: {sorted(set(events)-covered)}")
    hook = plan["hook"]
    h, setup, payoff = (seen.get(hook[k]) for k in ("shot", "setup", "payoff"))
    require(all((h, setup, payoff)), "hook, setup and payoff must reference real cuts")
    require(bool(hook["question"].strip()) and bool(hook["resolution"].strip()),
            "hook needs a question and its payoff")
    if h and setup and payoff:
        require(h["start"] == 0 and h["role"] == "hook", "first cut must establish hook")
        require(h["start"] < setup["start"] <= payoff["start"], "hook/setup/payoff order")
        require(payoff["role"] == "payoff", "identify a payoff cut")
        require(h["scene"] != setup["scene"] or bool(hook.get("continuous_reason", "").strip()),
                "hook must have distinct staging, or justify a continuous opening")
        if h["stop"] > 3*fps:
            warnings.append("Hook lasts over three seconds; verify first image communicates stakes")
    if manifest is not None:
        require(manifest.get("fps", 60) == fps, "plan fps differs from render manifest")
        lengths = {s["id"]: s["frames"] for s in manifest["shots"]}
        require(len(lengths) == len(manifest["shots"]), "duplicate manifest shot id")
        actual = []
        for row in manifest["edit"]:
            take = row["id"]
            if take not in lengths:
                errors.append(f"unknown manifest take {take}")
                continue
            start, stop = row.get("start", 0), row.get("stop", lengths[take])
            n = row.get("frames", stop-start)
            require(all(type(v) is int for v in (start, stop, n)) and
                    0 <= start < stop <= lengths[take] and n > 0,
                    f"{take}: invalid manifest edit range")
            actual.append((take, n, start, stop, row.get("reverse", False)))
        expected = [(take, n, start, lengths.get(take) if stop is None else stop, rev)
                    for take, n, start, stop, rev in edit]
        require(expected == actual, "planned cuts differ from manifest IDs, length, source trim or reverse")
    if errors:
        raise ValueError("Story preflight failed:\n- " + "\n- ".join(errors))
    from frameforge.cinema.causality import check_rules
    check_rules(plan)
    from frameforge.cinema.editorial import direction
    warnings.extend(direction(plan))
    return warnings


def report(plan):
    """Compact timed board for assistant and human review."""
    fps = plan["fps"]
    return "\n".join(f'{s["start"]/fps:05.2f}–{s["stop"]/fps:05.2f}s | {s["id"]} | '
                     f'{s["role"]} | {s["location"]} | {s["camera"]} | {s["visual"]}'
                     for s in plan["shots"])


def check_file(path, manifest=None, *, verbose=False, freeze=False, srt=None):
    plan = json.loads(Path(path).read_text(encoding="utf8"))
    warnings = validate(plan, manifest)
    from frameforge.cinema.editorial import review, subtitles
    if srt or plan.get("format") == "longform":
        captions, notes = subtitles(plan)
        warnings.extend(notes)
    if srt and (Path(srt).suffix.lower() != ".srt" or Path(srt).exists()):
        raise ValueError("Use a new .srt filename")
    warnings.extend(review(path, plan, freeze=freeze))
    if srt:
        with Path(srt).open("x", encoding="utf8") as out:
            out.write(captions)
    print(f'Story plan: {len(plan["shots"])} cuts, {len(plan["cues"])} cues, '
          f'{plan["frames"]/plan["fps"]:.2f}s. Structural checks passed.')
    for warning in warnings:
        print("REVIEW:", warning)
    if verbose:
        print(report(plan))
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("--manifest")
    parser.add_argument("--freeze", action="store_true", help="snapshot a user-approved plan once")
    parser.add_argument("--srt", help="write a new phrase subtitle file without rendering")
    args = parser.parse_args()
    try:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf8")) if args.manifest else None
        check_file(args.plan, manifest, verbose=True, freeze=args.freeze, srt=args.srt)
    except (ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"{exc}\n")
