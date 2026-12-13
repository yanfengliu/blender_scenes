"""An adult student in a window-lit seminar room. Dimensions in centimetres."""
from math import cos, sin, tan
from random import Random

import bpy
from mathutils import Vector
import campus_head
import campus_room
import campus_outfit
import campus_limbs
from campus_mesh import group, material, mesh, obj


def studio(scene):
    col = group('Cameras and light')
    def aim(data, at, target):
        o = obj(col, data.name, data, at)
        o.rotation_euler = (Vector(target)-Vector(at)).to_track_quat('-Z', 'Y').to_euler()
        return o

    def camera(name, at, target, lens, aspect, fstop):
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.sensor_fit = 'VERTICAL'
        data.sensor_height = 36
        data.clip_start = 1
        data.clip_end = 4500
        data.dof.use_dof = True
        data.dof.focus_distance = (Vector(target)-Vector(at)).length-6
        if name == 'Reference':
            data.dof.focus_distance = 132.4
        if name.endswith('hand') or name in ('Tailoring','Form detail'):
            data.dof.focus_distance = (Vector(target)-Vector(at)).length
        # Cycles takes the aperture diameter in metres. Geometry is in cm.
        data.dof.aperture_fstop = fstop*.014
        cam = aim(data, at, target)
        cam['aspect'] = aspect
        return cam

    camera('Reference', (0,-145,155), (0,0,155-145*tan(.215)), 2500*36/1728, 2/3, 8.4)
    scene.camera = camera('Full length', (23,-321,119), (-3,0,85), 59, 2/3, 5.6)
    camera('Portrait', (6,-165,157), (6,-6,150), 119, 4/5, 5.6)
    camera('Desk hand', (-54,-8,144), (-43,9,86), 95, 5/4, 15)
    camera('Relaxed hand', (71,57,72), (18,12,78), 99, 4/5, 16)
    camera('Tailoring', (14,-79,118), (-2.75,-10,104.9), 133, 5/4, 18)
    camera('Fitting', (55,-317,118), (-4,0,85), 59, 2/3, 6.3)
    eye,center = (16,-149,122),(-4,0,113)
    front = camera('Form detail',eye,center,(Vector(eye)-Vector(center)).length*36/80,822/1160,16)
    front.data.dof.use_dof = False
    camera('Back', (-101,294,126), (-3,0,85), 58, 2/3, 8)
    a = Random(11).uniform(-1.47,-.9)
    camera('Oblique', (298*sin(a),-298*cos(a),119), (-3,0,85), 55, 2/3, 8)

    def panel(name, at, width, height, power, tint, target):
        data = bpy.data.lights.new(name,'AREA')
        data.energy = power*10000
        data.color = tint
        data.shape = 'RECTANGLE'
        data.size, data.size_y = width,height
        aim(data, at, target)

    # A tall bank of windows to camera left, an opposite return and the
    # visible window behind the subject. Dimensions and positions are in cm.
    panel('Side window', (-147,-166,215), 102,149,94, (1,.966,.921), (0,0,121))
    panel('Wall return', (114,-147,151), 146,163,22, (.834,.92,1), (0,0,135))
    panel('North skylight', (-103,166,204), 78,125,72, (.745,.867,1), (0,0,121))
    panel('Ceiling return', (97,48,281), 184,159,15, (1,.924,.848), (0,0,91))
    scene.world = bpy.data.worlds.new('Daylight fill')
    bg = scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (.72,.818,.934,1)
    bg.inputs[1].default_value = .101
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = -.55
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .01
    scene.render.engine = 'CYCLES'
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .017
    scene.cycles.adaptive_min_samples = 24
    scene.cycles.preview_samples = 32
    scene.cycles.use_preview_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.sample_clamp_indirect = 8
    scene.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    scene.cycles.filter_width = 1.24
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            view = area.spaces.active
            view.shading.color_type = 'MATERIAL'
            if screen.name == 'Layout':
                view.shading.use_scene_lights = True
                view.shading.use_scene_world = True
                view.shading.type = 'MATERIAL'
            view.camera = scene.camera
            view.overlay.show_overlays = False
            view.clip_end = 4500
            view.region_3d.view_location = (0,0,108)
            view.region_3d.view_distance = 220
            view.region_3d.view_rotation = scene.camera.rotation_euler.to_quaternion()
            view.region_3d.view_perspective = 'CAMERA'


def afternoon(room):
    """Shape a soft beam from an off-camera side window, only in the classroom."""
    sun = bpy.data.lights.new('Afternoon sun','SUN')
    sun.angle = .114
    sun.energy = 1.35
    sun.color = (1,.86,.697)
    light = obj(room,sun.name,sun,(-235,-165,259))
    light.rotation_euler = Vector((1,.702,-.669)).to_track_quat('-Z','Y').to_euler()

    # A single shadow-only light cutter. Parametrize the panes by where
    # their edges fall on the vertical plane through the model (x = 0).
    verts,faces = [],[]
    def flag(y0,y1,z0,z1):
        i = len(verts)
        verts.extend([(-235,y-165,z+157) for y,z in ((y0,z0),(y1,z0),(y1,z1),(y0,z1))])
        faces.append((i,i+1,i+2,i+3))

    flag(-650,650,-600,-53)
    flag(-650,650,201,750)
    flag(-650,650,48,66)
    for y in (-180,-72,71,157,281):
        flag(y-9,y+9,-53,201)
    cutter = mesh(room,'Light control  |  side window',verts,faces,material('Black flags','040404'))
    cutter.display_type = 'WIRE'
    for ray in ('camera','diffuse','glossy','transmission','volume_scatter'):
        setattr(cutter,'visible_'+ray,False)


def studio_backdrop(scene):
    """Continue the distant floor into a gray sweep behind the inspection views.

    Only camera rays see the sweep. The original world illuminates the figure
    and the floor still receives shadows and reflections around the feet.
    """
    scene.world = scene.world.copy()
    scene.world.name = 'Studio  |  daylight and neutral backdrop'
    floor = scene.objects['Floor'].active_material
    for tree,is_floor in ((floor.node_tree,True),(scene.world.node_tree,False)):
        def node(kind,x,y):
            part = tree.nodes.new('ShaderNode'+kind)
            part.location = (x,y)
            return part

        wire = tree.links.new
        coord = node('TexCoord',-1190,-791)
        axis = node('SeparateXYZ',-994,-780)
        fade = node('ValToRGB',-773,-809)
        fade.label = 'Studio sweep'
        fade.color_ramp.elements[0].color = (.284,.291,.302,1)
        fade.color_ramp.elements[1].color = (.067,.079,.102,1)
        wire(coord.outputs['Window'],axis.inputs[0])
        wire(axis.outputs['Y'],fade.inputs[0])
        sweep = node('Emission' if is_floor else 'Background',-410,-799)
        wire(fade.outputs[0],sweep.inputs['Color'])
        factor = node('LightPath',-663,-1124).outputs['Is Camera Ray']
        if is_floor:
            pos = node('NewGeometry',-1231,-1145)
            distance = node('VectorMath',-1036,-1145)
            distance.operation = 'LENGTH'
            falloff = node('MapRange',-841,-1145)
            falloff.interpolation_type = 'SMOOTHSTEP'
            falloff.inputs['From Min'].default_value = 209
            falloff.inputs['From Max'].default_value = 498
            wire(pos.outputs['Position'],distance.inputs[0])
            wire(distance.outputs['Value'],falloff.inputs[0])
            mask = node('Math',-372,-1112)
            mask.operation = 'MULTIPLY'
            wire(factor,mask.inputs[0])
            wire(falloff.outputs[0],mask.inputs[1])
            factor = mask.outputs[0]
        output = tree.nodes['Material Output' if is_floor else 'World Output']
        output.location = (774,106)
        surface = output.inputs['Surface']
        mix = node('MixShader',495,58)
        wire(factor,mix.inputs[0])
        wire(surface.links[0].from_socket,mix.inputs[1])
        wire(sweep.outputs[0],mix.inputs[2])
        wire(mix.outputs[0],surface)


def detail(scene):
    """Retain some raw Cycles samples for hair, woven cloth and fine skin texture."""
    scene.view_layers[0].cycles.denoising_store_passes = True
    graph = bpy.data.node_groups.new('Retain fine detail  |  '+scene.name,'CompositorNodeTree')
    graph.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    effect = scene.compositor_effects.new('Fine detail')
    effect.node_group = graph
    effect.enable_for_preview = False
    render = graph.nodes.new('CompositorNodeRLayers')
    render.scene = scene
    mix = graph.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs[0].default_value = .085
    mix.label = 'Amount of original detail'
    output = graph.nodes.new('NodeGroupOutput')
    render.location, mix.location, output.location = (-376,15),(-86,15),(177,15)
    graph.links.new(render.outputs['Image'],mix.inputs[6])
    graph.links.new(render.outputs['Noisy Image'],mix.inputs[7])
    graph.links.new(mix.outputs[2],output.inputs[0])


def build(image):
    scene = bpy.context.scene
    scene.name = 'Campus  |  afternoon'
    scene['Subject'] = 'Akari, 21. Static portrait study from a single supplied photograph.'
    scene['Views'] = 'Inspection has Back, Oblique, Relaxed hand and Tailoring. Fitting shows the opaque form with the outer garments hidden.'
    scene['Editing'] = 'The three scenes share the same meshes. Move the root to position the whole character.'
    student = group('AKARI   /   21')
    root = obj(student, 'Akari  |  move character')
    skin = material('Peach  |  skin', 'DDA48B', .463, skin=True)
    gold = material('14k  |  gold', 'E9B663', .243, .87)
    head = campus_head.build(student, root, skin, gold, image)
    campus_head.groom(student, root, head)
    campus_limbs.legs(student,root,skin)
    tee_col,knit = campus_outfit.build(student, root, skin, gold, image)
    campus_limbs.arms(student,root,skin,tee_col,knit)
    studio(scene)
    campus_room.build()
    afternoon(bpy.data.collections['Seminar room'])
    # Share the editable character and light rig with a clear inspection scene.
    inspection = scene.copy()
    inspection.name = 'Inspection'
    inspection.use_fake_user = True
    inspection.collection.children.unlink(bpy.data.collections['Seminar room'])
    inspection.camera = inspection.objects['Back']
    studio_backdrop(inspection)
    fitting = inspection.copy()
    fitting.name = 'Fitting'
    fitting.use_fake_user = True
    fitting.camera = fitting.objects['Fitting']
    layer = fitting.view_layers[0].layer_collection.children[student.name]
    for name in (tee_col.name,'Skirt  |  separate garment','06   Shoulder bag','Pendant and chain'):
        layer.children[name].exclude = True
    for view in (scene,inspection,fitting):
        detail(view)
    bpy.context.view_layer.update()
    face = scene.objects['Head  |  orbital, nasal and lip relief']
    bpy.context.view_layer.objects.active = face
    face.select_set(True)
    face.active_shape_key_index = 1
