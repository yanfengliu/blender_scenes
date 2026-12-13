# Review 4: implementation

## Target

The pose, expression, hair and profile changes are local on main at `400b8e9ad2a4157c3fdbb71181c85cf8ad113454`. The eleven Python files in `outputs/akari/natural/source/` were compared to the corresponding files in `outputs/akari/daylight/source/`. The complete local patch is `outputs/akari/natural/source.patch` (SHA-256 `2d4e5d86561b0b6e46788a7e3f76edf3003d3eddbd29b4485a7a13e58458b677`). The reviewed checker has SHA-256 `7ad9fd4e0d6ff725774ca4f617072ae4d0eb69f76bf4ba7aff2c632e3b2813db`.

## Reviewers and coverage

An independent local reviewer checked the Python source for the pose, side profile, expression keys and drivers, hair and tests. The implementation owner handled the Blender and visual checks.

## Reports

### Local reviewer

Approved. No material findings in the daylight-to-natural Python changes. All 11 working files matched the snapshot and patch byte-for-byte, parsed successfully, and both SHA-256 hashes matched. The expression keys account for mesh centering in `scenes/campus_mesh.py:276–289`. The builder runs the expanded checks after reopening the saved file in `tools/build_campus.py:66–69`. Blender and visual verification were outside my review.

## Findings and disposition

The reviewer reported no findings.

## Verification

Blender confirmed matching camera transforms, lenses, sensor heights and aspect ratios across all ten views. It rejected the earlier profiles and in-memory changes to the new meshes, hair, facial controls and drivers. Both slider extremes and two alternate expressions passed. The unmodified file passed on reopening.

## Round outcome

The reviewer approved the eleven source files. The plan records the visual checks.
