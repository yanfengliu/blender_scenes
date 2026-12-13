"""Run in a fresh background Blender using the command in the README."""
import argparse
import hashlib
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from check_campus import SOURCE, VIEWS, verify, view_scene


def device(scene):
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for backend in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue
        prefs.refresh_devices()
        if any(d.type == backend for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == backend
            scene.cycles.device = 'GPU'
            print('Rendering with', backend, flush=True)
            return
    scene.cycles.device = 'CPU'
    print('No compatible GPU found. Using the CPU.', flush=True)


def select(scene, view, height, output):
    cam = scene.objects[view]
    scene.camera = cam
    scene.render.resolution_x = round(height*cam['aspect'])
    scene.render.resolution_y = height
    name = view.lower().replace(' ','-')
    scene.render.filepath = str(output/(name+'.png'))


def run(args):
    if not bpy.app.background or bpy.data.filepath:
        raise ValueError('Start in a fresh background Blender instance')
    output = (ROOT/args.output_dir).resolve()
    if args.size < 32 or args.samples < 1:
        raise ValueError('Use a positive sample count and at least 32 pixels')
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f'Use a fresh folder to protect existing edits: {output}')
    source = (ROOT/args.reference).resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('The facial UV map requires the original campus reference')
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sys.path.insert(0, str(ROOT/'scenes'))
    import campus
    image = bpy.data.images.load(str(source))
    image.name = 'Campus reference'
    image.pack()
    campus.build(image)
    scene = bpy.context.scene
    device(scene)
    backend = scene.cycles.device
    for s in bpy.data.scenes:
        s.cycles.device = backend
        s.cycles.samples = args.samples
        select(s, s.camera.name, args.size, output)
    blend = output/'Akari.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    verify()
    for s in bpy.data.scenes:
        if s.cycles.device != backend or s.cycles.samples != args.samples:
            raise RuntimeError(f'Render settings changed on reopen in {s.name}')
    for view in args.views:
        scene = view_scene(view)
        bpy.context.window.scene = scene
        select(scene, view, args.size, output)
        print('Rendering', view, flush=True)
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=Path('outputs/akari/natural'))
    parser.add_argument('--reference', type=Path, default=Path('outputs/akari/references/campus.png'))
    parser.add_argument('--size', type=int, default=1920)
    parser.add_argument('--samples', type=int, default=88)
    parser.add_argument('--views', nargs='*', choices=VIEWS, default=VIEWS)
    run(parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
