"""Geometry and material helpers for the campus portrait. Scene units are cm."""
from math import cos, pi, sin, tau

import bpy
import numpy as np
from mathutils import Vector


def rgb(code):
    c = [int(code[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4 for v in c) + (1,)


def material(name, code, rough=.48, metal=0, *, grain=0, sheen=0, skin=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(code)
    n, link = m.node_tree.nodes, m.node_tree.links.new
    p = n['Principled BSDF'].inputs
    p['Base Color'].default_value = m.diffuse_color
    p['Roughness'].default_value = rough
    p['Metallic'].default_value = metal
    p['Specular IOR Level'].default_value = .28
    p['Sheen Weight'].default_value = sheen
    if skin:
        p['Subsurface Weight'].default_value = .36
        p['Subsurface Scale'].default_value = .193
        p['Subsurface Radius'].default_value = (1,.435,.233)
        p['IOR'].default_value = 1.42
        p['Specular IOR Level'].default_value = .43
        # Break up uniform skin tone on larger forms without painting on light.
        co = n.new('ShaderNodeTexCoord')
        tint = n.new('ShaderNodeTexNoise')
        ramp = n.new('ShaderNodeValToRGB')
        co.location, tint.location, ramp.location = (-993,537),(-752,537),(-533,537)
        tint.inputs['Scale'].default_value = .39
        tint.inputs['Detail'].default_value = 4.5
        tint.inputs['Roughness'].default_value = .665
        ramp.color_ramp.elements[0].color = tuple(c*s for c,s in zip(m.diffuse_color,(.968,.768,.72,1)))
        ramp.color_ramp.elements[1].color = tuple(c*s for c,s in zip(m.diffuse_color,(1.013,1.201,1.26,1)))
        link(co.outputs['Object'],tint.inputs['Vector'])
        link(tint.outputs['Fac'],ramp.inputs[0])
        link(ramp.outputs[0],p['Base Color'])
        skin_detail(m,co)
    elif grain:
        co = n.new('ShaderNodeTexCoord')
        noise = n.new('ShaderNodeTexNoise')
        bump = n.new('ShaderNodeBump')
        co.location, noise.location, bump.location = (-990, -290), (-750, -290), (-490, -255)
        noise.inputs['Scale'].default_value = grain
        noise.inputs['Detail'].default_value = 3
        bump.inputs['Strength'].default_value = .28
        bump.inputs['Distance'].default_value = .024
        link(co.outputs['Object'], noise.inputs['Vector'])
        link(noise.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs['Normal'], p['Normal'])
    return m


def skin_detail(mat, coord):
    """Independent scales for surface oil, shallow skin relief and pores."""
    nodes, wire = mat.node_tree.nodes, mat.node_tree.links.new
    surface = nodes['Principled BSDF'].inputs
    def noise(label,scale,y):
        tex = nodes.new('ShaderNodeTexNoise')
        tex.location,tex.label = (-1445,y),label
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Roughness'].default_value = .551
        tex.inputs['Detail'].default_value = 2.5
        wire(coord.outputs['Object'],tex.inputs['Vector'])
        return tex.outputs['Fac']

    coord.location = (-1715,520)
    oil = noise('Oil distribution',2.81,105)
    specular = nodes.new('ShaderNodeMapRange')
    specular.location = (-1170,124)
    specular.inputs['To Min'].default_value = .286
    specular.inputs['To Max'].default_value = .628
    wire(oil,specular.inputs[0])
    wire(specular.outputs[0],surface['Specular IOR Level'])
    fine = noise('Fine skin texture',9.64,-370)
    relief = nodes.new('ShaderNodeBump')
    relief.label,relief.location = 'Skin relief',(-1154,-347)
    relief.inputs['Strength'].default_value = .24
    relief.inputs['Distance'].default_value = .009
    wire(fine,relief.inputs['Height'])

    # Irregular depressions at approximately 0.5 mm spacing. Leave the
    # color alone so pores respond to glancing light without painting dots.
    cell = nodes.new('ShaderNodeTexVoronoi')
    cell.location,cell.label = (-1455,-829),'Pore spacing'
    cell.inputs['Scale'].default_value = 19.8
    wire(coord.outputs['Object'],cell.inputs['Vector'])
    radius = nodes.new('ShaderNodeMapRange')
    radius.location = (-1167,-823)
    radius.interpolation_type = 'SMOOTHSTEP'
    radius.inputs['From Max'].default_value = .324
    wire(cell.outputs['Distance'],radius.inputs[0])
    pores = nodes.new('ShaderNodeBump')
    pores.label,pores.location = 'Pore relief',(-847,-522)
    pores.inputs['Strength'].default_value = .42
    pores.inputs['Distance'].default_value = .004
    wire(radius.outputs[0],pores.inputs['Height'])
    wire(relief.outputs['Normal'],pores.inputs['Normal'])
    wire(pores.outputs['Normal'],surface['Normal'])


def contact(mat, distance, amount):
    """Add short-range occlusion to diffuse color, leaving highlights intact."""
    nodes,wire = mat.node_tree.nodes,mat.node_tree.links.new
    base = nodes['Principled BSDF'].inputs['Base Color']
    ao = nodes.new('ShaderNodeAmbientOcclusion')
    ao.label,ao.location = 'Contact shading',(-380,1820)
    ao.samples = 3
    ao.inputs['Distance'].default_value = distance
    shade = nodes.new('ShaderNodeMixRGB')
    shade.location = (-87,1674)
    shade.blend_type = 'MULTIPLY'
    shade.inputs[0].default_value = amount
    wire(base.links[0].from_socket,shade.inputs[1])
    wire(ao.outputs['Color'],shade.inputs[2])
    wire(shade.outputs[0],base)


def finish(mat, texture, low, high, coat=0):
    """Vary the spread of reflections with the local finish."""
    nodes,wire = mat.node_tree.nodes,mat.node_tree.links.new
    rough = nodes.new('ShaderNodeMapRange')
    rough.location,rough.label = (-335,410),'Finish roughness'
    rough.inputs['To Min'].default_value = low
    rough.inputs['To Max'].default_value = high
    surface = nodes['Principled BSDF'].inputs
    wire(texture,rough.inputs[0])
    wire(rough.outputs[0],surface['Roughness'])
    surface['Coat Weight'].default_value = coat
    surface['Coat Roughness'].default_value = .265


def leather_finish(name,color,polished=False):
    """Distorted cells form an irregular grain under a separate wax finish."""
    mat = material(name,color,grain=25)
    nodes,wire = mat.node_tree.nodes,mat.node_tree.links.new
    coord = next(n for n in nodes if n.type=='TEX_COORD')
    coord.location = (-1642,120)
    warp = nodes.new('ShaderNodeTexNoise')
    warp.label,warp.location = 'Irregular grain',(-1428,362)
    warp.inputs['Scale'].default_value = 4.1
    warp.inputs['Detail'].default_value = 3.7
    wire(coord.outputs['Object'],warp.inputs['Vector'])
    offset = nodes.new('ShaderNodeVectorMath')
    offset.location,offset.operation = (-1179,374),'MULTIPLY_ADD'
    offset.inputs[1].default_value = (.073,.073,.041)
    wire(warp.outputs['Color'],offset.inputs[0])
    wire(coord.outputs['Object'],offset.inputs[2])
    grain = nodes.new('ShaderNodeTexVoronoi')
    grain.location,grain.label = (-954,369),'Top grain'
    grain.feature = 'DISTANCE_TO_EDGE'
    grain.inputs['Scale'].default_value = 11.7 if polished else 6.4
    wire(offset.outputs[0],grain.inputs['Vector'])
    edge = nodes.new('ShaderNodeMapRange')
    edge.location = (-750,369)
    edge.interpolation_type = 'SMOOTHSTEP'
    edge.inputs['From Max'].default_value = .2
    wire(grain.outputs['Distance'],edge.inputs[0])
    pits = nodes.new('ShaderNodeBump')
    pits.location,pits.label = (-532,124),'Grain relief'
    pits.inputs['Strength'].default_value = .27 if polished else .38
    pits.inputs['Distance'].default_value = .004 if polished else .009
    wire(edge.outputs[0],pits.inputs['Height'])
    surface = nodes['Principled BSDF'].inputs
    normal = surface['Normal'].links[0].from_node
    normal.inputs['Distance'].default_value = .004
    wire(normal.outputs[0],pits.inputs['Normal'])
    wire(pits.outputs[0],surface['Normal'])
    variation = nodes.new('ShaderNodeMixRGB')
    variation.location = (-551,703)
    variation.inputs[1].default_value = tuple(v*.64 for v in mat.diffuse_color[:3])+(1,)
    variation.inputs[2].default_value = mat.diffuse_color
    wire(edge.outputs[0],variation.inputs[0])
    wire(variation.outputs[0],surface['Base Color'])
    finish(mat,warp.outputs['Fac'],.241 if polished else .249,.475 if polished else .537,
           .092 if polished else .065)
    return mat


def attribute(o, name, values, kind='FLOAT'):
    a = o.data.attributes.new(name,kind,'POINT')
    a.data.foreach_set('color' if kind=='FLOAT_COLOR' else 'value',np.asarray(values,'f').ravel())
    return a


def tint(mat, name):
    """A linear RGB tint field over the existing albedo on this surface."""
    n, wire = mat.node_tree.nodes, mat.node_tree.links.new
    attr = n.new('ShaderNodeAttribute')
    attr.attribute_name = name
    attr.location = (-352,967)
    base = n['Principled BSDF'].inputs['Base Color']
    mix = n.new('ShaderNodeMixRGB')
    mix.location, mix.blend_type = (-113,834), 'MULTIPLY'
    mix.inputs[0].default_value = 1
    if base.links:
        wire(base.links[0].from_socket,mix.inputs[1])
    else:
        mix.inputs[1].default_value = base.default_value
    wire(attr.outputs['Color'],mix.inputs[2])
    wire(mix.outputs[0],base)
    # Fine, sparse pigment variations in centimetres. Keep the pore normals
    # separate so colour and relief do not move together under the light.
    coord = n.new('ShaderNodeTexCoord')
    noise = n.new('ShaderNodeTexNoise')
    ramp = n.new('ShaderNodeValToRGB')
    spot = n.new('ShaderNodeMixRGB')
    coord.location,noise.location,ramp.location,spot.location = (
        (-1101,1534),(-914,1534),(-656,1534),(-106,1218))
    noise.inputs['Scale'].default_value = 7.86
    noise.inputs['Detail'].default_value = 2.5
    noise.inputs['Roughness'].default_value = .634
    ramp.color_ramp.elements[0].position = .214
    ramp.color_ramp.elements[0].color = (.66,.49,.353,1)
    ramp.color_ramp.elements[1].position = .657
    ramp.color_ramp.elements[1].color = (1.046,1.051,1.073,1)
    ramp.color_ramp.elements.new(.414).color = (.97,.958,.959,1)
    spot.blend_type = 'MULTIPLY'
    spot.inputs[0].default_value = .47 if name=='Flush' else .335
    wire(coord.outputs['Object'],noise.inputs['Vector'])
    wire(noise.outputs['Fac'],ramp.inputs[0])
    wire(mix.outputs[0],spot.inputs[1])
    wire(ramp.outputs[0],spot.inputs[2])
    wire(spot.outputs[0],base)
    contact(mat,3.8 if name=='Flush' else 5.2,.43)


def group(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def sample(controls, t):
    """Cubic interpolation through equally spaced handles for a sweep."""
    pts = np.asarray(controls, dtype=float)
    u = np.clip(t, 0, 1)*(len(pts)-1)
    i = np.minimum(u.astype(int), len(pts)-2)
    f = np.expand_dims(u-i, -1)
    a, b, c, d = pts[np.maximum(0, i-1)], pts[i], pts[i+1], pts[np.minimum(i+2, len(pts)-1)]
    return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))


def sections(table, z):
    """Shape-preserving cubic interpolation of widths and centers versus height."""
    data = np.asarray(table, dtype=float)
    x, y = data[:, 0], data[:, 1:]
    dx = np.diff(x)[:, None]
    s = np.diff(y, axis=0)/dx
    slope = np.zeros_like(y)
    slope[0], slope[-1] = s[0], s[-1]
    same = s[1:]*s[:-1] > 0
    slope[1:-1] = np.divide(2*s[1:]*s[:-1], s[1:]+s[:-1],
                             out=np.zeros_like(s[1:]), where=same)
    v = np.clip(z, x[0], x[-1])
    i = np.clip(np.searchsorted(x, v)-1, 0, len(x)-2)
    f = np.expand_dims(v-x[i], -1)/dx[i]
    return y[i] + f*f*(3-2*f)*(y[i+1]-y[i]) + f*(1-f)*dx[i]*((1-f)*slope[i]-f*slope[i+1])


def obj(col, name, data=None, at=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, data)
    col.objects.link(o)
    o.parent = parent
    o.location, o.rotation_euler = at, rot
    if not data:
        o.empty_display_size = 1
    return o


def mesh(col, name, verts, faces, mat, *, parent=None, sub=0, smooth=True, uv=None):
    verts = np.asarray(verts, dtype=float).reshape(-1, 3)
    center = (verts.min(axis=0)+verts.max(axis=0))*.5
    data = bpy.data.meshes.new(name)
    data.from_pydata((verts-center).tolist(), [], faces, shade_flat=not smooth)
    data.materials.append(mat)
    if uv is not None:
        layer = data.uv_layers.new(name='Tailoring')
        ids = np.empty(len(data.loops), dtype=np.int32)
        data.loops.foreach_get('vertex_index', ids)
        coords = np.asarray(uv, dtype=np.float32).reshape(-1, 2)
        layer.uv.foreach_set('vector', coords[ids].ravel())
    data.update()
    o = obj(col, name, data, center, parent=parent)
    if sub:
        m = o.modifiers.new('Surface smoothing', 'SUBSURF')
        m.levels = m.render_levels = sub
    return o


def grid(col, name, rows, mat, *, cycle=True, caps=False, reverse=False, **kw):
    rows = np.asarray(rows)
    nr, n = rows.shape[:2]
    faces = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)
             for j in range(nr-1) for i in range(n if cycle else n-1)]
    if caps:
        faces.extend([tuple(reversed(range(n))), tuple(range((nr-1)*n, nr*n))])
    if reverse:
        faces = [f[::-1] for f in faces]
    return mesh(col, name, rows, faces, mat, **kw)


def shell(o, width, bevel=0):
    m = o.modifiers.new('Thickness', 'SOLIDIFY')
    m.thickness = width
    if bevel:
        soft_edge(o, bevel)
    return o


def soft_edge(o, r):
    bevel = o.modifiers.new('Rolled edges', 'BEVEL')
    bevel.width, bevel.segments = r, 3
    bevel.harden_normals = True
    return o


def box(col, name, at, dims, mat, radius=.1, rot=(0, 0, 0), parent=None):
    xyz = np.array([[x, y, z] for z in (-1, 1) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))])
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o = mesh(col, name, xyz*np.array(dims)*.5, faces, mat, parent=parent, smooth=False)
    o.location, o.rotation_euler = at, rot
    if radius:
        soft_edge(o, min(radius, min(dims)*.485))
        o.modifiers.new('Flat faces', 'WEIGHTED_NORMAL')
    return o


def oval(col, name, at, radii, mat, rot=(0, 0, 0), parent=None, n=24):
    a = np.arange(n)*tau/n
    b = np.linspace(-pi*.499, pi*.499, n//2+1)[:, None]
    xyz = np.stack(np.broadcast_arrays(np.cos(b)*np.sin(a), -np.cos(b)*np.cos(a), np.sin(b)), -1)
    o = grid(col, name, xyz*radii, mat, caps=True, parent=parent)
    o.location, o.rotation_euler = at, rot
    return o


def loft(col, name, profile, mat, *, n=48, sub=2, parent=None, caps=True, power=1):
    rows = []
    a = np.arange(n)*tau/n
    x, y = np.sin(a), -np.cos(a)
    for z, w, d, *center in profile:
        cx, cy = center or (0, 0)
        rows.append(np.stack((cx+w*np.sign(x)*abs(x)**power, cy+d*np.sign(y)*abs(y)**power,
                              np.full_like(x, z)), -1))
    return grid(col, name, rows, mat, caps=caps, sub=sub, parent=parent)


def tube(col, name, path, mat, *, normal=(0, -1, 0), n=24, sub=2, parent=None):
    pts = [Vector(v[:3]) for v in path]
    rows = []
    for i, (p, control) in enumerate(zip(pts, path)):
        axis = (pts[min(i+1, len(pts)-1)]-pts[max(0, i-1)]).normalized()
        x = Vector(normal).cross(axis).normalized()
        y = axis.cross(x)
        w, d = control[3], control[-1]
        rows.append([p + x*(w*cos(tau*j/n)) + y*(d*sin(tau*j/n)) for j in range(n)])
    return grid(col, name, rows, mat, caps=True, sub=sub, parent=parent)


def line(col, name, pts, radius, mat, *, loop=False, widths=None, parent=None, poly=False):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.resolution_u, data.bevel_depth, data.bevel_resolution = 8, radius, 3
    data.use_fill_caps = True
    path = data.splines.new('POLY' if poly else 'BEZIER')
    controls = path.points if poly else path.bezier_points
    controls.add(len(pts)-1)
    center = np.mean(pts, axis=0)
    for i, (p, xyz) in enumerate(zip(controls, np.asarray(pts)-center)):
        p.co = (*xyz, 1) if poly else xyz
        if not poly:
            p.handle_left_type = p.handle_right_type = 'AUTO'
        if widths is not None:
            p.radius = widths[i]
    path.use_cyclic_u = loop
    data.materials.append(mat)
    return obj(col, name, data, center, parent=parent)


def ring(col, name, at, axes, r, mat, rot=(0, 0, 0), parent=None):
    pts = [(axes[0]*cos(t), axes[1]*sin(t), 0) for t in np.arange(24)*tau/24]
    o = line(col, name, pts, r, mat, loop=True, parent=parent)
    o.location, o.rotation_euler = at, rot
    return o
