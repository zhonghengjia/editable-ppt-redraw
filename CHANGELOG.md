# Changes

## 3.30.0 — 2026-12-12 — inspect and revise native drawings

- Check axis stations, dependents, text spans and free guides from the same plan used to revise a new PPTX. Restore named native vectors from a digest-bound reviewed version and recheck the serialized result.
- Capture component members, transforms, paint, geometry and visibility at build time. Compare editing groups and the order of overlapping objects on readback.
- Detect connected losses and additions between color probes. Keep visible support separate from independently evidenced backing layers beneath opaque foreground objects.
- [Instructions](references/native-revision.md) · [Implementation study](research/2026-12-12-editable-repair.md)

## 3.29.0 — 2026-12-03 — isolated edit surfaces

- Trace a signed owner mask once and apply source-observed native paint. Keep textured owners on their existing route.
- Verify declared single-fill surfaces on readback. Export requested PowerPoint units independently and check source-marked transparency, paint coverage, hue and tonal variation; use the existing Pixelmatch engine for registered fine-detail comparisons.

## 3.28.0 — 2026-12-03 — reopen authored objects and localize changes

- Verify authored labels, rectangle appearance, visible state, explicit stacking and supported full-label occlusion by reading the saved PPTX against the resolved source inventory.
- Reuse the manifest's straight-connector specification during both build and later inspection. Validate source and target ports, arrowheads and visible stroke.
- Add a reproducible mutation campaign and normal controls. In 50 synthetic layouts, version 3.27 allowed 1,000 of 1,300 injected faults through. Version 3.28 identified the intended object and property in all 1,300 and accepted all 300 controls. Ten layouts were withheld during development. A separate 12-case check included hybrid picture edits, foreground covers and connector strokes.

## 3.27.0 — 2026-12-02 — source-bound native tables

- Build a named PowerPoint table from an observed rectangular grid through the existing prepare/build route. Preserve measured tracks, explicit blanks, merged headers, cell text, fills and border styles.
- Audit the saved grid against the bound source inventory by table ID, row and column. Report moved values, changed fills, unexpected merges or track changes. See the [20-skill comparison](research/2026-12-02-slide-skills.md).
- Compare actual row heights and column widths from a fresh Microsoft PowerPoint render. Report native table reflow separately from file structure.

## 3.26.0 — 2026-11-18 — diagnose and correct native text layout

- Collect rendered line counts with existing PowerPoint evidence. Report named
  native text objects with unexpected line counts or text bounds outside the frame.
- Add `revise-text` for reviewed frame or uniform size changes in a new canonical
  manifest. Preserve the original observations and rebuild with the existing
  pipeline and fresh Office verification.
- Record the comparison of 22 GitHub projects and rank stars and uploaded release
  asset downloads separately.

## 3.25.0 — 2026-11-15 — source-text measurement before reconstruction

- Add optional `measure-text` to the existing reconstruction pipeline. Read source
  text inventory once; emit hash-bound crop/mask/overview advice without changing
  canonical geometry or making cloud OCR calls. Explicit context padding separates
  a measurement neighborhood from a text placement box.
- Adapt MIT Otsu measurement from ningzimu/image-to-editable-ppt-skill with retained
  license. Preserve border-connected and tiny ink instead of automatic cleanup;
  report low contrast, rules, edge contact and inconsistent bands.
- Optional local TTF/OTF face and glyph-coverage checks support measured string
  width/height size suggestions; no Latin/CJK em constants, automatic role clusters,
  mandatory runtime or new prepare/build state. Mixed-size runs may still yield
  aggregate advice and require source inspection.
- Record targeted upstream architecture/code comparisons and actual counterexamples.
  Preserve existing target renderer, asset binding and source-first reconstruction.

## 3.24.0 — 2026-11-07 — joint colors and reusable source/editor evidence

- Add explicit fixed-alpha multilevel foreground/background colors using a
  NumPy adaptation of PyMatting, with MIT attribution. Preserve existing
  constant/affine recipes; versioned nine-PNG candidates retain inferred identity,
  hard color anchors, numerical diagnostics and the existing common reader.
- Share Office evidence validation across clearance and reopened-layout use.
  Add actual-text-overflow candidates without duplicating existing findings;
  scope geometry qualification to contract-selected objects while retaining
  unrelated limitations. Do not infer routed segments from extents.
- Extend the existing PDF source extractor with opt-in text/character/font and
  image-instance transform evidence. Preserve unresolved paint operations,
  hidden/repeated cases and NOT_PERFORMED conversion status.
- Move soft-layer details into a conditional operation reference, keeping the
  common assembly entrypoint and existing anchors. No new model, cloud service,
  alternate builder or mandatory OCR dependency.
- Base decisions on 24 pinned upstream source reviews; retain baseline/failed
  real-image evidence. The update guide separates 508-test technical coverage,
  actual Office/independent use checks and still-unapproved C3 component fidelity.

## 3.23.0 — 2026-10-23 — unified hybrid assembly and actionable editor evidence

- Extend the existing prepare/build scene to approved independent picture units,
  flat semantic editing groups and qualified rectangular native bindings. Preserve
  paint order, native-required roles, original-source provenance and portable inputs.
- Add explicit observed affine-background fitting to the same alpha/foreground
  extractor; constant recipes remain compatible. No automatic sampling, model
  switching, source-specific code, new dependency or hidden anatomy recovery.
- Let hybrid preparation consume that exact seven-file estimated source-layer
  receipt instead of mislabeling inferred alpha or recropping original RGB.
- Record native composite group coverage without changing leaf-level picture
  replacement checks or permitting raster descendants in native-required units.
- Add reusable read-only PowerPoint rendering/bounds evidence and isolated
  edit/save/reopen probes. Text-only slides now enter clearance checks; localized
  previews distinguish text-frame padding from measured-text-bound intersections
  without waiving findings. Stale layouts no longer reach downstream checks.
- Update existing operation authorities in place; entrypoint remains feature-routed.
  Clarify inventory roles separately from asset/module classes. Plain native
  rectangles and bound links block undeclared theme shadows at creation; explicit
  native Paint effects and existing deck objects are not globally normalized.
  Synthetic, real-source and application results/limitations are separated in the
  [update guide](UPDATE_GUIDE.md). The prior C3 complex-component matting is not
  certified by the new affine fixture; no Git publication is implied.

## 3.22.0 — 2026-10-22 — shared surface compilation and bounded stop selection

- Solve only observable profile columns on existing source support; disclose
  unobserved coefficient extension instead of rejecting circular/holed domains.
- Compile independent color/coverage coordinates through the existing fill and
  alpha-mask emitter. Coverage-weighted direction is invariant to invisible RGB;
  prevent group masks from changing independently painted descendants.
- Accept an explicit estimated-layer receipt in field fitting; freeze and recheck
  all seven layer outputs, retaining estimated provenance and original source.
- Compile bulk native components from one private preflighted manifest snapshot,
  retaining per-component source/paint/name checks and the standalone API.
  Twenty-component tree parsing drops from 420 to 40 measured invocations.
- Replace manual stop-count guessing with optional bounded `auto` (4..16), after
  an independent use test exposed non-nested uniform-grid failures. Search minimum
  total stops with cached per-profile candidates; no error-limit or model changes.
- Remove the unused joint-profile optimization and keep shared input validation.
  Update existing operation authorities in place; no image-specific rule, new
  model, dependency, serializer or permission to publish.
- Actual PowerPoint 16.0 multi-background renders and native edit/save/reopen
  were verified; 421 tests passed without failures or skips. Circle antialiasing differences and the initial forward-test
  failure remain disclosed. The corrected forward-use continuation generated
  a native candidate with no pictures. Complex prior biological images are not
  certified by these controlled tests. See the [update guide](UPDATE_GUIDE.md)
  and [20-project source review](research/2026-10-22-source-fields-and-assembly.md).

## 3.21.0 — 2026-10-03 — source fields to continuous native Paint

- Fit observed smooth colors on fixed, source-grounded geometry as solid,
  physical-coordinate linear or centered circular Paint. Fit real RGB/alpha
  independently; evaluate quantized native stops on every owned source pixel.
  No palette bands, new model, runtime installation or alternate serializer.
- Add optional construction-v3 `field_fit` to the existing native-component
  prepare/review/build route. Freeze original support, source and recipe; recompute
  compiled Paint before export. Existing binary, soft-layer and explicit Paint
  routes retain their behavior. Geometry is never inferred by the color fitter.
- Reuse qualified image reading and prevent repeated alpha on owners/ancestors/
  inheriting leaves. Reject missing or rebound source evidence before output.
- Replace operation guidance in place, with one conditional field-fit reference;
  keep the 20-project source review out of routine redraw context.
- 404 tests pass without skips. Fifteen controlled source-to-PPTX cases were
  rendered by PowerPoint 16.0; maximum RGB error was 3/255. Application-native
  move/color-edit/save/reopen passed. An independent skill-use test built an
  eight-stop component without inspecting the implementation or test answers.
- This does **not** solve arbitrary mixed biological shading: the previous
  estimated ROS layer failed the fixed centered-radial diagnostic. See the
  [source review, decisions and qualification boundaries](research/2026-10-03-continuous-fields.md).

## 3.20.0 — 2026-09-12 — explicit source layers and bounded smooth-field reconstruction

- Separate binary ownership, estimated continuous alpha and straight foreground
  RGB in one explicit construction-v2 route. Reuse a shared known-background
  inverse instead of attaching inferred alpha to already mixed source RGB.
- Use bounded SciPy closed-form matting with explicit solver choice. Preserve
  source observations, alpha feasibility adjustments and nonconvergence evidence.
- Treat authorized smooth-field occlusions as unknown color, not transparent
  holes. A joint biharmonic solve replaces the rejected experimental NS method;
  there is no second fallback, per-image exception or anatomy completion.
- Bind all layer outputs and their recipe to the original source before passing
  RGBA into the existing native path emitter. Binary/native-v1 inputs retain their
  route. Operation documents are updated in place; no model or backend is added.
- 386 tests pass without skips in the configured two-runtime environment. Actual
  three-background PPTX renders retain native alpha but expose palette banding.
  Real ROS appearance and the cell cross-fade are NOT accepted; software tests do
  not certify whole-figure fidelity. See the [research and test decision](research/2026-09-12-soft-layers.md).

## 3.19.0 — 2026-09-12 — source annotations and connected native Paint

- Extend the existing GrabCut initialization with source-coordinate strokes and
  polygons, explicit hard/probable classes and order-independent conflict checks.
  Select every hard-foreground-touched support region; retain faint disconnected
  marks without source RGB edits, output-mask erasure or a second segmenter.
- Preserve initialization and mark previews in the existing preparation evidence.
  Existing point/selector inputs retain their behavior; matting and hidden-color
  recovery are not inferred from binary support.
- Connect canonical `native_components` to prepare/build through the existing
  source-sampled Paint emitter and shared scene, using frozen source bytes.
  No alternate gradient serializer, model dependency or raster fallback is added.
- Distinguish rejected component reviews from stale bindings. Replace operation
  guidance in place; keep current schemas in their original authorities.
- Decisions and 21 implementation comparisons:
  [source ownership and Paint](research/2026-09-12-source-ownership-and-paint.md).

## 3.18.0 — 2026-09-11 — executable source-first production route

- Connect the existing manifest inventory, foreground extraction, source-color
  tracing, shared scene, grouped native PPTX export and quality runner through one
  prepare/build entrypoint. There is no second segmenter, path parser or renderer.
- Freeze source observations before construction. Use measured extracted bounds
  for placement; resolve output names/IDs after reopening without deriving the
  required inventory from generated objects. Supply paired source/candidate views.
- Correct recipes and regenerate into a new directory instead of opening an old
  deck and appending detail. Detect missing recipes, stale reviews, changed support
  bytes and budget failures without producing a partial-deck success.
- Check installed runtime imports and allow an explicitly selected extraction
  interpreter, without automatic installation, cross-environment import splicing,
  model downloads or raster fallback. Record actual runtime versions.
- Replace operation guidance at its authority. This first executable adapter
  covers faithful raster-canvas native text, rectangles, solid SVG and source
  color paths; advanced Paint, other targets and semantic recognition retain
  their existing boundaries. Actual render/editor review is never inferred.

## 3.17.0 — 2026-09-11 — source-bound acquisition and common assembly

- Add context/seed-driven foreground candidates using the existing color-support
  engine or an explicitly selected installed OpenCV GrabCut adapter. Derive crop
  bounds from support; preserve source RGB and real holes; report native-content
  intersection and edge contact without inpainting or automatic mask approval.
- Add one source-frame scene for stable containment/occlusion ordering and text
  scaling. Its PPTX adapter reuses existing SVG/native-component emitters and
  returns actual output IDs and source/target relations, not a second serializer.
- Replace affected construction guidance with an operation-scoped interface.
  Compare 21 code-bearing projects in the research decision, outside routine
  instruction loading. Preserve existing schemas, backends, thresholds and models.
- Regression scope: generic crop/order/curve/scale failures plus real-source
  module diagnostics. This is not whole-image semantic recognition or universal
  visual certification; inferred masks and final renders remain separately reviewed.

## 3.16.1 — 2026-09-11 — complete PDF dependency declaration

- Declare PyMuPDF in the shared requirements used by installation and CI. Existing
  PDF helpers and tests import `pymupdf`; the clean CI environment previously lacked it.
- Use the upstream module-name compatibility floor 1.24.3; no renderer, test,
  acceptance threshold or workflow bypass is changed.
- Update installation wording and the update manual. Preserve the existing v3.16.0
  tag rather than moving it to a different commit.

## 3.16.0 — 2026-09-11 — operation-scoped instructions

- Split tracing, regional/surface evidence, native Paint and native/hybrid component
  schemas into conditional authorities; retain their fields and numerical limits.
- Shorten the entrypoint, README and shared execution/review guidance. Remove
  duplicate standalone-audit sequencing and update callers to the existing runner.
- Move independent-test source isolation to the shared execution profile, rather
  than defining a whole-workflow rule inside a surface-detail schema.
- Add documentation path/anchor and reachability regressions plus UPDATE_GUIDE.md
  with changed locations, installation/update steps and instruction-size measures.
- Existing v3.15 drawing code, tests, assets, dependencies and quality thresholds
  are unchanged. Fixed reading sets measure character reductions, not end-to-end
  model-token savings or universal redraw-quality equivalence.
- Keep user visual acceptance distinct from previously incomplete machine evidence.
  Public publication also includes the preserved local v3.12–v3.15 changes below.

## 3.15.0 — 2026-09-11 — source-paint ownership

- Separate observed ownership from paint in the existing tracing entrypoint.
  Source-color selection and hash-bound supplied masks retain internal RGB/alpha;
  uniform silhouette behavior remains explicit and backward compatible.
- Reuse existing color partitions, budgets, trace evidence and native emitter.
  Document original-rendered object paint for unsupported PDF blending, including
  baked-backdrop and non-semantic color-layer editing limitations.
- No renderer/model installation, new vector engine or whole-image fallback.
- Separate native PDF lettering in an in-memory artwork render, preserving
  existing vector/image paint without cover rectangles or source-file writes.
  Original source remains final-review truth; outlined/raster text is unsupported.

## 3.14.0 — 2026-09-11 — scoped native alpha composition

- Extend the existing component serializer with whole-part/group alpha effects,
  retaining nested boundaries and overlapping child colors rather than distributing
  group opacity to leaves. Keep legacy no-effect output and strict source semantics.
- Add explicit alpha/DeviceGray/DeviceRGB luminosity sample decoding and bounded
  source-coordinate axis-gradient fitting with quantized stop residuals. Neither
  helper claims PDF mask extraction, arbitrary spatial conversion or final fidelity.
- Replace affected schema and appearance-routing statements in place. Raw PDF
  Multiply/Screen backdrop groups, clipping and arbitrary 2D masks remain unresolved.
- Verify the canonical API against actual Office 16 alpha-effect probes and
  saved/reopened rendering. No raster substitution, new dependency or publishing.

## 3.13.1 — 2026-09-10 — shared paint domains and source stroke coverage

- Extend the existing part-tree serializer with explicit group-owned fills and
  inherited child paint. Reject orphan ownership and unsupported stroke inheritance.
- Expose that one serializer to target-owning XML adapters, preserving the existing
  python-pptx entrypoint rather than introducing a second path exporter.
- Add explicit centered source-radius to Office circumscribed-radius conversion;
  retain existing Office path-stop semantics.
- Add optional installed-WPF fill/stroke union with source-unit tolerance for
  identical paint under a shared mask. No raster fallback, dependency install,
  arbitrary clipping, hidden geometry or general soft-mask claim.
- Replace the relevant paint/domain instructions in place and test ownership,
  nested transforms, radial conversion, coverage and actual Office behavior.

## 3.13.0 — 2026-09-10 — source paint and executable components

- Add local PDF extended-scope/display-list inspection; retain unresolved shading,
  clips and group state without pretending extraction is native conversion.
- Compile bounded same-domain Normal/Multiply/Screen solid-over-opaque-paint
  expressions through the existing native Paint emitter; recursively revalidate
  sampled input colors and preserve continuous gradient stops.
- Replace control-hull path extents with analytic cubic bounds and a one-EMU
  degenerate extent floor. Preserve cubic controls and the existing parser.
- Add manifest-bound local crop/alpha preparation, known-matte unmixing and
  premultiplied-alpha diagnostic layer rendering using existing Pillow/NumPy.
  Re-execute declared preparation during the existing package audit; hashes alone
  cannot pass a changed component against its source recipe.
- Add immutable instance-to-asset replacement with shared-asset isolation and a
  prepare/preview/replace CLI. Preserve the existing actual-PPTX readback checker;
  replacement bindings do not directly mutate decks or certify semantics.
- Rework the appearance construction instructions in place. No new runtime,
  automatic raster fallback, changed QA threshold or arbitrary soft-mask support.

## 3.12.0 — 2026-09-10 — instruction routing and deduplication

- Replaced the long entrypoint with scope defaults, profile-first planning and a
  feature-to-contract router. Keep faithful/native/PPTX defaults, supported targets,
  privacy, source preservation and user-authorized hybrid boundaries.
- Centralized attempt/correction budgets in execution profiles, machine dispatch
  and evidence status in the runner guide, and rendered acceptance/delivery in the
  rubric. Individual auditor examples are diagnostic alternatives when already
  covered, not an extra mandatory run on unchanged inputs.
- Replaced duplicated manifest grammar/typography/curve schemas with links to their
  unchanged specialist authorities and one compact base example. Native/hybrid
  component schemas remain in the manifest.
- Preserve source observations across correction, but refresh changed artifact
  readback and hash-bound evidence. No stale PASS reuse or reduced visual coverage.
- No drawing code, tests, dependencies, assets, numeric limits or fidelity
  thresholds changed. Instruction-size reductions are not measured end-to-end
  model-token savings or proof of equal quality on every future source.

## 3.11.0 — 2026-09-10 — source paint composition and construction preflight

- Added explicitly planned opaque color-tree composition to the existing palette boundary pipeline. Tree masks stay inside source-visible support; transparent holes, quantized visible colors and existing budgets remain invariant. No output-derived filler, stroke inflation, new renderer or model.
- Replaced late-only validation for manifest-based native construction with shared appearance/regional preflight and exact source binding before slide mutation.
- Made structure-only declarations invoke the same regional auditor instead of appearing not applicable.
- Added source-color reconstruction, true-hole, translucency rejection, budget and preflight regressions. Pixel stairs, owner-boundary antialiasing and biological identity remain independently reviewed limitations.

## 3.10.0 — 2026-09-10 — joint visible coverage

- Replaced independent-object reconstruction guidance for touching assemblies with a common source-support/ownership/boundary pipeline.
- Added a bounded marked-source candidate partition adapter that reuses the pinned ImageTracerJS palette boundary scan and native component/paint serializer. No output-hole fill, inflation, hidden continuation, new model or runtime dependency.
- Extended the existing regional structure contract with located introduced-hole and filled-source-hole evidence; retained open-crack reporting and all previous color/distance checks.
- Added regression tests for shared coverage, real holes, ownership ambiguity/failure, source binding, complexity limits and hole relocation.

## 3.9.0 — 2026-09-09 — executable native appearance

- Converted the approved 24-candidate review into a lightweight construction
  capability: manifest part trees, nested local coordinates and editable groups.
- Reused the existing path serializer with one native Paint implementation for
  solid, linear and bounded Office path gradients, including multiple alpha stops.
  The restricted SVG-input profile remains explicit and unchanged.
- Added opaque source-patch color sampling into real Paint values, source-bound
  construction verification, and retained independent final-render evidence.
- Replaced representation guidance in its authoritative locations: no default
  whole-assembly image when internal parts must remain editable. No model installs,
  asset imports, pixel-fidelity claims or per-figure coordinates were introduced.
- Qualified synthetic cells, attached surface details and a non-biological surface
  through native export and real Office 16.0 save/reopen/render/edit. Inner-group
  editing requires exposing it by ungrouping its outer assembly in the tested COM
  workflow; file nesting alone is not a universal selection guarantee.

## 3.8.0 — 2026-09-09 — source-bound appearance contracts

- Integrated the approved 23-project source review into one appearance contract
  shared by source inventory, generation preflight and the existing quality runner.
- Reused Pillow/NumPy, the existing final-render provenance gate and recursive PPT
  reader. Added declared source-relative color/tone diagnostics and scoped native,
  mixed and raster-internal evidence. No new model, dependency or vendor fork.
- Bound generated prompts to authorized invariant requirements and their contract
  hash. Changed contracts/prompts cannot inherit stale evidence. Legacy native
  schemas remain compatible; legacy hybrid appearance is explicitly unverified.
- Replaced overlapping planning and acceptance guidance. Flat sources, brighter
  foregrounds, uncertain overlap and unsupported scope do not inherit invented
  depth or an overall similarity pass. Manual scientific review remains separate.
- Added adverse/control regressions for appearance, provenance, representation,
  generation and runner boundaries. Existing native geometry thresholds unchanged.

## 3.7.0 — 2026-09-09 — governed hybrid components

- Kept the three reconstruction modes and native defaults; added an orthogonal,
  explicitly approved hybrid editing policy with object-level picture scope.
- After review of 22 related projects, reused existing package/Pillow capabilities
  for one asset/instance contract, built-in generation preflight, provenance hashes,
  recursive picture transforms, crop/visible-resolution/anchor checks and strict
  read-only replacement qualification. No new server, model stack or dependency.
- Integrated the contract into the existing manifest validator, PPTX auditor and
  quality runner. Native-required roles cannot be assigned to images. Generation
  permission and transmitted-reference permission remain separate; failed outputs
  cannot enter the approved asset inventory.
- Replaced conflicting raster/native-only guidance across mode, backend, component
  and QA references. Kept exact native structure gates unchanged and manual visual
  review distinct. Automated provenance is not authenticated scientific truth.
- Added isolated contract, media/geometry, failure-path, replacement and runner
  regressions. Live generation and arbitrary scientific-figure fidelity are not
  implied by this release entry; Git publication is a separate user action.

## 3.6.0 — 2026-09-09 — bounded source paint partition

- Reviewed the relevant implementation paths of 22 GitHub projects; retained the existing pinned ImageTracer/Pillow stack without new packages, models or hosted processing. Shared-boundary and safe compound-path organization informed the adapter, rather than adding figure-specific geometry.
- Replaced ad-hoc per-color tracing with an explicit `palette_edges` representation: one quantized source image, exact lattice contours, intact hole-parent packing and no independent fitting, dropped fragments or invisible backdrop repair. Existing default representations remain explicit and compatible.
- Introduced source-bound part plans with predeclared native path/command budgets, quantization error provenance, region-to-packed-path ranges and fail-closed diagnostics. Centralized existing native import limits without raising them. Packing reduces serialization/object overhead, not geometric complexity or semantic editing work.
- Added exact pixel-center, adjacency, holes, transparency, random partition, budget refusal, immutable failure-output and native readback tests. Full-figure source fidelity and native rendering remain separate gates; this change does not imply Git publication.

## 3.5.0 — 2026-09-09 — source-owned representation pipeline

- Replaced inline selector tracing with one source preparation/ownership stage, explicit contour representation, native preflight and provenance. Shared component traversal governs source membership and structural diagnostics; no figure-specific geometry or exception rules.
- Selected support now defaults to pinned ImageTracerJS raw pixel-cell edges with exact collinear collapse and compound hole winding. Ordinary color tracing retains fitted contours; callers can explicitly request smooth support, without automatic fallbacks. Upstream code and runtime dependencies are unchanged.
- Added source/hash/crop/selector-bound connected-part witnesses, complete unassigned-component metadata and output path/command complexity. No largest-blob heuristic, hole filling, output ignore masks or hidden-surface inference.
- On a frozen seven-case comparison, initial fitted candidates did not qualify all cases. One bounded raw-edge representation correction passed independent SVG and Microsoft PowerPoint 16.0 raster tests at the same limits. These are isolated support tests, not whole-figure acceptance; pixel stair steps, uniform-fill approximation and foreground occlusion holes remain explicit.
- Added deterministic/adversarial regressions for source ownership, nested holes, single-pixel bridges, diagonal contacts, source-border geometry, random masks, native custom paths and fail-closed representation handling. No commit, push or release implied.

## 3.4.0 — 2026-09-09 — source support and structural evidence

- Reviewed 21 related GitHub implementations, excluding a 3D mesh-only result; retained pinned ImageTracerJS/Pixelmatch instead of adding models or changing threshold semantics.
- Added source-frozen visible-support selectors with source/mask/recipe hashes, every component/hole and explicit uniform-fill approximation. No hole filling, fragment omission or hidden-surface inference.
- Extended the existing regional contract with missing/extra support, IoU, exact discrete bidirectional boundary distances and complementary-connectivity topology. Original color gates remain mandatory.
- Added adversarial regressions for narrow gaps, lost branches, shifts, extra regions, color/structure separation, deterministic native trace candidates and fail-closed evidence/complexity limits.

## 3.3.0 — 2026-09-08 — text and path clearance

- Replace presence/typography-only label acceptance with coordinated text placement and path clearance; retain source text, hierarchy and route semantics.
- Integrate conservative native textbox/path checks into the existing validator and quality runner. Dense text-bearing PPTX without clearance evidence is unverified.
- Separate actual paragraph/run fonts from imported shape-level defaults, and numeric protected-box clearance from rendered glyph visibility.
- Regression tests cover crossing lines, arrowheads, thick strokes, fully covering paths, duplicate/missing selections and unsupported geometry. No new dependency or Git publication.

## 3.2.0 — 2026-09-08 — host-surface reconstruction

- Replace independent-part-only construction with explicit host/detail ownership, shared projected coordinates, source boundary landmarks and occlusion ordering.
- Integrate native relationship auditing into the existing manifest validator and quality runner; preserve separate geometry, pixel and manual visual results.
- Add regression cases for wrong ownership, detached or shifted details, foreground order, concave-host escape, invalid evidence and unsupported geometry.
- Independent user-requested retests start from the raw reference, not previous builders or deck components. Existing source tracing and renderer dependencies remain unchanged. No Git publication implied.

## 3.1.0 — 2026-09-08 — source-specific component fidelity

- Replace recognition-only completion for faithful scientific components with source-observed inner geometry, view, topology and occlusion requirements; distinguish this from semantic rebuilding.
- Bundle pinned, unmodified ImageTracerJS and Pixelmatch cores with licenses and source hashes. Add bounded local component tracing, native SVG preflight and provenance; no new model or hosted service.
- Add source-pixel regional contracts and final-artifact/render/source hash checks to the manifest and QA runner. Report local and worst-window differences; missing evidence stays unverified. Manual semantic review remains separate.
- Correct paragraph readback to use real newlines instead of literal backslash-n separators, with actual PPTX regression coverage.
- Decisions follow inspection of 23 related repositories' key implementations. The source figure/current PPT are unchanged; this entry does not imply a Git commit, push or release.

## 3.0.0 — 2026-09-08 — local upgrade candidate

- Replace curve-name aggregation and first-match-only checks with slide/object/path identity and per-instance comparison. Apply axis-aligned group transforms and flips; explicitly reject unsupported geometry and require component selection for multi-path shapes.
- Preserve crop-height amplitude in trace schema 2; record source hashes, interpolation evidence and configurable coverage/gap thresholds. Failed extraction does not emit a certified complete curve. Legacy trace schema 1 remains peak-normalized evidence.
- Return source primitive to actual PPTX object mappings from the native SVG helper without changing its supported SVG profile or vendored implementation.
- Replace unbounded text substring checks with token-aware, object-local matching and optional inventory page/name/ID/count scopes.
- Add per-run typography evidence, source-justified bounded exceptions and explicit unresolved inherited-font status alongside role-ratio checks.
- Scope draw.io IDs per graph model; validate explicit draw.io and active Excalidraw references.
- Separate named geometry from directed endpoint evidence. Add the unified local QA runner with transparent applicability and no inferred visual sign-off.
- Keep installed dependencies, upstream vendor code/assets, source figures and diagram-family preservation unchanged. No new model, OCR stack or web application.

This candidate follows a 24-repository README/license/core-code review. The earlier 2.7.0 release remains in Git history; this entry does not imply a commit, push or release of 3.0.0.
