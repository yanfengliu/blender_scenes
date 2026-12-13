"""blender -b outputs/akari/natural/Akari.blend --python-exit-code 1 -P tools/check_campus.py"""
from functools import lru_cache
from hashlib import sha256

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SOURCE = '287d9ddf8b31a5fe1c7a8e79bc7a52718b8f2f0b03ab7ca9187ecae3efd12341'
STUDIO_VIEWS = ('Back','Oblique','Relaxed hand','Tailoring')
FITTING_VIEWS = ('Fitting','Form detail')
VIEWS = ('Full length','Reference','Portrait','Desk hand',*STUDIO_VIEWS,*FITTING_VIEWS)


def view_scene(name):
    if name in FITTING_VIEWS:
        return bpy.data.scenes['Fitting']
    return bpy.data.scenes['Inspection' if name in STUDIO_VIEWS else 'Campus  |  afternoon']


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check_furniture(room):
    """Each painted tube must have a different rubber foot touching the floor."""
    deps = bpy.context.evaluated_depsgraph_get()
    tables = [o for o in room.objects if o.name.partition('.')[0]=='Seminar desk']
    require(len(tables)==3,'Missing desks')
    for table in tables:
        targets = []
        feet = []
        for child in table.children:
            if child.name.startswith('Tubular leg'):
                path = child.data.splines[0].bezier_points
                pt = min((child.matrix_world@p.co for p in path),key=lambda p:p.z)
                targets.append(pt.xy)
            elif child.name.startswith('Glide'):
                foot = child.evaluated_get(deps)
                points = np.array([foot.matrix_world@v.co for v in foot.data.vertices])
                require(abs(points[:,2].min())<.025, f'Floating foot at {table.name}')
                feet.append(points[:,:2].mean(axis=0))
        require(len(targets)==len(feet)==4,f'Incomplete legs at {table.name}')
        dist = np.linalg.norm(np.asarray(targets)[:,None]-np.asarray(feet),axis=-1)
        nearby = dist<.05
        require(np.all(nearby.sum(axis=0)==1) and np.all(nearby.sum(axis=1)==1),
                f'Each leg needs one matching foot at {table.name}')


def vertices(ob):
    coords = np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',coords.ravel())
    transform = np.asarray(ob.matrix_world)
    return coords @ transform[:3,:3].T + transform[:3,3]


def check_stance(scene):
    """Measure the two limbs in their own boot frames, independent of the camera."""
    deps = bpy.context.evaluated_depsgraph_get()
    bends = []
    stance = []
    for suffix in ('','.001'):
        boot = scene.objects['Ankle boot'+suffix]
        p = vertices(scene.objects['Leg'+suffix])
        frame = np.asarray(boot.matrix_world)
        xy = (p[:,:2]-frame[:2,3]) @ frame[:2,:2]
        ankle,knee,thigh = [xy[abs(p[:,2]-h)<.39] for h in (22,50.7,75)]
        require(min(map(len,(ankle,knee,thigh)))>8, f'Missing leg sections at {boot.name}')
        a,k,t = (ring.mean(axis=0) for ring in (ankle,knee,thigh))
        bends.append(a[1]+(t[1]-a[1])*(50.7-22)/(75-22)-k[1])
        stance.append(frame[1,3])
        require(np.linalg.norm(a)<.65, f'Off-center ankle at {boot.name}')
        require(abs(k[0]-a[0])<2.5 and abs(k[0]-t[0])<2.5 and k[1]<min(a[1],t[1]),
                f'Knee bends sideways or backwards at {boot.name}')
        patella = knee[knee[:,1].argmin()]-k
        require(abs(patella[0])<.65, f'Kneecap points away from {boot.name}')
        for part in ('Leather sole','Heel cap'):
            sole = scene.objects[part+suffix]
            require(sole.parent==boot and abs(vertices(sole.evaluated_get(deps))[:,2].min())<.025,
                    f'Unplanted {part} at {boot.name}')
    require(12<stance[1]-stance[0]<23 and 1<bends[0]<4 and 3<bends[1]-bends[0]<7,
            'Check the planted leg and the more relaxed knee behind it')


def check_profile(name, surface):
    """Measure the rendered silhouette on either side of the leaning torso."""
    levels = np.arange(113.,127.01,.25)
    for side in (-1,1):
        # The outermost point moves across the surface as it rounds the
        # rib cage. Follow it rather than measuring a single vertical line.
        profile = []
        for h in levels:
            row = []
            for r in side*np.arange(4,10,.25):
                hit = surface.ray_cast(Vector((r-2.27,-40,h-.162*r)),Vector((0,1,0)))[0]
                require(hit is not None, f'Gap in the front of {name} at {h} cm')
                row.append(-hit.y)
            profile.append(max(row))
        d = np.asarray(profile)
        i = d.argmax()
        require(118<levels[i]<121 and 18<d[i]<20, f'Excessive or misplaced projection on {name}')
        # A small pointed bump can satisfy the depth and width limits.
        # Compare every sample near the crest with a 2 cm chord, and
        # check that the lower arc turns more quickly than the upper one.
        excess = d[4:-4]-.5*(d[:-8]+d[8:])
        near = abs(levels[4:-4]-levels[i])<1.75
        require(abs(excess[near]).max()<.245 and .35<d[i]-d[i+12]<1.15
                and .31<d[i+12]-d[i-12]<1.4, f'Pointed or stiff side contour on {name}')


def check_torso(scene):
    # Measure sections perpendicular to this pose's lean. An unduly narrow
    # front and a sharp break in the knit passed simple mesh contact checks.
    for name,levels in (('Body  |  neck to thighs',(120,122,124)),('T-shirt  |  jersey body',(116,118,120))):
        p = vertices(scene.objects[name])
        x,y,z = p.T
        height = z+.162*(x+2.27)
        for level in levels:
            row = p[(abs(height-level)<.35)&(y<0)]
            sides = (row[row[:,0]<-2.27],row[row[:,0]>-2.27])
            require(min(map(len,sides))>2, f'Missing front panel on {name}')
            left,right = (q[q[:,1].argmin()] for q in sides)
            require(10.5<right[0]-left[0]<16 and abs(left[1]-right[1])<1.3,
                    f'Pinched or uneven front contour on {name} at {level} cm')
            if name=='Body  |  neck to thighs':
                # The front peaks can stay fixed even if the center is cut
                # too deeply. Compare the center with its immediate flanks.
                radius = abs(row[:,0]-.5*(left[0]+right[0]))
                middle = row[radius<1.25,1]
                nearby = row[abs(radius-1.5)<.3,1]
                require(len(middle) and len(nearby) and 1.2<middle.max()-np.median(nearby)<2.65,
                        f'Unnatural center depth at {level} cm')
        if name=='T-shirt  |  jersey body':
            # The front of the shirt should span the rounded lower contour.
            join = y[(abs(height-114)<.35)&(abs(x+2.27)<.6)&(y<0)]
            require(len(join)>2 and -16<join.min()<-14, 'Abrupt step in the lower jersey')
            mesh = scene.objects[name].data
            faces = [tuple(f.vertices) for f in mesh.polygons]
            cloth = BVHTree.FromPolygons(p,faces)
            for i,j in cloth.overlap(cloth):
                if i<j:
                    require(not set(faces[i]).isdisjoint(faces[j]), 'Crossed jersey panels')


def check_solid(ob, surface):
    """Look for stray vertices, disconnected islands and self-crossings."""
    mesh = bmesh.new()
    try:
        mesh.from_mesh(ob.data)
        require(all(v.is_manifold for v in mesh.verts) and all(e.is_contiguous for e in mesh.edges)
                and mesh.calc_volume(signed=True)>0, f'Open or inverted surface on {ob.name}')
        mesh.verts.ensure_lookup_table()
        seen = {mesh.verts[0]}
        todo = list(seen)
        while todo:
            v = todo.pop()
            for edge in v.link_edges:
                u = edge.other_vert(v)
                if u not in seen:
                    todo.append(u)
                    seen.add(u)
        require(len(seen)==len(mesh.verts), f'Disconnected surface on {ob.name}')
        mesh.faces.ensure_lookup_table()
        for i,j in surface.overlap(surface):
            if i<j:
                require(not set(mesh.faces[i].verts).isdisjoint(mesh.faces[j].verts),
                        f'Self-intersection on {ob.name}')
    finally:
        mesh.free()


def check_hand(ob, points, skin, desk, suffix, geometry, camera):
    """Require one closed surface from the arm through each of five digits."""
    check_solid(ob,skin)
    frame = np.asarray(camera.matrix_world.inverted())
    tips = {}
    for name in ('Index','Middle','Ring','Little','Thumb'):
        group = ob.vertex_groups.get(name)
        require(group is not None, f'Missing {name} selection on {ob.name}')
        ids = {v.index for v in ob.data.vertices if any(
            g.group==group.index and g.weight>.9 for g in v.groups)}
        require(len(ids)>100, f'No pad on {name} of {ob.name}')
        _,plate = geometry(name+' nail'+suffix)
        for xyz in plate:
            _,_,i,d = skin.find_nearest(xyz)
            require(d<.08 and ids.issuperset(ob.data.polygons[i].vertices),
                    f'Nail lifted or on wrong finger at {name} of {ob.name}')
        pad = points[list(ids)]
        tips[name] = pad[:,2].min()
        in_frame(camera,pad,frame)
        if desk is not None and name in ('Index','Middle','Ring'):
            low = Vector(pad[pad[:,2].argmin()])
            pt,n,_,_ = desk.ray_cast(low+Vector((0,0,5)),Vector((0,0,-1)))
            require(pt is not None and n.z>.99 and abs(low.z-pt.z)<.03,
                    f'{name} pad lost contact with the desk')
    if desk is None:
        require(tips['Middle'] < tips['Index'] < tips['Ring'] < tips['Little']
                and 2 < tips['Little']-tips['Middle'] < 5, 'Check relaxed finger curl')


def check_hips(scene, surface, points, geometry):
    """A short, flat front curves back into the inseam below the hip joint."""
    def depth(x,z):
        pt = surface.ray_cast(Vector((x,-40,z)),Vector((0,1,0)))[0]
        require(pt is not None, 'Gap between the waist and thighs')
        return -pt.y

    # Sample in the frame of the two upper thighs in this pose. The earlier
    # high split passed the manifold test but left a deep notch at the front.
    mid = -5.73
    for z in (85.5,87,89,91):
        center = depth(mid,z)
        sides = [depth(mid+dx,z) for dx in (-2,2)]
        require(8 < center < 10.6 and max(sides)-center < .65,
                f'The front divides too high at {z} cm')
    require(1 < depth(mid,93)-depth(mid,85.5) < 2.6,'Missing lower abdominal taper')
    ob = scene.objects['Body  |  neck to thighs']
    for name in ('Leg','Leg.001'):
        intersections = surface.overlap(geometry(name)[0])
        # The closed leg joins the form through the cap of its bound edge.
        require(intersections, f'Missing connection to {name}')
        faces = ob.data.polygons
        contact = points[[v for i in {hit[0] for hit in intersections} for v in faces[i].vertices]]
        require(np.all(abs(contact[:,2]-81.95)<.6), f'{name} breaks through the fitting surface')
    # The crotch can have a plausible silhouette but still pinch where
    # the two sides meet. Limit abrupt normal changes on both approaches.
    normals = np.empty_like(points,dtype='f')
    edges = np.empty((len(ob.data.edges),2),'i')
    ob.data.vertices.foreach_get('normal',normals.ravel())
    ob.data.edges.foreach_get('vertices',edges.ravel())
    x,y,z = points[edges].mean(axis=1).T
    for side in (-1,1):
        select = (abs(x-mid)<3.9)&(y*side>4)&(z>83.25)&(z<90)
        a,b = edges[select].T
        require(len(a)>500 and (normals[a]*normals[b]).sum(axis=1).min()>np.cos(np.radians(23)),
                'Pinched inseam near the thigh join')
    seams = [child for child in ob.children if child.name.startswith('Bound leg edge')]
    require(len(seams)==2 and all(s.type=='CURVE' and s.data.bevel_depth>0 and
            len(s.data.splines)>150 for s in seams), 'Missing stitching at the fitting hems')


def check_fit(scene):
    """Check actual surfaces after subdivision and thickness, in world space."""
    deps = bpy.context.evaluated_depsgraph_get()

    @lru_cache(None)
    def geometry(name):
        ob = scene.objects[name].evaluated_get(deps)
        points = vertices(ob)
        faces = [tuple(f.vertices) for f in ob.data.polygons]
        require(len(points) and faces, f'Missing surface on {name}')
        return BVHTree.FromPolygons(points,faces),points

    form = 'Body  |  neck to thighs'
    arms = ('Right arm and hand','Left arm and hand')
    for name in (form,'T-shirt  |  jersey body'):
        check_profile(name,geometry(name)[0])
    check_solid(scene.objects[form],geometry(form)[0])
    check_hips(scene,*geometry(form),geometry)
    for fixed,others in ((form,('T-shirt  |  jersey body','Mitered V-neck','Faced waistband','Thirty knife pleats')),
                         (form,arms),('T-shirt  |  jersey body',arms),
                         ('Shoulder  |  fitted cap',('Short sleeve',)),
                         ('Shoulder  |  fitted cap.001',('Short sleeve.001',)),
                         ('Faced waistband',('Thirty knife pleats','T-shirt  |  jersey body')),
                         ('Strap',('T-shirt  |  jersey body','Short sleeve','Shoulder seam')),
                         ('Leg',('Leg.001',)),
                         ('Gusset',('Right arm and hand','Thirty knife pleats','Faced waistband')),
                         ('Thirty knife pleats',('Left arm and hand','Leg','Leg.001'))):
        for other in others:
            require(not geometry(fixed)[0].overlap(geometry(other)[0]),f'{fixed} intersects {other}')

    desk,_ = geometry('Maple top')
    _,hand = geometry('Right arm and hand')
    low = Vector(hand[hand[:,2].argmin()])
    point,normal,_,_ = desk.ray_cast(low+Vector((0,0,5)),Vector((0,0,-1)))
    require(point is not None and normal.z>.99 and abs(low.z-point.z)<.015,
            'The fingertips should meet the flat surface of the desk')
    for name,suffix in (('Right arm and hand',''),('Left arm and hand','.001')):
        surface,xyz = geometry(name)
        cam = scene.objects['Relaxed hand' if suffix else 'Desk hand']
        check_hand(scene.objects[name],xyz,surface,None if suffix else desk,suffix,geometry,cam)
    geometry.cache_clear()


def check_expression(student):
    """Measure movement at independent landmarks after the file is reopened."""
    objects = student.all_objects
    face = objects['Head  |  orbital, nasal and lip relief']
    source = face.data.shape_keys
    required = {'Smile','Soft gaze','Brow lift'}
    require(source and source.use_relative and required.issubset(source.key_blocks.keys()),
            'Missing facial controls')

    def coordinates(block):
        p = np.empty((len(block.data),3),'f')
        block.data.foreach_get('co',p.ravel())
        return p

    base = coordinates(source.reference_key)
    x,y,z = (base+np.asarray(face.location)).T
    deltas = {}
    for name in required:
        key = source.key_blocks[name]
        require(not key.mute and key.relative_key==source.reference_key and key.slider_min<0<key.slider_max,
                f'Inactive facial control {name}')
        deltas[name] = coordinates(key)-base

    def move(name,at,h):
        region = (y<-5)&(abs(x-at)<.16)&(abs(z-h)<.16)
        require(region.any(), f'Missing face region at {at}, {h}')
        return deltas[name][region].mean(axis=0)

    corners = []
    for s in (-1,1):
        corner = move('Smile',s*2.65,-6.48)
        cheek = move('Smile',s*3.72,-2.8)
        corners.append(corner[2])
        require(.15<s*corner[0]<.4 and .22<corner[2]<.55 and cheek[1]<-.1 and .15<cheek[2]<.4
                and move('Smile',s*3.4,-.47)[2]>.07, 'Smile should lift the mouth, cheeks and lower lids')
        require(move('Brow lift',s*2.9,2)[2]>.12 and move('Soft gaze',s*3.4,.52)[2]<-.06
                and move('Soft gaze',s*3.4,-.47)[2]>.01, 'Missing brow or eyelid motion')
    require(.04<abs(corners[0]-corners[1])<.2, 'Check smile asymmetry')

    # A visible brow or lash can still float when a slider changes. Check
    # real deformation and the native link back to the matching face key.
    for feature,motion in (('Brow hair','Brow lift'),('Upper lashes','Soft gaze'),('Lower lashes','Soft gaze')):
        for suffix in ('','.001'):
            ob = objects[feature+suffix]
            keys = ob.data.shape_keys
            require(ob.parent==face.parent and keys and keys.animation_data and motion in keys.key_blocks
                    and 'Smile' in keys.key_blocks, f'Missing expression on {ob.name}')
            for key in list(keys.key_blocks)[1:]:
                path = key.path_from_id('value')
                curve = keys.animation_data.drivers.find(path)
                require(curve and curve.is_valid and not curve.mute and not key.mute
                        and curve.driver.type=='SUM' and len(curve.driver.variables)==1,
                        f'Missing expression driver on {ob.name} {key.name}')
                variable = curve.driver.variables[0]
                target = variable.targets[0]
                master = source.key_blocks[key.name]
                require(variable.type=='SINGLE_PROP' and target.id==source
                        and target.data_path==master.path_from_id('value') and abs(key.value-master.value)<1e-5,
                        f'Unlinked {ob.name} {key.name}')
                if key.name==motion:
                    require(max(abs(p.co.z-q.co.z) for p,q in zip(key.data,keys.reference_key.data))>.015,
                            f'Stationary {ob.name}')


def check_surface(student):
    # The shoulder locks should fall past the collar and end at staggered
    # heights. A dense blunt cut passed the old total-strand check.
    groups = ('Feathered temples','Feathered temples.001','Temple wisps','Temple wisps.001','Back layers')
    for name in groups:
        ob = student.all_objects.get(name)
        require(ob and ob.type=='CURVES' and len(ob.data.curves)>150, f'Missing hair group {name}')
        data = ob.data
        offsets = np.empty(len(data.curves)+1,'i')
        data.curve_offset_data.foreach_get('value',offsets)
        ends = offsets[1:]-1
        coords = np.empty((len(data.position_data),3),'f')
        data.position_data.foreach_get('vector',coords.ravel())
        low,high = np.percentile(coords[ends,2],[10,90])
        if name.startswith('Temple wisps'):
            frame = np.asarray(student.all_objects['Head tilt'].matrix_world.inverted() @ ob.matrix_world)
            x,y,z = (coords @ frame[:3,:3].T + frame[:3,3]).T
            require(not ((abs(abs(x)-3.27)<1.16)&(abs(z)<.38)&(y<-7.41)).any(),
                    f'{name} crosses an eye')
            require(126<low<high<146 and high-low>4 and np.median(coords[ends,1])<-9,
                    f'Check short locks in front of the shoulder on {name}')
        else:
            require(high<134 and high-low>5 and np.median(coords[ends,1])>3,
                    f'{name} ends abruptly at the collar')
            if name=='Back layers':
                require(high-low>10 and low<111 and len(ends)>8000,'Check staggered hair down the back')
        radii = np.empty(len(coords),'f')
        data.attributes['radius'].data.foreach_get('value',radii)
        require(np.all((radii[ends]>0)&(radii[ends]<.1*radii[offsets[:-1]])),
                f'Untapered tips on {ob.name}')

    face = student.all_objects['Head  |  orbital, nasal and lip relief']
    tree = face.active_material.node_tree
    for name in ('Coat Weight','Roughness','Subsurface Weight'):
        values = np.empty(len(face.data.vertices),'f')
        face.data.attributes[name].data.foreach_get('value',values)
        socket = tree.nodes['Principled BSDF'].inputs[name]
        require(socket.is_linked and socket.links[0].from_node.attribute_name==name and
                np.isfinite(values).all() and np.ptp(values)>.1, f'Flat {name} on face')
    coat = np.empty(len(face.data.vertices),'f')
    face.data.attributes['Coat Weight'].data.foreach_get('value',coat)
    pts = np.empty((len(coat),3),'f')
    face.data.vertices.foreach_get('co',pts.ravel())
    pts += np.array(face.location)
    for x in (-3.27,3.27):
        eye = (abs(pts[:,0]-x)<1.3)&(abs(pts[:,2])<.6)&(pts[:,1]<-5)
        require(np.count_nonzero(coat[eye]>.18)>50,'Missing wet surface over eye')


def in_frame(cam,xyz,frame):
    q = xyz @ frame[:3,:3].T + frame[:3,3]
    size = cam.data.sensor_height/cam.data.lens
    ndc = q[:,:2]/(-q[:,2,None]*size*np.array([cam['aspect'],1]))
    require(np.all(q[:,2] < -cam.data.clip_start) and np.max(abs(ndc)) < .499,
            f'Clipped subject in {cam.name}')


def upstream(socket,kind,channel=None):
    require(socket.is_linked, f'Disconnected {socket.name} on {socket.node.name}')
    link = socket.links[0]
    require(link.from_node.type==kind and (channel is None or link.from_socket.name==channel),
            f'Wrong {kind} input at {socket.node.name}')
    return link.from_node


def opaque(material):
    nodes = material.node_tree.nodes
    output = next(n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    inputs = upstream(output.inputs['Surface'],'BSDF_PRINCIPLED').inputs
    for key,value in (('Alpha',1),('Transmission Weight',0)):
        require(not inputs[key].is_linked and inputs[key].default_value==value, f'Translucent {material.name}')
    return inputs


def check_lighting(campus,studio,fitting):
    """Trace the actual sun direction through a pane and both frame bars."""
    sun = campus.objects['Afternoon sun']
    shade = campus.objects['Light control  |  side window']
    require(sun.data.type=='SUN' and sun.data.use_shadow and not sun.hide_render and
            sun.data.energy>0 and .05<sun.data.angle<.2,'Missing soft sunlight')
    require(shade.visible_shadow and not shade.hide_render and not shade.visible_camera,
            'Window frame must cast shadows off camera')
    mask = BVHTree.FromPolygons(vertices(shade),[tuple(f.vertices) for f in shade.data.polygons])
    direction = sun.matrix_world.to_quaternion() @ Vector((0,0,1))
    for y,z,blocked in ((0,150,False),(0,57,True),(71,130,True)):
        hit = mask.ray_cast(Vector((0,y,z)),direction)[0]
        require((hit is not None)==blocked,'Side window shadows miss their targets')
    key,fill = (campus.objects[name] for name in ('Side window','Wall return'))
    require(key.data.energy>2*fill.data.energy>0,'Flat window lighting')
    for scene in (campus,studio,fitting):
        visible = scene.view_layers[0].objects
        for ob in (key,fill,campus.objects['North skylight'],campus.objects['Ceiling return']):
            require(visible.get(ob.name)==ob and not ob.hide_render and ob.data.type=='AREA' and
                    ob.data.shape=='RECTANGLE' and ob.data.energy>0,f'Inactive {ob.name} in {scene.name}')
        for ob in (sun,shade):
            require((ob.name in visible)==(scene==campus),f'Incorrect {ob.name} in {scene.name}')
    require(campus.world!=studio.world==fitting.world,'Unshared studio backdrop')
    output = studio.world.node_tree.nodes['World Output']
    sweep = upstream(output.inputs['Surface'],'MIX_SHADER')
    upstream(sweep.inputs[0],'LIGHT_PATH','Is Camera Ray')
    upstream(sweep.inputs[1],'BACKGROUND')
    upstream(upstream(sweep.inputs[2],'BACKGROUND').inputs['Color'],'VALTORGB')


def check_finishes(scene):
    """Follow the surface links on the actual figure, accessories and furniture."""
    def variation(socket):
        ramp = upstream(socket,'MAP_RANGE')
        require(ramp.inputs['To Max'].default_value>ramp.inputs['To Min'].default_value,
                f'Flat {socket.name} on {socket.node.id_data.name}')
        upstream(ramp.inputs[0],'TEX_NOISE')

    def occlusion(inputs):
        mix = upstream(inputs['Base Color'],'MIX_RGB')
        contact = upstream(mix.inputs[2],'AMBIENT_OCCLUSION')
        require(mix.blend_type=='MULTIPLY' and 0<mix.inputs[0].default_value<1 and
                0<contact.inputs['Distance'].default_value<12,'Missing local contact shadows')

    def grain(inputs,feature):
        bump = upstream(inputs['Normal'],'BUMP')
        edge = upstream(bump.inputs['Height'],'MAP_RANGE')
        pattern = upstream(edge.inputs[0],'TEX_VORONOI','Distance')
        require(pattern.feature==feature and bump.inputs['Distance'].default_value>0,
                f'Missing {feature} relief')
        fine = upstream(bump.inputs['Normal'],'BUMP')
        upstream(fine.inputs['Height'],'TEX_NOISE')
        return bump,fine

    objects = scene.objects
    face = objects['Head  |  orbital, nasal and lip relief'].active_material
    neck = objects['Body  |  neck to thighs'].material_slots['Warm skin  |  throat and collarbones'].material
    for mat in (face,neck,*(objects[name].active_material for name in
                          ('Left arm and hand','Right arm and hand','Leg','Leg.001'))):
        inputs = opaque(mat)
        occlusion(inputs)
        variation(inputs['Specular IOR Level'])
        for bump in grain(inputs,'F1'):
            strength = bump.inputs['Strength']
            if mat in (face,neck):
                control = upstream(strength,'MATH')
                mask = upstream(control.inputs[0],'MAP_RANGE')
                require(control.operation=='MULTIPLY' and mask.inputs['To Max'].default_value==0 and
                        upstream(mask.inputs[0],'ATTRIBUTE').attribute_name=='Coat Weight',
                        'Missing wet surface mask')
                strength = control.inputs[1]
            require(strength.default_value>0 and bump.inputs['Distance'].default_value>0,
                    f'Flat skin on {mat.name}')
    for name in ('Boot upper','Boot upper.001','Strap','Maple top'):
        inputs = opaque(objects[name].active_material)
        variation(inputs['Roughness'])
        require(inputs['Coat Weight'].default_value>0,f'Missing finish on {name}')
        if name=='Maple top':
            occlusion(inputs)
            upstream(upstream(inputs['Normal'],'BUMP').inputs['Height'],'TEX_NOISE')
        else:
            grain(inputs,'DISTANCE_TO_EDGE')
    for slot in objects['Body  |  neck to thighs'].material_slots:
        if slot.material!=neck:
            variation(opaque(slot.material)['Roughness'])


def check_form(scene):
    for name in ('Body  |  neck to thighs','Shoulder  |  fitted cap','Shoulder  |  fitted cap.001'):
        obj = scene.objects[name]
        data = obj.data
        indices = np.empty(len(data.polygons),'i')
        data.polygons.foreach_get('material_index',indices)
        slots = [s.material for s in obj.material_slots]
        for i in np.unique(indices):
            opaque(slots[i])
        if name.startswith('Body'):
            # All faces below the scoop belong to the opaque fitting form.
            corners = np.empty(len(data.loops),'i')
            starts = np.empty(len(data.polygons),'i')
            data.loops.foreach_get('vertex_index',corners)
            data.polygons.foreach_get('loop_start',starts)
            z = np.minimum.reduceat(vertices(obj)[corners,2],starts)
            indices = indices[z<124]
        used = {slots[i].name for i in np.unique(indices)}
        expected = {'Form  |  slate blue','Form  |  binding'}
        if name.startswith('Body'):
            expected.add('Form  |  side panels')
        require(used==expected, f'Wrong fitting surface on {name}')


def check_textiles(scene):
    """Trace the packed yarn data to the rendered material on each major panel."""
    maps = {}
    for name,weave,seams in (
            ('T-shirt  |  jersey body','Cotton  |  jersey',()),
            ('Mitered V-neck','Cotton  |  double rib',('Neck topstitch','Miter stitch')),
            ('Short sleeve','Cotton  |  jersey',('Coverstitch',)*2),
            ('Short sleeve.001','Cotton  |  jersey',('Coverstitch',)*2),
            ('Faced waistband','Serge  |  two over two',('Waistband topstitch',)*2),
            ('Thirty knife pleats','Serge  |  two over two',('Hem topstitch',))):
        ob = scene.objects[name]
        uv = ob.data.uv_layers.active
        require(uv and uv.active_render and uv.name=='Tailoring', f'Missing UVs on {name}')
        coords = np.empty((len(uv.uv),2),'f')
        uv.uv.foreach_get('vector',coords.ravel())
        require(np.isfinite(coords).all() and np.all(np.ptp(coords,axis=0)>(9,.4)),f'Collapsed UVs on {name}')
        nap = [c for c in ob.children if c.type=='CURVES' and c.name.startswith('Fine nap')]
        require(len(nap)==1 and len(nap[0].data.curves)>500, f'Missing nap on {name}')
        lines = [c.name.partition('.')[0] for c in ob.children if c.type=='CURVE' and
                 c.data.bevel_depth>0 and len(c.data.splines)>(6 if c.name=='Miter stitch' else 100)]
        require(sorted(lines)==sorted(seams),f'Missing stitching on {name}')
        inputs = opaque(ob.active_material)
        bump = upstream(inputs['Normal'],'BUMP')
        require(bump.inputs['Distance'].default_value>0 and bump.inputs['Strength'].default_value>0,
                f'Flat weave on {name}')
        dye = upstream(inputs['Base Color'],'MIX_RGB')
        shadow = upstream(dye.inputs[2],'MATH')
        split = upstream(inputs['Roughness'],'SEPARATE_COLOR','Blue')
        require(upstream(bump.inputs['Height'],'SEPARATE_COLOR','Green')==split and
                upstream(shadow.inputs[0],'SEPARATE_COLOR','Red')==split, f'Mismatched weave on {name}')
        tex = upstream(split.inputs[0],'TEX_IMAGE')
        upstream(tex.inputs['Vector'],'TEX_COORD','UV')
        tile = tex.image
        require(tile and tile.name==weave and tile.packed_file and tile.colorspace_settings.name=='Non-Color',
                f'Missing packed weave on {name}')
        if weave not in maps:
            pixels = np.empty(len(tile.pixels),'f')
            tile.pixels.foreach_get(pixels)
            require(len(pixels)>100000 and np.all(np.ptp(pixels.reshape(-1,4)[:,:3],axis=0)>.2),
                    f'Empty yarn data on {name}')
            maps[weave] = sha256(tile.packed_file.data).digest()
    require(len(set(maps.values()))==3, 'The rib, jersey and serge must use distinct yarn patterns')


def check_layers(student, campus, studio, fitting):
    """The Fitting view must hide the outer layers and keep the shared figure intact."""
    visible = fitting.view_layers[0].objects
    excluded = ('T-shirt  |  separate garment','Skirt  |  separate garment',
                '06   Shoulder bag','Pendant and chain')
    for name,panels in ((excluded[0],('T-shirt  |  jersey body','Mitered V-neck','Short sleeve',
                                     'Short sleeve.001','Sleeve cap','Sleeve cap.001',
                                     'Shoulder seam','Shoulder seam.001')),
                        (excluded[1],('Faced waistband','Thirty knife pleats')),
                        (excluded[2],('Structured shoulder bag','Strap')),
                        (excluded[3],('Gold flower pendant','Fine chain'))):
        layer = student.children[name]
        require(not layer.hide_render, f'Disabled collection {name}')
        for panel in panels:
            ob = student.all_objects[panel]
            for part in (ob,*ob.children_recursive):
                require(part.name in layer.all_objects, f'{part.name} outside {name}')
    for name in excluded:
        pieces = student.children[name].all_objects
        require(len(pieces)>0 and all(o.name not in visible for o in pieces),f'Visible {name} in Fitting')
    for scene in (campus,studio,fitting):
        objects = scene.view_layers[0].objects
        require(student == scene.collection.children[student.name], f'Unshared figure in {scene.name}')
        for name in ('Body  |  neck to thighs','Shoulder  |  fitted cap','Shoulder  |  fitted cap.001',
                     'Leg','Leg.001','Right arm and hand','Left arm and hand'):
            require(objects.get(name)==student.all_objects[name],f'Missing {name} in {scene.name}')
        if scene!=fitting:
            for name in excluded:
                require(all(o.name in objects for o in student.children[name].all_objects),
                        f'Missing part of {name} in {scene.name}')
    layers = [student.children[name] for name in ('03   Body  |  fitting form',*excluded[:2])]
    meshes = [{o.data for o in layer.all_objects if o.type=='MESH'} for layer in layers]
    require(all(meshes) and len(set.union(*meshes))==sum(map(len,meshes)), 'Shared garment or body mesh')


def verify():
    campus = bpy.data.scenes['Campus  |  afternoon']
    studio = bpy.data.scenes['Inspection']
    fitting = bpy.data.scenes['Fitting']
    require(campus.camera.name == 'Full length' and studio.camera.name == 'Back'
            and fitting.camera.name == 'Fitting','Wrong opening cameras')
    for scene in (studio,fitting):
        require('Seminar room' in campus.collection.children and 'Seminar room' not in scene.collection.children,
                'The inspection cameras need a clear line of sight')
        require(campus.cycles.device == scene.cycles.device and campus.cycles.samples == scene.cycles.samples,
                'The scenes should share device and sample count')
    for view in VIEWS:
        cam = view_scene(view).objects[view]
        require(cam.type == 'CAMERA' and cam.data.sensor_fit == 'VERTICAL', view)
    room = campus.collection.children['Seminar room']
    for name in ('Weekly notes','Maple top','Back rest','Sill','Bottle','Maple branches'):
        require(len(room.all_objects[name].data.polygons) > 0, name)
    check_furniture(room)
    check_lighting(campus,studio,fitting)
    check_finishes(campus)
    student = campus.collection.children['AKARI   /   21']
    check_layers(student,campus,studio,fitting)
    check_form(campus)
    face = student.all_objects['Head  |  orbital, nasal and lip relief']
    require(len(face.data.vertices) > 100000 and face.data.uv_layers.active, 'Incomplete head')
    tex = next(n.image for n in face.active_material.node_tree.nodes if n.type == 'TEX_IMAGE')
    require(tex.packed_file and sha256(tex.packed_file.data).hexdigest() == SOURCE,
            'The original face texture must survive a save and reopen')
    for part in ('T-shirt  |  jersey body','Thirty knife pleats','Strap','Gold flower pendant','Gusset',
                 'Body  |  neck to thighs','Right arm and hand','Left arm and hand'):
        require(part in student.all_objects and not student.all_objects[part].hide_render, part)
    for name in ('Ankle boot','Leg','Gold earring','Short sleeve','Heel cap'):
        require(sum(o.name.partition('.')[0] == name for o in student.all_objects)==2,
                f'Expected a pair of {name} objects')
    hair_count = 0
    points = []
    attached = set(student.all_objects['Akari  |  move character'].children_recursive)
    for o in student.all_objects:
        if o.type == 'EMPTY':
            continue
        require(o in attached,
                f'Detached part {o.name}')
        require(o.active_material and not o.hide_render, f'Invisible or unshaded part {o.name}')
        if o.type == 'CURVES':
            if o.name in student.children['02   Hair  |  center part and loose fringe'].all_objects:
                hair_count += len(o.data.curves)
            data, key = o.data.position_data, 'vector'
        elif o.type == 'MESH':
            data, key = o.data.vertices, 'co'
            require(len(o.data.polygons), o.name)
        else:
            require(o.type == 'CURVE' and len(o.data.splines), o.name)
            continue
        p = np.empty((len(data),3),dtype='f')
        data.foreach_get(key,p.ravel())
        m = np.asarray(o.matrix_world,dtype='f')
        require(len(p) and np.isfinite(p).all() and np.isfinite(m).all(), o.name)
        points.append(p @ m[:3,:3].T + m[:3,3])
    require(hair_count > 30000, 'Incomplete hair')
    check_expression(student)
    check_surface(student)
    check_textiles(campus)
    check_stance(campus)
    check_torso(campus)
    check_fit(campus)
    xyz = np.concatenate(points)
    require(abs(xyz[:,2].min()) < .1 and 162 < xyz[:,2].max() < 176, 'Feet or height out of range')
    # Test actual mesh vertices and strand points in the native camera frame.
    # This checks framing, not silhouettes, occlusion, or photographic likeness.
    for name in ('Full length','Back','Oblique','Fitting'):
        cam = bpy.data.objects[name]
        m = np.asarray(cam.matrix_world.inverted(),dtype='f')
        in_frame(cam,xyz,m)
    print(f'Checked reopened scene with {len(student.all_objects)} character objects and {hair_count} strands')


if __name__ == '__main__':
    verify()
