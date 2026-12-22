"""Optional checks for story mechanics, including supernatural exceptions."""

def check_rules(plan):
    """Check trigger, visible effect and consequence against mapped event times."""
    if not plan.get("rules"):
        return
    times = {}
    for shot in plan["shots"]:
        for item in shot["evidence"]:
            key = item["event"]
            times[key] = min(item["start"], times.get(key, item["start"]))
    for rule in plan["rules"]:
        if rule.get("kind") not in ("physical", "mythical", "absurd"):
            raise ValueError("unknown story rule kind")
        for field in ("principle", "limit"):
            if not str(rule.get(field) or "").strip():
                raise ValueError("missing story rule " + field)
        ids = [rule.get(k) for k in ("trigger", "effect", "consequence")]
        if len(set(ids)) != 3 or any(e not in times for e in ids):
            raise ValueError("map three distinct events to the story rule")
        if not times[ids[0]] <= times[ids[1]] <= times[ids[2]]:
            raise ValueError("story rule events out of order in the edit")
