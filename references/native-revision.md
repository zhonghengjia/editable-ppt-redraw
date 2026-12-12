# Check and revise a native drawing

Use this route for a deliberate axis layout change or to recover named vector units from a trusted PPTX. Preserve the supplied file and unrelated edits. For images, first reconstruct the editable drawing with [source assembly](source-assembly.md). Use the requested layout and measured source relationships to prepare a small JSON plan. Never take a broken candidate as its own reference.

## Axis layout

Identify the actual line, markers and dependents in the selection pane or Office evidence. Choose one slide and unique top-level names. A horizontal axis takes direction `x`, a vertical axis takes `y`. Position is a fraction of the perpendicular slide dimension. Each `at` is a fraction of the full slide along the axis. Retain nonuniform spacing unless the user requests a change. The example keeps two stops, moves the axis to the middle and repositions the named dependents.

```json
{
  "slide": 1,
  "axes": [{
    "name": "Timeline", "direction": "x", "position": 0.5,
    "stations": [
      {"at": 0.2, "mark": "Stop A",
       "followers": [{"name": "Time A", "offset_pt": 20}, {"name": "Icon A", "offset_pt": -76}],
       "guides": [{"name": "Lead A", "from_pt": -54, "to_pt": -6}]},
      {"at": 0.7, "mark": "Stop B",
       "followers": [{"name": "Time B", "offset_pt": 20}]}
    ]
  }]
}
```

Followers are centered at the station and offset in points down or right from the axis. For a known text-box overhang, measure the usable space and glyphs first. An explicit `span_pt` on a text follower sets its width along x or height along y. Leave this absent to preserve its size. Inspect wrapping and clipping on the saved file. Include each intended object once. Place an icon group as one follower. Declare every free guide using increasing perpendicular offsets. Axis length stays fixed and stations must advance within that span. Use this route only for unrotated shapes, groups and unbound straight lines. For bound connectors keep the original [connection checks](quality-runner.md). A successful layout test cannot establish interactive attachment.

## Restore a reviewed drawing

For an accidental change to a pure vector drawing, choose a reviewed earlier version of the same slide with identical dimensions, names, IDs and hierarchy. Use this rule instead of an axis or add it for disjoint targets.

```json
{"slide": 1, "restore": {"sha256": "<reviewed PPTX SHA-256>", "names": ["Membrane"]}}
```

This restores the selected units' frame, shape geometry, fill, stroke and visibility, including native children. It leaves text, effects and unrelated objects alone. Select only units where those drawing properties should match the reference. Rebuild from source for changed membership, uncertain boundaries or missing parts. A reference establishes regression agreement only. Declared authoring groups and stack order are checked separately by the [quality runner](quality-runner.md#authored-scene-readback).

## Audit before writing

Use the existing PPTX-capable interpreter. For a restore rule add `--native-reference reviewed.pptx` to both audits and `--reference reviewed.pptx` to the revision. Include the resolved manifest in audits when available. A deliberate layout change may differ from the old authoring record. Retain it for comparison and assess the new intent independently.

```text
python scripts/run-quality-checks.py input.pptx --native-plan plan.json --json before.json
python scripts/reconstruction_pipeline.py revise-native input.pptx plan.json revised.pptx --input-sha256 <artifact_sha256 from before.json>
python scripts/run-quality-checks.py revised.pptx --native-plan plan.json --json after.json
```

Inspect the `native_plan` entries before applying. A clean plan needs no new file. Invalid references, duplicate names, unsupported targets, unsafe bounds, a changed input, a signed package or a pre-existing output stop the write. The writer reopens its result in memory and repeats the plan. Reopen in PowerPoint, export a fresh render and test the intended edits on a separate copy. Check all other findings and preserve unresolved issues in the handoff.
