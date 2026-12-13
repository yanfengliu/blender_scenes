# Review 0: implementation

## Target

The first realism revision of the local campus model and its five 1,920-pixel-high renders are retained in `outputs/akari/reviews/desk-check/`. The baseline is `outputs/akari/model/` and the original photo is `outputs/akari/references/campus.png`. The target was the rendered artwork in the workspace on main at `400b8e9ad2a4157c3fdbb71181c85cf8ad113454`. The images and scene are local assets.

## Reviewers and coverage

A local visual reviewer compared the five views. The reviewer received a note about the desk feet while reviewing. The reviewer's turn ended with an error after saving the report below. This review covers the artwork only. Automatic approval review had rejected external code review because repository contents could leave the machine.

## Reports

### Local visual reviewer

I compared all five native renders of Akari.blend (SHA-256 `d0ba106a814edec19d0c50153f52d5642a28febd6caeb3b3b4972af01fb9cf7d`) with the earlier views and the campus photograph. Akari looks more realistic, especially from the front. Darker hair follows the shoulders more naturally, the collarbones and knees have clearer contours, and the fingers resting on the desk make the lean more convincing. The skirt folds break up the previously uniform pleats.

One visible regression needs correction. In the full-length view, the front desk’s metal legs end above their floor shadows. The earlier render shows rubber feet closing that gap.

I saw no comparable regression in the figure. The rear and oblique views still reveal broad hair clumps and stiff, rounded fingers. The eye looks flat in profile, and the skin remains smoother than in the photograph.

## Findings and disposition

| ID | Finding | Disposition and reason | Repair or follow-up |
|---|---|---|---|
| F0 | Gaps below desk legs | Accepted. The rail fastener loop placed both sets of feet at the back. | Restored foot placement inside the leg loop and added a check for distinct, grounded feet. |
| F1 | Broad clumps, rounded fingers, flat eye in profile and smooth skin | Accepted as remaining limitations of the static portrait. | Adjusted the highest hair guides, added fine skin color variation and kept the facial texture and static pose. |

## Verification

The revised check rejected the reviewed scene because individual legs lacked a matching foot and passed the repaired file at `outputs/akari/realism/Akari.blend`, SHA-256 `427f04a0762a1d78cd8dde4b55d93377de352ab0b8afb54644f04a46351dc30a`.

## Round outcome

The local visual report found improvements in the figure and one regression in the furniture. The owner of the implementation checked the repair. No independent code review verdict was available.
