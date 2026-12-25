"""The plan of the starter film. Writes plan.json. Change it here, or write plan.json by hand; the words are in stickman/cinema/DIRECTOR.md."""
import json
from pathlib import Path

F = "from"
plan = dict(
    title="The coin", aspect="9:16", language="en",
    question=dict(ask="What is under the cup?", asked=1.0, answered=6.0),
    secrets=[dict(what="there is a coin", words=["coin"], shown=6.2, thing="coin")],
    places=dict(room=dict(hour=10, solids=dict(wall=[-3.5, 3.5, 0, 2.9, -1.5, -1.40], table=[-.33, .73, 0, .74, -.60, -.04]))),
    people=dict(rafi=dict(place="room", at=[-1.55, 0, -.32], face=10, tall=1.75), omar=dict(place="room", at=[1.02, 0, -.40], face=150, tall=1.62, mood="content")),
    props=dict(cup=dict(place="room", at=[.05, .787, -.24], size=.10), coin=dict(place="room", at=[.05, .742, -.24], size=.05, moves=False)),
    beats=[
        {"id": "bet", F: 0, "to": 3.4, "place": "room", "on": ["rafi", "omar"], "for": "place", "see": "he comes in, Omar nods at a cup turned upside down", "feel": "curious"},
        {"id": "lift", F: 3.4, "to": 6.0, "because": "bet", "place": "room", "on": ["rafi", "cup"], "for": "act", "see": "his hand goes to the cup and lifts it", "feel": "tension", "cut": "on his hand that starts to move"},
        {"id": "coin", F: 6.0, "to": 7.9, "because": "lift", "place": "room", "on": ["coin"], "for": "thing", "see": "a gold coin where the cup stood", "feel": "surprise", "cut": "on what the cup uncovers"},
        {"id": "laugh", F: 7.9, "to": 11.5, "because": "coin", "place": "room", "on": ["rafi", "omar"], "for": "talk", "see": "he stares, Omar laughs", "feel": "delight", "cut": "back to the faces that react"}],
    events=[
        dict(t=.1, do="walk", who="rafi", to=[-.56, 0, -.32], dur=1.5, sound="steps"),
        dict(t=.9, do="say", who="omar", text="Lift it. If you dare.", dur=1.6),
        dict(t=1.7, do="look", who="rafi", at_what="cup"), dict(t=2.6, do="look", who="omar", at_what="cup"),
        dict(t=3.6, do="reach", who="rafi", what="cup", dur=.7), dict(t=4.3, do="grasp", who="rafi", what="cup"),
        dict(t=4.9, do="lift", who="rafi", what="cup", to="chest", sound="cup"), dict(t=5.2, do="look", who="omar", at_what="rafi"),
        dict(t=6.3, do="react", who="rafi", mood="surprise", at_what="coin"),
        dict(t=8.0, do="gasp", who="rafi", at_what="coin", sound="breath"), dict(t=8.5, do="laugh", who="omar", at_what="rafi"), dict(t=9.4, do="look", who="rafi", at_what="omar", mood="joy")],
    captions=[{F: .9, "to": 2.6, "text": "Lift it. If you dare."}, {F: 6.4, "to": 7.8, "text": "A gold coin!"}, {F: 9.0, "to": 11.2, "text": "It was his own."}],
    sounds=[dict(t=.1, what="steps"), dict(t=4.9, what="cup"), dict(t=8.0, what="breath")],
)

if __name__ == "__main__":
    import sys
    sys.path[:0] = [str(p) for p in Path(__file__).resolve().parents]
    from stickman.cinema import director
    plan, done, left = director.fix(director.draft(plan))          # chooses shots and cameras; then direct them yourself
    Path(__file__).with_name("plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(*(f"{q['shot']} {q['kind']} -> {q['did']}" for q in done), director.report(left), sep="\n")
