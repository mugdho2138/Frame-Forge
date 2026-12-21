# Shot direction and review

A shot needs a clear cause, a physical action and enough time to read the result. Before animating, write down what changes, who notices, where the action is and how the viewer sees it. Give each shot a unique ID. Use the same ID across the entire continuous move.

## Plan the performance

1. Record the starting positions, supporting surfaces, prop owner, hand, gaze, light and traffic state. Carry those forward across the edit. When an actor enters a room, show the approach, door operation and crossing if the route matters.
2. Rehearse the prop with the actor. Define where the hinge is attached, how it opens and where the fingers follow it. Sweep the full motion. Test the head, sleeves, lid and other obstacles at intermediate times. Separate hand contact from forbidden intersections. Do not turn exposition into arbitrary lettering.
3. Show the cause before the consequence. A vehicle needs clearance, a driver, tire contact and room to turn or brake. A damaged object needs a visible impact or failure before fragments fall. Keep bystanders clear of the same hazard unless the story shows their exposure.
4. On a second attempt, start with the same world state. Identify the first decision that changes it. Keep the camera readable through that decision. Prefer a single short, identifiable backwards action to replaying a fast montage.

## Use the checks

Run this from the project root. Use one Direction object across the shot. Attach the checks to each stage **before** calling Renderer.frame. Presentation time always advances, even when the simulated clock goes backwards.

```python
from frameforge.cinema.direction import Beat, Direction, hinge, rewind
from frameforge.core.engine import Stage, Renderer, V, T
from math import pi

Beat("open", 0, .55, 1.9, 2.5).validate()
review = Direction()
renderer = Renderer(180, 320)
for frame in range(151):
    time = frame / 60
    u = min(1., max(0., (time-.55)/1.35))
    lid, grip = hinge(T(.76, .7, .3), (1-u*u*(3-2*u))*pi/2, .85)
    face = T(-.18, 1.55, 0)
    s = Stage()
    s.cam = (V(.24, 1.9, 5), V(.24, 1.13, .25), 52)
    s.box(face, (0,0,0), (1.22,1.22,1.22), "d09572")
    s.box(lid, (0,0,0), (.47,.85,.05), "8c5b43")
    s.direction, s.shot, s.presentation_time = review, "open", time
    s.rules = dict(
        clear=[("head and lid", (face,(1.22,)*3), (lid,(.47,.85,.05)))],
        subjects=[("handle", grip, .04)],
    )
    pixels = renderer.frame(s)
```

To test contact, add `contacts=[("grasp", fingertip, grip, .04)]` during the actual grasp. Use the animated fingertip position in world coordinates. To access animated head transforms set `s.heads=[]` before calling cast.person and choose a box matching each Look. Descriptive failures include the shot ID and timestamp.

For a locked camera, sample `rewind(time, 0, 3.25, 4, 1)` as the simulation clock. It ramps smoothly, holds each end and rejects excessive reverse speed. Default camera limits are 36 degrees of pan, 20 degrees of vertical lens change and 1.1 focus distances of travel per second. Tune them explicitly for the scene. The checker evaluates sampled oriented boxes and named points. It cannot detect unmarked geometry, occlusion, collisions between samples, or an unclear plot.

For repeated events, reuse one `Continuity()` and call `marks.match("curb", positions={"axle": axle_xyz}, states={"grip": hand, "signal": signal})` at the same story instant in each attempt. The first call stores a copy. Later calls reject missing markers, moved objects and unexplained state changes. Only include fields that should remain unchanged until the decision.

## Critique before release

- Watch the full movement at normal speed with sound muted. Have a separate reviewer describe what happened, which hand holds the prop, why the outcome changed and where attention went. A wrong answer means the staging needs another pass.
- Review again with narration. Mark the timestamp of any action that happens outside its line, any jump in location or gaze, and any speed change that hides a cause. Inspect problem areas frame by frame. Re-run the same checks after changes and review the encoded result.
- Keep a private review log with timestamp, observed issue, correction and retest. Distinguish automated tests, AI critique and actual human feedback. If no human watched, say so. Never post a private review copy without permission.

## Street assets

Use `s.fixed = streets.city()` and `streets.truck(s, T(x,0,z,0,yaw), distance, brake, steer)`. The bumper faces local +Z. Supply signed distance travelled, brake intensity from 0 to 1 and steering angle in radians. The caller controls the route, signal timing and lane clearance. The bundled signal heads are red. For wet road reflections set `s.ocean=True`, `s.plane=0.` and a nonzero haze density as in worlds.py.
