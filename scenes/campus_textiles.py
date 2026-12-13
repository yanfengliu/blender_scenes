"""Yarn relief, cloth coordinates, cut-edge stitching and soft pile. Units are cm."""
from math import tau

import bpy
from mathutils import Vector
import numpy as np

from campus_mesh import material, obj, rgb


def yarn_fields(knitted, n=768, binding=False):
    """One repeat. Channels carry yarn shadow, surface height and roughness."""
    rng = np.random.default_rng(368 if knitted else 369)
    v,u = np.indices((n,n),dtype='f')
    u,v = (u+.5)/n,(v+.5)/n
    # Small periodic variations in yarn spacing, without a step at the join.
    s = u+.00072*np.sin(tau*(4*u+3*v))+.00041*np.sin(tau*(9*u-7*v))
    t = v+.00091*np.cos(tau*(6*u-2*v))+.00032*np.sin(tau*(17*u+9*v))
    if knitted:
        # Two columns of face stitches form each raised rib. Each loop has
        # two sloped legs, a curved head and an underpass in the purl valley.
        x,y = (s*12,t*36) if binding else (s*32,t*43)
        q = abs((x+.5)%1-.5)
        p = (y+.068*np.sin(tau*x))%1
        r = abs(q-.152)
        radius = .073+.009*np.cos(tau*(y+2*x))
        dist = r-(.029+.082*p-.015*p**4)
        leg = np.sqrt(np.maximum(0,1-(dist/radius)**2))
        leg *= .81+.19*np.sin(np.pi*p)
        head = np.hypot(r/.102,((p+.47)%1-.47)/.347)
        loop = np.maximum(leg,np.clip(1-((head-1)/.63)**2,0,1)**.65*.78)
        trough = np.exp(-((.5-q)/.119)**2)
        if not binding:
            # Fine plain jersey on the body, single wales without purl ribs.
            dist = q-(.094+.244*p-.011*p**4)
            leg = np.sqrt(np.maximum(0,1-(dist/.222)**2))
            head = np.hypot(q/.318,((p+.47)%1-.47)/.341)
            loop = np.maximum(leg*(.8+.2*np.sin(np.pi*p)),np.clip(1-((head-1)/.68)**2,0,1)**.7*.79)
            trough *= .24
        link = np.cos(tau*(y+.165*np.cos(tau*x)))
        twist = np.sin(tau*(x*(28 if binding else 8)+2*y+.17*np.sin(tau*(y+3*x))))
        relief = .19+.49*loop+.039*twist*leg+.125*np.cos(tau*x)
        relief += trough*(.087*link+.063)
        value = .721+.249*loop-.142*trough+.079*link*trough+.042*twist*leg
        if not binding:
            value = .38+.62*value
        rough = .813-.192*loop
    else:
        # A 2/2 serge. Shifting the over-under pattern one yarn per row
        # creates diagonal ribs while preserving the separate warp and weft.
        x,y = 64*s,64*t
        ix,iy = np.floor(x).astype(int),np.floor(y).astype(int)
        warp = (ix-iy)%4<2
        cross = np.where(warp,x%1,y%1)-.5
        arc = np.sqrt(np.maximum(0,1-(cross*1.96)**2))
        diagonal = np.cos(tau*(x-y-.5)/4)
        yarn = rng.normal(0,.048,(2,64))
        dye = np.where(warp,yarn[0,ix%64],yarn[1,iy%64])
        fleck = .042*np.sin(tau*(3*cross+np.where(warp,y,x)))
        relief = .125+.51*arc+.139*diagonal+fleck
        value = .56+.323*arc+.096*diagonal+dye+fleck
        rough = .786-.14*arc+.049*diagonal
    grain = rng.normal(0,.042,(n,n))
    return np.clip(np.stack([value+grain,relief+grain*.74,rough+grain,np.ones_like(u)],-1),0,1)


def textile(knitted, binding=False):
    """Use a packed data tile for each weave, with additional variation in object space."""
    label = 'Cotton  |  double rib' if binding else 'Cotton  |  jersey' if knitted else 'Serge  |  two over two'
    tile = bpy.data.images.get(label)
    if tile is None:
        fields = yarn_fields(knitted,binding=binding)
        n = len(fields)
        tile = bpy.data.images.new(label,width=n,height=n,alpha=False,is_data=True)
        tile.colorspace_settings.name = 'Non-Color'
        tile.pixels.foreach_set(fields.astype('f').ravel())
        tile.update()
        tile.pack()
    if knitted:
        name = 'White  |  rib binding' if binding else 'White  |  cotton jersey'
        color = 'FBF9F5' if binding else 'F7F6F3'
    else:
        name,color = 'Midnight  |  wool serge','1D2647'
    mat = material(name,color,.7,sheen=.258 if knitted else .344)
    nodes,link = mat.node_tree.nodes, mat.node_tree.links.new
    def node(kind,at,label=''):
        part = nodes.new('ShaderNode'+kind)
        part.location,part.label = at,label
        return part
    bsdf = nodes['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = .21 if knitted else .246
    bsdf.inputs['Sheen Roughness'].default_value = .626 if knitted else .415
    coord = node('TexCoord',(-1330,180))
    fabric = node('TexImage',(-1070,340),label)
    fabric.image = tile
    link(coord.outputs['UV'],fabric.inputs['Vector'])
    split = node('SeparateColor',(-732,340),'Shadow / Height / Roughness')
    link(fabric.outputs['Color'],split.inputs[0])
    bump = node('Bump',(-270,-145),'Yarn relief')
    bump.inputs['Distance'].default_value = .046 if binding else .027 if knitted else .019
    bump.inputs['Strength'].default_value = .69 if knitted else .629
    link(split.outputs['Green'],bump.inputs['Height'])
    link(bump.outputs[0],bsdf.inputs['Normal'])
    link(split.outputs['Blue'],bsdf.inputs['Roughness'])
    noise = node('TexNoise',(-1040,-112),'Uneven dye uptake')
    link(coord.outputs['Object'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value = 1.47 if knitted else 2.04
    noise.inputs['Roughness'].default_value = .714
    noise.inputs['Detail'].default_value = 5.6
    variation = node('MapRange',(-754,-92))
    variation.inputs['To Min'].default_value = .81 if knitted else .574
    variation.inputs['To Max'].default_value = 1.19 if knitted else 1.426
    link(noise.outputs['Fac'],variation.inputs[0])
    shadow = node('Math',(-493,367))
    shadow.operation = 'MULTIPLY'
    link(split.outputs['Red'],shadow.inputs[0])
    link(variation.outputs[0],shadow.inputs[1])
    dye = node('MixRGB',(-256,394),'Yarn color')
    dye.blend_type = 'MULTIPLY'
    dye.inputs[0].default_value = 1
    dye.inputs[1].default_value = rgb(color)
    link(shadow.outputs[0],dye.inputs[2])
    link(dye.outputs[0],bsdf.inputs['Base Color'])
    return mat


def distance(path):
    return np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]


def serge_uv(ob, rows):
    """Unfold across the pleat returns. Split UVs at the wrap, keeping a welded mesh."""
    rows = np.asarray(rows)
    h,w = rows.shape[:2]
    across = rows[int(.44*h)]
    length = distance(np.vstack([across,across[0]]))
    u = length*(round(length[-1]/3.16)/length[-1])
    v = np.r_[0,np.median(np.linalg.norm(np.diff(rows,axis=0),axis=-1),axis=1).cumsum()]/3.16
    # grid() winds quads counterclockwise from the lower left corner.
    uv = np.stack(np.meshgrid(u,v),-1)
    corners = np.stack([uv[:-1,:-1],uv[:-1,1:],uv[1:,1:],uv[1:,:-1]],axis=2)
    layer = ob.data.uv_layers.new(name='Tailoring')
    layer.uv.foreach_set('vector',corners.astype('f').ravel())
    ob.data.update()


def stitches(col,name,panel,path,thread,pitch=.263,radius=.014,closed=False):
    """Sew short arcs into the evaluated outer surface before adding thickness."""
    path = np.asarray(path)-np.array(panel.location)
    if closed:
        path = np.vstack([path,path[0]])
    lengths = distance(path)
    count = int(lengths[-1]/pitch)
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 2
    data.use_fill_caps = True
    data.materials.append(thread)
    rng = np.random.default_rng(505+count)
    u = np.linspace(0,1,6)
    steps = np.r_[0,rng.uniform(.94,1.06,count).cumsum()]
    steps *= lengths[-1]/steps[-1]
    at = steps[:-1,None]+np.diff(steps)[:,None]*(.074+.852*u)
    samples = np.stack([np.interp(at,lengths,p) for p in path.T],axis=-1)
    bpy.context.view_layer.update()
    shape = panel.evaluated_get(bpy.context.evaluated_depsgraph_get())
    for arc in samples:
        spline = data.splines.new('POLY')
        spline.points.add(len(arc)-1)
        for point,guide,t in zip(spline.points,arc,u):
            hit,p,n,_ = shape.closest_point_on_mesh(Vector(guide))
            if not hit:
                raise ValueError('Stitch outside '+panel.name)
            point.co = (*(p+n*radius*(1.81*np.sin(np.pi*t)**.57-1.03)),1)
    return obj(col,name,data,parent=panel)


def lint(col,panel,thread,density,seed):
    """Scatter a short, tapered nap on the garment in its own local space."""
    bpy.context.view_layer.update()
    surface = panel.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    xyz = np.empty((len(surface.vertices),3),'f')
    surface.vertices.foreach_get('co',xyz.ravel())
    tris = np.empty((len(surface.loop_triangles),3),'i')
    surface.loop_triangles.foreach_get('vertices',tris.ravel())
    a,b,c = xyz[tris].transpose(1,0,2)
    n = np.cross(b-a,c-a)
    area = np.linalg.norm(n,axis=1).astype(float)*.5
    rng = np.random.default_rng(seed)
    count = round(area.sum()*density)
    i = rng.choice(len(area),count,p=area/area.sum())
    u,v = rng.random((2,count,1))
    u = np.sqrt(u)
    start = (1-u)*a[i]+u*((1-v)*b[i]+v*c[i])
    normal = n[i]/(2*area[i,None])
    tangent = np.cross(normal,rng.normal(size=(count,3)))
    tangent /= np.linalg.norm(tangent,axis=1,keepdims=True)
    size = rng.uniform(.031,.113,(count,1,1))
    size[rng.random(count)<.058] *= 1.86
    t = np.linspace(0,1,5)[None,:,None]
    bend = np.cross(normal,tangent)[:,None]*rng.uniform(-.36,.36,(count,1,1))
    pts = start[:,None]+size*(t*tangent[:,None]+bend*t*t+
                             normal[:,None]*(.375*np.sin(t*np.pi)+.21*t-.06))
    data = bpy.data.hair_curves.new('Fine nap')
    data.add_curves([5]*count)
    data.set_types(type='CATMULL_ROM')
    data.position_data.foreach_set('vector',pts.astype('f').ravel())
    radius = rng.uniform(.00125,.00256,(count,1))*(1-t.reshape(1,-1)**2*.963)
    data.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',radius.astype('f').ravel())
    data.materials.append(thread)
    return obj(col,'Fine nap',data,parent=panel)
