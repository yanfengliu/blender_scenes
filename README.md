# Blender scenes

## Akari in the seminar room

Open `outputs/akari/natural/Akari.blend` in Blender. It opens in **Full length**. Use **Render → Render Image** (F12) to see the Cycles shadows, hair and surface detail. PNG previews sit beside the model. Compare `oblique.png`, `portrait.png` and `full-length.png` with the matching views in `outputs/akari/daylight/` to see the new silhouette, expression and stance.

The head mesh is selected on opening. In **Object Data Properties** (green triangle), expand **Shape Keys**, choose a key under **Basis** and change **Value**. **Smile** lifts the cheeks, mouth corners and lower lids together. **Brow lift** raises one brow slightly more than the other. **Soft gaze** eases the eyelids toward each other. The brows and lashes follow automatically. The saved values are 0.63, 0.42 and 0.14 respectively.

The local folder includes four additional previews. For the `quiet.png` expression set the three values to −0.53, −0.18 and −0.32. For `warm.png` use 0.945, 0.64 and 0.63. `opposite.png` and `three-quarter.png` show the same model from two extra angles. These previews leave the saved scene and its ten cameras unchanged.

Use the scene selector in the upper right to switch between three views of the same character. Changes to a mesh appear in every scene.

- **Campus  |  afternoon** shows the dressed character at her desk. Cameras include **Full length**, **Reference**, **Portrait** and **Desk hand**.
- **Inspection** removes the room. Use **Back**, **Oblique**, **Relaxed hand** or **Tailoring** for the fabric and seams. The outstretched hand rests on the desk in the classroom.
- **Fitting** hides the T-shirt, skirt, necklace and bag. Use **Fitting** for the whole figure and **Form detail** for the front from shoulders to upper legs.

To switch cameras, select one in the Outliner, move the pointer over the 3D viewport and choose **View → Cameras → Set Active Object as Camera**. For the intended crop set the output width and height according to the camera’s `aspect` custom property. The builder sets these dimensions automatically for each PNG.

**Side window** controls the main light. **Wall return** softens the shadows on the far cheek. The classroom adds **Afternoon sun** and an off-camera window frame that casts shadows. The other scenes use a gray studio backdrop. Check **Portrait** for skin relief and highlights, **Desk hand** for contact shadows on the maple and **Tailoring** for the cotton and serge. The skin shader separates pores, color and reflected light. The leather grain sits under a separate wax finish.

Expand `AKARI   /   21` in the Outliner. The body, T-shirt and skirt have separate collections. Toggle a collection’s checkbox to include or exclude that garment in the active view layer. The body has a closed mesh from neck to thighs with an integrated opaque slate-blue finish, separate shoulder caps and separate limbs. The inseam curves into two stitched leg openings. There is no bra mesh. The white cotton V-neck has a ribbed binding and double stitching at the sleeves. The pleated skirt uses a separate serge weave. Surface fibers and stitches follow their parent panels when moved as objects. The folds and trim are static. Reshaping a panel or the body can require manually refitting adjacent parts.

This is a posed, clothed portrait of an adult university student. The photograph supplies the facial texture and some color variation at the neckline. The sculpt has separate material controls for eye moisture, lip gloss and skin. The irises and the closed lip line are textured, so the controls work best for small changes. The eyes have no independent aiming control. Depth, the reverse side, lower legs and boots were inferred from the single view and earlier full-body direction. The body has no animation rig. Select `Akari  |  move character` to move the entire figure. The hair is editable Curves geometry, and the clothes, jewelry, bag, desk and room are separate parts.

The original reference is packed in the local Blender file. Keep that file private if the photograph is private. Opening it needs no other assets. Rebuilding from [scene source](scenes/campus.py) requires the original 1152 × 1728 `outputs/akari/references/campus.png`, which stays out of Git. You can also save the packed image from Blender's Image Editor. The builder checks its SHA-256 before interpreting the facial coordinates.

These commands use Blender 5.3.1 on macOS. Choose a fresh output directory to protect previous edits.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/build_campus.py -- --output-dir outputs/akari/rebuild
blender -b outputs/akari/rebuild/Akari.blend --python-exit-code 1 -P tools/check_campus.py
```

For a preview append `--size 900 --samples 12 --views Reference "Full length" Oblique` to the build command. The default is 1,920 pixels high and up to 88 samples across ten cameras. To reproduce the latest previews append `--samples 44`.

The builder reopens the file before rendering. It checks camera framing, packed textures, facial movement, expression drivers, hair length and taper, hierarchy, render settings and desk feet. It traces sunlight through the side window and checks the shadow and surface controls on the rendered materials. It measures the front and side contours of the shirt and body separately. Other checks cover garment visibility, weave coordinates, stitches, clearance around the arms, hip contours, leg joins, stance, boot alignment, sole contact, hand geometry, nail placement and contact between the desk and three fingertips. Each arm includes vertex groups for individual fingers. The weekly schedule uses a local Japanese font converted to mesh, with an English fallback when unavailable.

## Strawberry donut

A procedural strawberry-glazed donut built and rendered through the **official Blender Lab MCP** in headless Blender 5.2.
The scene includes uneven fried dough with procedural pores, a pale proofing band, solid icing with drips, individual sugar sprinkles, a porcelain plate, linen, coffee, three cameras, and Cycles lighting.
All geometry and materials are editable, and no external textures or models are required.

## Open the result

Open `outputs/donut/strawberry_donut.blend` in Blender.
The hero camera is already selected; press **Numpad 0** for the camera view and **F12** to render.
The rendered images are `outputs/donut/hero.png`, `overhead.png`, and `detail.png`.
Generated `.blend` files and renders remain local under ignored `outputs/`; the small procedural source is tracked.
Follow the [repository retention rules](docs/policies/local-rules.md): retain reusable source, scripts, and documentation in Git, and remove completed debug/scratch artifacts after use.

## Rebuild headlessly on Windows

Requirements: Blender 5.2, Git, and [uv](https://docs.astral.sh/uv/getting-started/installation/).
This machine already has them.
From this repository in PowerShell:

```powershell
.\tools\setup_blender_mcp.ps1
.venv\Scripts\python.exe tools\build_donut_mcp.py
```

Use `--blender 'C:\path\to\blender.exe'` if Blender is installed elsewhere.
For a quick preview, append `--size 1100 --samples 40`.
The default is a 1500 × 1200 hero render at 96 samples, plus two 900 × 900 inspection renders.
The runner launches its own headless Blender instance on an available loopback port, connects an actual MCP client to `blender-mcp`, and calls `execute_blender_code` for both modeling and rendering.
It closes its Blender process and MCP stdio connection in cleanup, including when a request fails.
It does not attach to an already open Blender instance or modify user preferences.

The setup script pins Blender Lab MCP commit `4309a39646e644261624bfcd2bca669b343b7621` and MCP SDK `1.29.1`.
The upstream package currently allows MCP 2.x even though it imports the removed `mcp.server.fastmcp` API; the SDK pin avoids that verified startup failure.
Do not replace this setup with plain `uvx blender-mcp`: the similarly named community project is a different implementation.

## Connect Blender MCP to Codex for interactive editing

1. In Blender 5.2, open **Edit → Preferences → Get Extensions**, allow online access, and add `https://lab.blender.org/` as an extension repository. Install the **MCP** extension from Blender Lab.
2. In **Preferences → Add-ons**, expand **MCP**, set its host to `127.0.0.1` and port to `9876`, then select **Start MCP Bridge Server**. Keep this Blender instance open while using it.
3. In Codex, open **Settings → MCP servers → Add server**, select **STDIO**, name it `blender`, and use the executable installed by this project: `C:\Users\38909\Documents\github\blender_scenes\.venv\Scripts\blender-mcp.exe`. No command arguments are needed. Set `BLENDER_MCP_HOST=127.0.0.1` and `BLENDER_MCP_PORT=9876` in its environment.
4. Save and restart the MCP server. If the tool list in an existing task is not refreshed, reopen the task or start a new task. Ask it to inspect the current Blender scene before editing.

Equivalent entry to merge into your existing `C:\Users\38909\.codex\config.toml` (preserve its other settings):

```toml
[mcp_servers.blender]
command = 'C:\Users\38909\Documents\github\blender_scenes\.venv\Scripts\blender-mcp.exe'
startup_timeout_sec = 30
tool_timeout_sec = 300

[mcp_servers.blender.env]
BLENDER_MCP_HOST = '127.0.0.1'
BLENDER_MCP_PORT = '9876'
```

This configuration has been provided for you to apply; the automated build does not install the add-on into your interactive Blender or edit Codex's global configuration.
Stop the bridge using its add-on control when finished.

References: [Blender Lab MCP](https://www.blender.org/lab/mcp-server/), [official source and headless CLI](https://projects.blender.org/lab/blender_mcp), and [OpenAI MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).
