# Make original models for every report

Ask what the viewer should recognize with the sound off and all labels hidden. A chip fabrication story might open on a roofline with ventilation stacks, then cut to a package with rows of contact pins. A new label on a generic screen would miss both ideas.

Write the facts first. For each model, state which fact it explains. Show the product, the change or its direct effect. Avoid visual jokes and incidental nouns in examples. At the close, return to the subject or the key result. Add a second model only when it improves understanding. Build at least one original model for every story, including follow-ups. Never copy a model from a past edition or another story. Reuse the lighting, materials and primitives freely.

## Authoring

Put **models.json** beside episode.json. Each key is a new local prop ID. Each value has a story number from 1 through 6 and an array of parts. This fragment illustrates the grammar with a wind turbine. It is intentionally incomplete as an edition. Design your own objects.

```json
{
  "offshore_turbine": {
    "story": 1,
    "parts": [
      ["354766", 0,-2.35,0, 3.2,0.42,1.3],
      ["88AACC", 0,-0.88,0, 0.42,3.0,0.42],
      ["FFF6ED", 0,0.65,0.46, 0.33,4.0,0.22, {"angle":45,"turn":24}],
      ["FFF6ED", 0,0.65,0.46, 0.33,4.0,0.22, {"angle":135,"turn":24}],
      ["FF542A", 0,0.65,0.7, 0.76,0.76,0.6, {"oval":true}]
    ]
  }
}
```

- A part is `[hex, x, y, z, width, height, depth, options]`. Omit options if empty. Hex has six digits without a hash. Coordinates are centered, positive y points up, positive z points toward the camera. Keep the assembled object inside roughly ±3 units on each axis, including its motion. Check the edges during the camera swing.
- Use 3–150 parts. Default shapes are rounded boxes. Set `round` from above zero to 0.5 as a fraction of the shortest dimension, `oval` for ellipsoids, or `angle` for rotation in degrees in the picture plane. Text goes on flat front faces only. Keep `text` short and factual.
- The camera motion and lighting are automatic. Animate a moving part with `dx`, `dy`, `dz` for translation amplitudes and `turn` for rotational amplitude. A sinusoid drives each over the 60-frame loop. Set `phase` in degrees. Parts that travel together need matching offsets. Check for collisions and detached pieces.
- Use lowercase IDs starting with a letter, followed by letters, digits or underscores, up to 48 characters total. Set the take's `prop` to an ID from its story. Optional `props` swaps objects on individual captions. Every declared model must actually appear in the report. The opening headlines can preview the objects, and the cover features objects from three different stories. The final logo take needs a valid story-six ID.
- Write JSON directly or generate it with a local helper for repetitive geometry. The build reads data only. It never imports Python from an edition folder.

### Review every 3D arrow or pointer

Add `pointers.json` beside `models.json`. List **every** model ID. Use `[]` only after confirming the model has no arrows, cursors, pointing hands, or other directional pointers. If it has several, describe each separately, including what its tip should point to. Example:

```json
{"transfer": ["Left arrow: laptop to router", "Right arrow: router to phone"], "phone": []}
```

Open every `Pointer-*.jpg` from the preview and the corresponding storyboard shots. At each sampled rotation, look for a connected shaft and head, a readable tip pointing at the intended object, adequate contrast, and no collision, silhouette overlap or clipping. Check moving pointers across the full loop in the final video. Fix or replace any unclear pointer and regenerate the preview before signing off. Automated tests cannot tell whether an arrow reads well.

Record only the pointers actually inspected in a JSON object with the same model IDs and description lists, omitting models with no pointers. After the visual check, run this from the repo root:

```bash
python engine/pointers.py "$issue" output/run-XXXXXX /path/to/inspected.json
bash build.sh "$issue" render
```

The generated `pointer-review.json` is local. Rendering stops on a missing, incomplete, or stale review. Editing story takes, models, pointer declarations or renderer files requires a fresh preview and inspection. No separate sign-off is needed if every model is explicitly arrow-free.

## What the checks prove

Run `bash build.sh "$issue" check` before the preview. It catches missing geometry, cross-story references and duplicate layouts, even after reordering parts, moving or uniformly scaling the whole object, recoloring, changing text or changing animation. Inspect bulletin/props.jpg and SlopNews-Preview.jpg. Redesign anything visually interchangeable with a previous model. Humans and agents still need to judge meaning and visual similarity.

After a successful render a local SQLite file named .slopnews-geometry.sqlite remembers shape fingerprints. Keep the same checkout for future editions. An identical date, chapter position and headline count as a rebuild. A separate clone has no access to this history. A changed layout may still look like an earlier model. These checks cannot prove worldwide uniqueness.

Only the original example's exact episode.json can play its historical models. Earlier custom editions that used the fixed catalog must bring their own geometry before rendering again. The old labels dictionary has no effect on a new edition.
