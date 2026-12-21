# Real-world reference and cinematic direction

Keep the voxel character language. Model each other object according to its actual form, material, scale and function. A balloon has a curved envelope and flexible string; a watch has metal, glass, crown and hands; a truck has a cab, steering, wheels and suspension. Use hard-edged geometry where construction requires it. Preserve existing character identity between films when requested.

## Before directing a new story

Research unfamiliar objects, environments, physical actions and shot types using reliable reference material. A good reference is one that answers a concrete production question. Use real photographs, dimensions, operating diagrams or demonstration footage; consult authoritative references for physics. Record source links, the measured or observed fact, and what it changes in your scene. Keep reference imagery private and create original geometry. Do not treat other creators' footage as reusable assets.

Use one world scale per location. Measure the complete character from shoe sole to hair, not the Look.height multiplier. Record heights and footprints of doorways, tables, vehicles, floor slabs, stairs, trees and props to the same scale. Compare the wide view to photographs taken at human height. A close-up must use the same geometry and proportions.

Useful references for recurring problems:
- [US Access Board guide to protruding objects](https://www.access-board.gov/ada/guides/chapter-3-protruding-objects/) describes an 80-inch (2.032 m) circulation clearance. For an ordinary outdoor balcony in a fictional street we choose a more spacious initial target (2.45 m underside above sidewalk, at least 0.25 m over the tallest character). This is an artistic baseline, never a universal building code. Research the chosen building type and actual location. Model slab thickness, beams, supports, anchorage, railing, floor-to-floor spacing and parked vehicle clearance before planning the collapse.
- [OpenStax projectile motion](https://openstax.org/books/college-physics/pages/3-4-projectile-motion) explains separating vertical gravitational acceleration and horizontal velocity. Use realistic duration and contact for drops. Show structural support failing before a heavy component rotates or falls; show the weight transfer and contact. Use actual object-space damage. Glass needs thin coherent fractures and shards, metal needs distinct impact response.
- [Smithsonian buoyancy](https://howthingsfly.si.edu/gravity-air/buoyancy) and [NASA balloon aerodynamics](https://assets.science.nasa.gov/content/dam/science/cds/eclips/assets/documents/educator-guide-real-world-balloon-aerodynamics-challenge-1-and-2.pdf) explain lift and air movement. A helium balloon ascends only if its displaced-air weight exceeds total weight; wind carries it horizontally, string tension constrains it, drag reduces acceleration. Air-filled balloons behave differently. Keep a grasp linked to the moving string end until release.

### One compact production record

For each unique set, prop or action, record the reference once. Reuse it across takes. Store this in the private project.

| Record | What to capture |
|---|---|
| Reference | Link, factual observation, applied dimension or motion |
| Set | Metric scale, actors' overall height, street and building measurements |
| Beat | Spoken line, start/end, visible cause, action, reaction |
| Camera | Subject, framing, eyeline, motivator, intended next cut |
| Check | Measured markers, risk frames, correction and result |
| Continuity | Cast/wardrobe, prop transform, damage, clock, light, weather |

Film the action at readable speed. Establish spatial relationships before a close-up. Use an insert for a precise interaction (hand on watch, hinge, string), a wide shot to locate a hazard, a reaction to communicate emotion. Maintain eyelines and screen direction unless an establishing view motivates the change. Choose focus and depth of field to reveal the story. Give physical actions sufficient screen time. Review actual cause and effect, including normal-speed playback with and without narration. Lighting, reflections and weather must agree in adjacent shots.

## Machine checks

In the manifest, a shot can declare a physical contract. Example (world units are converted using the declared scale):
```json
{
  "meters_per_unit": 0.5,
  "checks": [
    {"name":"walkway", "kind":"overhead", "minimum":2.45, "margin":0.25},
    {"name":"foundation", "kind":"support"},
    {"name":"watch", "kind":"size", "lower_m":[0.035,0.035,0.006], "upper_m":[0.08,0.08,0.025]}
  ]
}
```
Put this object under the shot's "realism" key. These watch dimensions are illustrative for a pocket watch body; research the actual prop. Set markers in scene(t) from the same transforms used for actual geometry. For instance:

```python
from frameforge.physics.realism import bounds_y
# head_matrix, head_size, slab_matrix and slab_size are actual render inputs.
_, head_top = bounds_y(head_matrix, head_size)
underside, _ = bounds_y(slab_matrix, slab_size)
# Include hair, hat and the tallest bystander in the maximum clearance test.
s.physical = {
    "walkway": [sidewalk_top, underside, head_top],
    "foundation": [building_base_y, terrain_y],
    "watch": watch_world_dimensions,
}
```

For a marked object that deliberately falls, declare allow_inactive on its support check and return None only during that phase; add collision and landing checks. Do not waive a failed clearance by declaring it inactive during normal walking. Overhead rules assume the marker applies to the path actually under the slab. Use direction.clear for other forbidden intersections and direction.contacts for grasping. Use realism.fall for an ideal ballistic point until first impact; add rotation, collision response and bouncing separately when necessary. balloon_net_lift computes force before drag/string tension. These helpers are not a full physics simulator. Keep deliberate supernatural exceptions in the script and log.

Run:
```sh
python -m frameforge story.json --preflight
python -m frameforge story.json --preflight --only risky_shot --every-frame
python -m frameforge story.json --draft --review --output draft.mp4
python -m frameforge story.json --review --output film.mp4
```
Preflight samples scene geometry without drawing pixels; every-frame checks are available for risky actions. Declared physical checks are also called at each newly rendered source frame. Existing legacy shots do not automatically acquire markers. Each new story must author them from actual transforms. Checks cannot verify unmarked intersections, complex structural engineering, aesthetic quality or a reference's accuracy. Use the rendered review sheets and timed motion critique to catch these issues. Never claim a human approved a film without a human reviewer.
