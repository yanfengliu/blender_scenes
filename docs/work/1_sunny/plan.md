# Original full-body university student

Status: complete
Owner: Codex
Created: 2026-12-12
Updated: 2026-12-13

## Problem and outcome

Install Blender if absent and create an original, realistic full-body 3D model of a 21-year-old Japanese university student. The owner selected a classroom portrait after iterating on the reference, requested more realism and then flagged the stance, hands, chest and fabric. They later selected a fitted white short-sleeved V-neck and asked for the body and outer clothes to be editable independently, with a better transition into the thighs. Keep the previous versions for comparison.

## Scope

Retire the old sailor models and their dedicated tools. Keep the donut, shared tooling, Git history and permanent reviews intact. Build the new model from fresh source and the supplied reference. Keep images and generated Blender files local.

## Approach

Store the full-length photo references in ignored `outputs/akari/references/`. Use the supplied `campus.png` portrait for the face, clothes and room. Infer the legs and shoes below the crop from the earlier full-length direction.

## Acceptance criteria

- Blender runs locally. Removing the previous character leaves the unrelated scene and shared tools intact.
- Use the reference selected by the owner before modeling and preserve the original crop as well as a full-length view.
- Reopen the resulting editable Blender scene and inspect the likeness, clothes and silhouette in full-length, portrait, rear and oblique views.
- Check the hair ends, shoulder strap, hand placement and desk contact independently of the likeness. Compare the revised renders with the previous model and the original photo.
- Check that each knee tracks over the corresponding boot, each hand is a single surface with five distinct digits and the shirt follows a rounded torso in front and side views.
- Hide the outer clothing in a separate scene. Check the opaque form from the front, rear and side, including the inseam, the leg openings and the fit under the skirt.
- Improve the direction of the light, contact shadows and skin and material detail. Preserve the fitted character and camera framing. Inspect the portrait, clothing, hands and floor at render resolution.
- Check the revised pose, smile and hair with the same cameras. Inspect the side profile from the owner's screenshot, measure both sides independently, and check the shirt against the separate fitted surface.

## Implementation steps

- Install Blender and verify the existing official Blender Lab MCP build.
- Remove the previous models, generate design options and agree on the reference.
- Build and inspect the approved model, document rebuilding and verify delivery.
- Refine the pose, surfaces and lighting. Check the saved scene and preserve the comparison in the [visual review](reviews/0_implementation.md).
- Rebuild both legs, the two arm and hand meshes, and the upper torso and knit panels. Add cameras for each hand and measure the reported defects in the reopened file.
- Make the fitted body continuous from neck to upper thighs. Cut the shirt and skirt on their own meshes and add yarn textures, edge binding, stitches and fibers. Test the layers, rendered surfaces and the lower front contour.
- Compare lighting alone with the complete material pass, check the reopened shaders and window shadow paths, and compare the saved meshes and cameras against the fitted revision.
- Relax the knees and hands, fit the arms around the bag, add editable facial controls and layer the hair. Rebuild the underlying profile and the shirt's front panel. Challenge the checks with the earlier models and isolated defects in memory.

## Outcome

Blender 5.3.1 is installed with Metal available. The old character was retired at `09f045a500be042901b410067b76fd235d438295`. The 37 character scripts are gone. The five retained source and tool files match their previous Git objects, and the donut instructions are intact. All remaining Python files parsed, the work records checked and the three official MCP donut renders passed inspection. Fleet reported 579 passing tests, four skipped and one failure. Both that failure and the sync check identified only the unrelated detached checkout. The owner allowed that exception. The automatic approval review blocked external reviewers before launch because repository content could leave this machine. No independent verdict was obtained.

The early stylized draft was discarded. The adult references are local. The owner selected the uploaded campus photograph. The resulting local model is `outputs/akari/model/Akari.blend` (SHA-256 `a4a80747060ac66a84ee73f4cce5b45219c9628d395facf5fe9a4d8d77d902b9`). The two scenes share the same editable figure, with 193 character objects and 37,626 curve strands. Reopening in Blender verified the packed texture, character hierarchy, floor contact, camera bounds and GPU settings. In-memory negative controls caught different devices, a room in the inspection view, clipped framing and an unparented arm. I inspected all five native 1728-pixel-high renders. The closest match is the front camera. Hair clumps, skin, hands and the inferred profile still look computer generated. The pose is static and the facial texture supplies the eyes and expression.

The second local file is `outputs/akari/realism/Akari.blend` (SHA-256 `427f04a0762a1d78cd8dde4b55d93377de352ab0b8afb54644f04a46351dc30a`). It contains 300 character objects and 44,428 native hair strands. The original file is unchanged and its source is backed up under `outputs/akari/model/source/`. The revision changes the physical pose, surface colors, skin and eye shading, length and taper of the hair, cloth folds and lighting. The face and neckline use the packed photograph. The reverse side, profile and lower body are still interpretations. The model remains static.

The saved revision passed the Blender checks. The previous model failed the new hair and strap checks. The test for desk feet caught a duplicated pair at the back of each desk in the first review build. In-memory negative controls also detected a raised hand, intersecting strap, hand inside the skirt and disconnected coat shader. The official Blender Lab MCP rebuilt the donut with Metal. I checked all three donut views. All 12 Python scripts parsed and the work document checks passed.

The source remains in the primary checkout on main. Fleet again reported 579 passing tests, four skipped and one failure. The first assertion in the repository membership test sees the previously approved sibling drift. The sync check lists this repo as current and one additional unlisted project, `survival`, which independently violates the later membership assertion. No changes were made in either sibling. The owner authorized an exception for only the initial issue. Commit and push await a clean check or broader approval. The local model and renders can be used independently.

### Second version render comparison

All five views were rendered by Cycles on Metal from the reopened file. I reviewed them at native resolution. The desk feet reach the floor, the hand rests on the desk and the shoulder strap clears the sweater. The front view has the strongest likeness. The crown still shows pronounced highlights, the skin has fine freckling and the fingers and side view of the eyes look less natural.

| Image | SHA-256 |
|---|---|
| `reference.png` | `f0bcf8838b856ea5b3d7bc2442ebe4724f75ab3415f2c218f48ceeaf960225b2` |
| `full-length.png` | `d6ed4bc68f13ee8fae5b153eba2f0d1f93b6c6cbc457864db07f5774579944a4` |
| `portrait.png` | `36c8c8ea7dfd117e57eaee85c0c328ed2418c8c11a923ab64e38fa534043d2f9` |
| `oblique.png` | `c5ddeaecdf2ea56d66ba94612aa43d4f35f131dea41874c008b40dc89e565655` |
| `back.png` | `59d4191637f325384b0d60ac9e03bc6989b5f416c953e6c0d46e2f42e9fdcbea` |

### Pose and clothing revision

The third local model is `outputs/akari/pose/Akari.blend` (SHA-256 `5a0f0da592176d783e99b686ba6c2aa6756149b66a25a0c6960690d9de76886d`). The earlier models retain their original hashes. The new file opens in Full length and adds Desk hand and Relaxed hand. The source used to build each revision sits in its local `source/` directory. The [pose code review](reviews/1_implementation.md) records the additional check made after the build.

The knee to ankle offset across the rear boot's axis is now about 1.1 cm. Each arm has 37,218 vertices in a connected surface with no open edges, stray vertices or detected self-intersections. Three fingertip pads meet the desk separately. The torso now carries a broader contour through the lower knit, and the garment edges, strap and fastenings were refitted.

The previous file failed the torso and leg checks, including intersecting thighs. After compensating in memory for the earlier toe clearance, the stance check also located the sideways bend in the rear knee. Its hand lacks individual finger selections. In-memory edits of the new file confirmed detection of a deepened center contour, displaced leg, rotated boot, raised heel, detached nail and lifted middle fingertip. Reopening restored the original passing result.

I inspected all seven 1,920-pixel-high renders from the reopened file, including the seeded oblique camera and both new hand close-ups. The shoulders, head tilt and outfit are consistent with the earlier framing. The front and rear show the corrected stance, with smoother knit on the side and distinct thumb and fingertip contours. The desk hand is brightly lit, the knuckles are still soft, and the hair and photo-textured eyes appear less natural in profile. This remains a static portrait. The supplied reference does not establish most of the hands, lower legs or depth.

The shared repository check still reports 579 passes, four skips and one failure. The same unlisted sibling remains in addition to the approved exception. The Blender checkout is current. Source changes are local on main with no commit, push or CI run for the campus model.

All 13 Python scripts parsed, and the work documents and whitespace checks passed. The official Blender Lab MCP runner rebuilt the donut on Metal and closed its owned process. All three inspection renders showed the expected glaze, sprinkles and table setting.

### Separate clothing and fitted form

The white jersey revision is `outputs/akari/jersey/Akari.blend`. The [layer review](reviews/2_implementation.md) covers its source and two gaps corrected in the checker. The finished inseam revision is `outputs/akari/fitted/Akari.blend` (SHA-256 `73404b6fff3601f7c538d473ffd50715229f5613fd60b836789cfcb47c568da1`). Both retain their exact source under `source/`. The earlier pose file still has its original hash.

The latest file reopens in Blender 5.3.1 with 286 character objects, 44,428 hair strands and ten cameras. Campus, Inspection and Fitting all share the same figure. Fitting hides the outer clothes, bag and necklace. The opaque blue finish is part of the body mesh. The T-shirt and skirt each occupy their own collection. The folds, seams and trim fit this static pose. Reshaping the body does not automatically refit those pieces.

The body now closes below the hip instead of dividing at the widest point. After the owner flagged the front, I lowered the start of the leg split by 4.86 cm, tapered the lower abdomen and changed where the legs join the form. After a further request I rounded the inseam, spaced the leg binding by physical width and added two lines of stitching, one per leg. The back, both front quarters, straight-on and lower side previews showed the rounded join and no breakthrough at the hems.

I checked seven native 1,920-pixel-high Cycles renders on Metal. Full length and Reference show the new top and the tucked waist. The two fitting cameras show the shared body. Oblique and Back show the profile, stance and clearance around the bag. Tailoring shows the fine jersey stitches, diagonal skirt weave and topstitching. The skirt, shirt and body can be edited separately. The shoulders and hair still have a modeled appearance, and the eyes depend on the photograph. The lower body and side views are interpretations.

All 13 negative controls failed as expected. The checker rejected the earlier high split at 85.5 cm, a leg breaking through the hip and the earlier pinched inseam. The largest change between neighboring front vertex normals near the inseam fell from 88° to 14.36°. The other ten controls covered opacity, material assignment, layer membership and visibility, stitching, UVs and roughness. Reopening the untouched file restored the passing result. All 15 Python files parsed, and the work records and whitespace checks passed. The official Blender Lab MCP check rebuilt the donut on the GPU, rendered all three inspection views and closed its process. The three images showed the glaze, sprinkles, plate and table setting.

The shared suite reported 579 passing tests, four skipped and one failure outside this project. The direct test rerun and sync check still show the original sibling drift and the independent membership issue with `survival`. The existing exception covers only the original drift. The model, source and renders are local on main. No commit, push or CI run took place for this revision. Once the shared check is clear or the owner broadens the exception, the implementation owner can commit the campus source, README, defect register and work records and push after checking outgoing changes.

### Daylight and material finish

Open `outputs/akari/daylight/Akari.blend` (SHA-256 `b7d485875d836496de8f8c725aca74dd2bbf1c3d3ee51e3484f0673c7e9492d6`). The local [source review](reviews/3_implementation.md) covers the eleven files in `outputs/akari/daylight/source/`. The fitted file retains its previous hash. A Blender comparison matched the saved transforms, vertex positions, mesh topology, UVs, hair and curve coordinates, radii and camera settings across 286 character objects and ten cameras.

The first lighting pass cast a harsh shadow across the nose. A wider sun angle, a weaker beam and a soft wall reflection reduced the contrast while retaining shadows under the fingers and boots. The skin shader separates color variation, relief and oil distribution. The new finishes include leather grain, maple fibers, woven serge and cotton, and fine directional texture on the opaque fitted panels.

I inspected all ten 1,920-pixel-high Cycles renders on Metal, including the seeded oblique view. The face retains cheek color with softer shadows and fewer dark specks. The close-ups show the different weaves and the nail and desk reflections. Both studio scenes have a continuous gray background. The photo-based eyes work best from the front. Hair still groups into locks in profile, the knuckles are soft, and a sliver of blue binding is visible inside the white neckline in the portrait. The earlier geometry and pose are unchanged.

The previous build failed the new material checks. A scratch Blender run caught all 18 in-memory changes, including a shifted window frame, excess fill, shadowless sun, visible cutter, broken eye mask, missing contact shading and disconnected shader inputs. The saved model passed on reopening. All 15 Python scripts parsed. The work document and whitespace checks passed. The official Blender Lab MCP check rebuilt the donut on the GPU, rendered all three views and closed the owned process. The inspection views show the glaze, sprinkles, plate and tabletop.

The shared suite reported 579 passes, four skips and one failure. The sync check shows this checkout as current. The separately run membership assertion still rejects `survival` in addition to the approved drift exception. Source and documentation remain local on main. No commit, push or CI run took place. The implementation owner can commit the reviewed sources and supporting records once both checks pass or the exception covers the remaining issues.

### Pose, expression and side profile

Open `outputs/akari/natural/Akari.blend` (SHA-256 `7bd9aae21a5b9b1e91cbb118e970f3ecf20bc469cfe4fc10354a6c34d1ab3010`). The previous daylight file retained its hash. An [independent review](reviews/4_implementation.md) checked the current Python files against the snapshot. The supplied side screenshot came from an intermediate expression pass. Camera transforms, lenses, sensor heights and aspect ratios match that pass and the previous daylight model across all ten cameras.

The body now carries its weight on the forward leg. The relaxed knee follows the turned boot. The desk hand touches the maple at the index, middle and ring fingertips. The relaxed hand has a softer curl. The arm clears the bag, body and outer shirt. The inspection scenes hide the desk, so the outstretched hand has no visible support there. The head tilt is milder. The selected face mesh has three shape keys and the brows and lashes follow them. Hair separates into longer groups down the back and shorter tapered locks around the face.

The earlier profile had two causes. A band in the underlying shape changed depth abruptly. A small displacement on the shirt made a visible point. The new profile follows the shoulder heights, rounds more gradually into the upper torso and puts the fullest part lower. The shirt spans the front and eases away underneath. On the two sides, the largest forward distances on the knit mesh changed from 21.01 and 21.25 cm to 19.23 and 19.47 cm in scene coordinates. The earlier width and clearance checks still pass.

I inspected all ten 1,920-pixel-high Cycles renders on Metal, plus the opposite side and a seeded three-quarter angle. The profile no longer sticks out at a point. The close-ups show the knit and seams and the hand touching the desktop. The collar covers the blue trim in the dressed portrait. Hair still groups together near the crown. The photo-based irises are most convincing from the front and the finger joints are still soft. The pose and clothing remain static.

All 16 negative controls failed for their intended reasons. These included the previous shirt and body contours from both earlier files, narrow ridges added to either surface, an arm crossing the torso, the earlier stance and hair, a strand crossing an eye, a blunt strand, fixed or frozen facial motion and disconnected brow and lash controls. Reopening the intact model restored the passing result. The face and companion keys followed four combinations of settings, including both slider limits.

Two additional Portrait renders show the quieter and warmer settings. The stronger smile compresses the eye texture more, so the model opens with the milder expression. The side comparison uses the owner's screenshot. The other comparisons use the prior daylight renders. All four pairs loaded and switched in the preview at widths of 320, 540 and 736 pixels. All 15 Python files parsed. The work records and whitespace checks passed. The official Blender Lab MCP build ran on the GPU and closed its headless process. I inspected the hero, overhead and detail views for intact icing, sprinkles and table setting.

### Delivery on 2026-12-13

The owner directed the commit after both fleet issues were reported. The rerun had 579 passes, four skips and one failure for stale instructions in `voxel`. The sync check lists this project as current and still reports the unclassified `survival` checkout. Neither sibling was changed.

All eleven campus scripts matched the independently reviewed snapshot byte for byte. The saved model matched the recorded SHA-256 and passed the Blender checks on reopening with 144 character objects and 42,778 hair strands. Git retains the source, tools, README, defect register and review records. The reference photograph, Blender files and previews stay local.
