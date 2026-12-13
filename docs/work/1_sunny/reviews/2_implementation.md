# Review 2: implementation

## Target

The reviewed revision is the local white jersey and fitting form in blender_scenes on main at `400b8e9ad2a4157c3fdbb71181c85cf8ad113454`. The exact source is retained in `outputs/akari/jersey/source/` and `outputs/akari/jersey/source.patch` alongside the local build `outputs/akari/jersey/Akari.blend` (SHA-256 `cf19ee98e9ac09b95824512c9d6f1521858dafffc455ff0e23427c52c47fdd00`). The files reviewed are `scenes/campus.py`, `scenes/campus_form.py`, `scenes/campus_textiles.py`, `scenes/campus_outfit.py`, `scenes/campus_limbs.py`, `tools/build_campus.py` and `tools/check_campus.py`. The reviewed checker has SHA-256 `1be76ace3f584ff569e4ee4b88d18a3106b0284a70f146c4525b7356451a953f`.

## Reviewers and coverage

A local independent reviewer checked the Python for the form, outfit, scene visibility, textile materials and saved scene checks. The implementation owner ran Blender and inspected the renders. The review predates the owner's additional request to polish the inseam. The later source and check repairs are retained separately in `outputs/akari/fitted/source/`.

## Reports

### Local layer reviewer

Read-only review matched all seven snapshot files to the working copies and confirmed the checker hash. I found no geometry or scene-construction blocker in source. Two concrete gaps in the reopen check are worth closing. tools/check_campus.py:287–309 checks opacity only for outer panels. Setting Form | slate blue Alpha to 0, or assigning the throat material to all body faces, would pass. Validate opaque Principled outputs on the used form slots and require the intended form material on the torso/hip faces. At :337–349 newly moving the jersey or a sleeve into Arms would leave it visible in Fitting and still pass because the expected pieces come from the same collections being tested. Assert named panels and their stitches/nap belong to the intended garment, then check that layer visibility and collection.hide_render match. Use in-memory mutations as negative controls. No Blender or pixel checks performed.

Source review found no construction blocker. The reopened-file checks can miss transparent or reassigned form materials and garment pieces moved into a visible collection. I sent the parent agent the affected lines and suggested negative tests. All seven snapshot files matched the working copies. I did not run Blender or inspect renders.

## Findings and disposition

| ID | Finding | Disposition and reason | Repair or follow-up |
|---|---|---|---|
| F3 | The fitted body could lose its opaque material. | Accepted. The original check inspected only the shirt and skirt. | Trace the active shader of each used slot and verify the materials below the neckline. |
| F4 | A panel or its surface detail could move outside the hidden collection. | Accepted. The old check trusted the collection contents. | Locate the named pieces independently and check membership of the panels and descendants, collection render flags and per-scene visibility. |

## Verification

Blender reopened the reviewed build. In-memory edits lowering the form material's opacity, changing a face to the throat material, disabling the shirt collection, moving a sleeve or the neckline fibers into the arm collection and enabling the shirt in Fitting each failed the corresponding check. The repaired checker also passed on reopening the later fitted build. Its SHA-256 is `aae9ab1f722dd1f63f749f2db460c1759fad9f96a1624155dc3a92544183a228`.

## Round outcome

The reviewer found no construction blocker. Both gaps were corrected and checked locally. The later inseam revision was verified by the implementation owner.
