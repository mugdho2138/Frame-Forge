# Shorts direction and physical review

Start from [the timed story plan](STORY_DIRECTION.md). Frame the actual vertical camera before approving a shot. Show what the character notices, what they do about it and the result. Keep the subject and the point of contact readable with captions on. Use a wide shot when a viewer needs to understand distances or who is still in danger.

## Physical, mythical and absurd premises

Choose what the audience should learn from an action. Research the ordinary world first. For an impossible premise, specify the one change and what stays ordinary. Establish the rule visually, show a limit, and pay off that limit. A joke can break a rule if the surprise is staged clearly.

An optional top-level rules array links a mechanic to existing event IDs in the plan. For example, a mirror freezes a falling cup until its surface cracks.

```json
{"rules":[{"kind":"mythical","principle":"Touching the mirror stops time","limit":"The glass must remain intact","trigger":"touch","effect":"cup_stops","consequence":"cup_falls_after_crack"}]}
```

Supported kinds are physical, mythical and absurd. Use three distinct events with visible timings. The check uses each event's first appearance in the edit. For flash-forwards use separate event IDs for the preview and the later explanation. A causal chain with no mapped action or the wrong order fails preflight. The validator cannot understand the rendered images or prove that an explanation is plausible.

## Review before release

- Watch a silent preview. Can someone unfamiliar with the script tell what triggered the event and which character reacted?
- Check the first, contact and release frames. Inspect feet and shadows, hands, eyelines, scale, occlusion and the support under each moving object. Check motion at normal speed before rating it.
- Get separate reviews for staging and physical plausibility. Record concrete defects, score only what was viewed, revise affected shots and repeat. Identify AI and human feedback separately.
- Use the gravity-driven span helper only for a uniform beam rotating about a fixed end. Its damped fall and inelastic stop omit material failure, soil and water forces. Use a separate mechanism to specify when each support fails. For flood stories, see [USGS on scour](https://pubs.usgs.gov/of/1993/0480/report.pdf) and [FHWA on debris and bridge hydraulics](https://www.fhwa.dot.gov/engineering/hydraulics/pubs/hif24001.pdf). Keep erosion, debris contact, support movement and deck response visually distinct.

The [Disney layout workflow](https://www.disneyanimation.com/process/layout/) is a useful reference for reviewing staging and timing in rough 3D before committing to final animation.
