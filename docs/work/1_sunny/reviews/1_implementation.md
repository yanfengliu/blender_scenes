# Review 1: implementation

## Target

The local pose revision of the campus portrait was built in blender_scenes on main at `400b8e9ad2a4157c3fdbb71181c85cf8ad113454`. The reviewed source is retained at `outputs/akari/pose/source/`. The subject was `scenes/campus.py`, `scenes/campus_limbs.py`, `scenes/campus_hands.py`, `scenes/campus_outfit.py`, `tools/build_campus.py` and `tools/check_campus.py`. The reviewed checker has SHA-256 `8f2ebfce03ec375871cb19809aac91f5608788d94c6c573e0e59dc4623c3e318`. The built model at `outputs/akari/pose/Akari.blend` has SHA-256 `5a0f0da592176d783e99b686ba6c2aa6756149b66a25a0c6960690d9de76886d`.

## Reviewers and coverage

A local reviewer read the Python for the stance, hands, torso, clothing and verification, using `outputs/akari/realism/source/` for comparison. The implementation owner handled the Blender runs and visual comparison. External CLI reviewers were unavailable after automatic approval review blocked sending repository content off the machine.

## Reports

### Local pose reviewer

**Approved for the six Python files reviewed.** I found no material defect in the pose changes or their checks. The legs use the boot’s axes, the hands have connected fingers and individually fitted contact pads, and the cardigan bridges the lower torso contour. All six files parsed successfully.

One minor gap remains in `tools/check_campus.py:82–93`. The test measures the front peaks and fastening depth. Restoring the deep center groove at `scenes/campus_outfit.py:119–120` could still pass. A center-to-neighbor depth check would catch that regression.

I compared the working files with the earlier source. I did not run Blender, inspect renders, or independently verify the artifact hash.

## Findings and disposition

| ID | Finding | Disposition and reason | Repair or follow-up |
|---|---|---|---|
| F2 | The torso section test could miss a deep center groove. | Accepted. Measuring both sides leaves the center unconstrained. | Compare the center depth with the nearby surface at three heights. |

## Verification

The updated check rejected a 1 cm local indentation at 122 cm in an in-memory copy. It passed the reopened, unchanged model. The original source for the build remains in the local snapshot. The checker with the additional assertion is in `tools/check_campus.py`, SHA-256 `2fc15378f87e9a598b40f765b3122c40764984dab467e70101bb65bd1ce6b99f`.

## Round outcome

The local reviewer approved the implementation. The implementation owner added and exercised the suggested regression check. The review covers code. Visual acceptance remains with the owner of the portrait.
