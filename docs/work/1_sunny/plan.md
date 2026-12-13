# Original full-body university student

Status: active
Owner: Codex
Created: 2026-12-12
Updated: 2026-12-12

## Problem and outcome

Install Blender if absent and create an original, realistic full-body 3D model of a 21-year-old Japanese university student. The owner wants to iterate on the reference before modeling begins.

## Scope

Retire the old sailor models and their dedicated tools. Keep the donut, shared tooling, Git history and permanent reviews intact. The new model will use fresh source and an approved reference. Keep images and generated Blender files local.

## Approach

Store the full-length photo references in ignored `outputs/akari/references/`. The third look uses a brighter expression, a burgundy knit, checked mini, shoulder bag, bare legs and boots. Confirm the preferred design before starting the Blender mesh.

## Acceptance criteria

- Blender runs locally. Removing the previous character leaves the unrelated scene and shared tools intact.
- The owner approves the full-body reference before modeling.
- Reopen the resulting editable Blender scene and inspect the likeness, clothes and silhouette in full-length, portrait, rear and oblique views.

## Implementation steps

- Install Blender and verify the existing official Blender Lab MCP build.
- Remove the previous models, generate design options and agree on the reference.
- Build and inspect the approved model, document rebuilding and verify delivery.

## Outcome

Blender 5.3.1 is installed with Metal available. The old character was retired at `09f045a500be042901b410067b76fd235d438295`. The 37 character scripts are gone. The five retained source and tool files match their previous Git objects, and the donut instructions are intact. All remaining Python files parsed, the work records checked and the three official MCP donut renders passed inspection. Fleet reported 579 passing tests, four skipped and one failure. Both that failure and the sync check identified only the unrelated detached voxel checkout. The owner allowed that exception. The automatic approval review blocked external reviewers before launch because repository content could leave this machine. No independent verdict was obtained.

The early stylized draft was discarded. The adult references are local. The new 3D model is pending reference approval.
