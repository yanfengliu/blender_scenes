"""Head sculpture and grown-out layered hair for the campus portrait."""
from math import pi, tau
import bpy
import numpy as np
from campus_mesh import attribute, group, grid, material, obj, oval, ring, sections, line, tint


# Eye level is the origin. Each cross section describes the cheek width,
# facial plane, depth to the back of the skull and position of the jaw hinge.
SKULL = [
    (-10.92, .15, 6.52, -6.22, -6.38), (-10.75, 1.24, 7.45, -4.8, -6),
    (-10.4, 2.19, 7.93, -2.7, -5.38), (-10, 2.92, 8.05, -.62, -4.4),
    (-9.4, 3.78, 8.02, 2.11, -3.11), (-8.8, 4.41, 7.9, 3.7, -2.25),
    (-7.5, 5.54, 7.95, 4.8, -1.29), (-6.2, 6.26, 8.06, 5.94, -.63),
    (-4.1, 6.94, 8.18, 7.91, -.38), (-2.45, 7.17, 8.39, 9.04, -.19),
    (-1.45, 7.22, 8.31, 9.59, -.07), (0, 7.17, 8.02, 10, 0),
    (1.8, 7.22, 8.57, 10.45, 0), (3.04, 7.34, 8.71, 10.52, 0),
    (4.8, 7.48, 8.59, 10.3, 0), (6.35, 7.46, 8.16, 9.78, 0),
    (8, 7.03, 7.31, 8.96, 0), (9.94, 5.82, 5.57, 7.4, .23),
    (11.53, 3.72, 3.11, 5.02, .8), (12.28, 1.53, .22, 2.51, 1.04),
    (12.43, .08, -1, 1.16, 1.08)]


def gauss(x, w):
    return np.exp(-(x/w)**2)


def eyelids(x):
    """Lid margins through the tear duct, pupil and outer canthus."""
    t = (abs(x)-3.48)/1.56
    corner = -.235+.088*t
    arc = 1-t*t
    return t,corner+arc*(.753-.074*t),corner-arc*(.222+.043*t)


def relief(x, z):
    # Recess the orbit before lifting the globe and the upper and lower lids.
    u = (abs(x)-3.27)/1.76
    t,top,low = eyelids(x)
    eye = -.535*gauss(u, 1.08)*gauss(z-.14, 1.12)
    eye += .749*gauss(u, .917)*gauss(z+.04, .964)
    eye += .161*gauss(u, .493)*gauss(z, .573)
    # A curved lid edge, small fold above it and softer roll below it.
    eye += (.105*gauss(z-top, .112)+.055*gauss(z-low+.041, .106)
            -.071*gauss(z-top-.209, .094)+.097*gauss(z-low+.337,.23)
            -.051*gauss(z-low+.59,.12))*np.exp(-(t/1.012)**6)
    cheek = .493*gauss(abs(x)-3.69, 2.03)*gauss(z+2.24, 1.65)
    brow = .256*gauss(abs(x)-2.64, 2.3)*gauss(z-1.69, .708)
    # Bridge, tip, wings, nostril recesses and columella have different widths.
    d = x+.28*gauss(z+3.96, 2.93)
    nose = (1.18*gauss(d, .94)*gauss(z+2.67, 2.52)
            +1.22*gauss(d, .987)*gauss(z+4.08, .836)
            +.725*gauss(abs(d)-1.05, .63)*gauss(z+4.36, .59)
            -.327*gauss(abs(d)-.912, .284)*gauss(z+4.726, .196)
            -.203*gauss(abs(d)-1.63, .21)*gauss(z+4.45, .53)
            +.202*gauss(d, .41)*gauss(z+4.83, .298))
    t = z+6.861-.386*(x/2.65)**2
    mouth = (.635*gauss(t, 1.55)*gauss(x, 2.86)
             +(.34*gauss(t-.23, .27)+.431*gauss(t+.376, .361)
               -.148*gauss(t+.017, .081))*np.exp(-(x/2.21)**4)
             -.158*gauss(t+1.164, .314)*gauss(x, 1.37)
             -.18*gauss(abs(x)-2.57, .46)*gauss(t, .324)
             +.094*gauss(abs(x)-.319, .17)*gauss(z+5.93, .58))
    return eye+cheek+brow+nose+.93*mouth


def expression(xyz):
    """Displacements in head space, in cm. The rear of the skull stays fixed."""
    x,y,z = np.moveaxis(xyz,-1,0)
    r = abs(x)
    side = np.tanh(.94*x)
    front = np.clip((-y-3.65)/2.88,0,1)
    front = front*front*(3-2*front)
    def motion(dx,dy,dz):
        return np.stack((front*dx,front*dy,front*dz),-1)

    # The lip corner travels up, out and slightly back. Lift the cheek
    # beside it and gather the lower lid instead of stretching the pupil.
    strength = 1-.153*side
    corner = gauss(r-2.72,1.43)*gauss(z+6.5,1.44)*strength
    pad = gauss(r-3.77,1.81)*gauss(z+2.82,1.81)*strength
    hollow = gauss(r-3.12,.389)*gauss(z+6.13,.485)
    crease = gauss(r-2.35+.439*(z+5.1),.283)*gauss(z+5.18,1.04)
    chin = gauss(x,1.98)*gauss(z+7.66,.72)
    t,top,low = eyelids(x)
    lid = gauss(z-low+.08,.38)*gauss(t,.946)
    smile = motion(side*(.283*corner+.097*pad),.175*corner-.176*pad+.11*hollow+
                   .054*crease-.04*lid-.055*chin,
                   .394*corner+.284*pad+.083*lid+.048*chin)
    # Lift the inside of one brow a little further. The other stays softer.
    brow = gauss(r-2.83,2.05)*gauss(z-1.99,.871)*(1+.374*side)
    lift = motion(-.046*side*brow,-.053*brow,.271*brow)
    upper = gauss(z-top,.367)*np.exp(-(t/.925)**4)
    soften = motion(0,-.027*(upper+lid),.028*lid-.108*upper)
    return {'Smile':smile,'Brow lift':lift,'Soft gaze':soften}


def expressions(ob,points,source=None):
    """The brow and lash keys follow the face with native, script-free drivers."""
    ob.shape_key_add(name='Basis')
    values = {'Smile':.63,'Brow lift':.42,'Soft gaze':.14}
    for name,delta in expression(points).items():
        if source and np.max(abs(delta))<.0001:
            continue
        key = ob.shape_key_add(name=name,from_mix=False)
        key.slider_min = -.68
        coords = (points+delta-np.asarray(ob.location)).reshape(-1,3)
        if source is None:
            key.data.foreach_set('co',coords.astype('f').ravel())
            key.value = values[name]
        else:
            for p,co in zip(key.data,coords,strict=True):
                p.co = co
            driver = key.driver_add('value').driver
            driver.type = 'SUM'
            var = driver.variables.new()
            var.type = 'SINGLE_PROP'
            target = var.targets[0]
            target.id_type = 'KEY'
            target.id = source.data.shape_keys
            target.data_path = source.data.shape_keys.key_blocks[name].path_from_id('value')


def fine_hairs(col,head,face,name,paths,mat,radius):
    """One set of tapered curves per feature, with the same local frame as the face."""
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions = '3D'
    data.bevel_depth,data.bevel_resolution = radius,2
    data.materials.append(mat)
    xyz = np.asarray(paths)
    for row in xyz:
        spline = data.splines.new('POLY')
        spline.points.add(len(row)-1)
        for p,co,f in zip(spline.points,row,np.linspace(0,1,len(row))):
            p.co = (*co,1)
            p.radius = .954*(1-f**1.48)+.046
    ob = obj(col,name,data,parent=head)
    expressions(ob,xyz,face)


def surface(x, z):
    width, front, _, hinge = np.moveaxis(sections(SKULL, z), -1, 0)
    q = np.clip(abs(x/width), 0, 1)
    power = 2.39-.43*gauss(z+9.5, 2.45)
    return hinge-(front+hinge)*np.sqrt(1-q**power)-relief(x, z)*(1-q**6)


def portrait_skin(image, skin):
    mat = skin.copy()
    mat.name = 'Akari  |  complexion'
    tree = mat.node_tree
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.extension = 'EXTEND'
    tex.location = (-1077, 965)
    mask = tree.nodes.new('ShaderNodeAttribute')
    mask.attribute_name = 'Complexion'
    mask.location = (-776, 1091)
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.location = (-558, 875)
    skin_color = tree.nodes['Principled BSDF'].inputs['Base Color']
    tree.links.new(skin_color.links[0].from_socket, mix.inputs[1])
    tree.links.new(mask.outputs['Fac'], mix.inputs[0])
    tree.links.new(tex.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes['Principled BSDF'].inputs['Base Color'])
    tint(mat,'Undertones')
    p = tree.nodes['Principled BSDF'].inputs
    for i,name in enumerate(('Roughness','Coat Weight','Subsurface Weight')):
        layer = tree.nodes.new('ShaderNodeAttribute')
        layer.attribute_name = name
        layer.location = (-306,-471-i*220)
        tree.links.new(layer.outputs['Fac'],p[name])
    # Keep skin texture away from the wet surface over the eyes.
    mask = tree.nodes.new('ShaderNodeMapRange')
    mask.location,mask.label = (-1167,-1133),'Moisture mask'
    mask.inputs['From Max'].default_value = .255
    mask.inputs['To Min'].default_value = 1
    mask.inputs['To Max'].default_value = 0
    tree.links.new(p['Coat Weight'].links[0].from_socket,mask.inputs[0])
    for bump in (n for n in tree.nodes if n.type=='BUMP'):
        strength = tree.nodes.new('ShaderNodeMath')
        strength.operation = 'MULTIPLY'
        strength.location = (-860,-1160 if bump.label=='Pore relief' else -1348)
        strength.inputs[1].default_value = bump.inputs['Strength'].default_value
        tree.links.new(mask.outputs[0],strength.inputs[0])
        tree.links.new(strength.outputs[0],bump.inputs['Strength'])
    p['Coat Roughness'].default_value = .112
    p['Coat IOR'].default_value = 1.362
    return mat


def sculpt(col, head, skin, gold, image):
    z = np.linspace(-10.92, 12.43, 313)[:, None]
    a = np.linspace(-pi, pi, 384, endpoint=False)
    w, _, back, hinge = np.moveaxis(sections(SKULL, z), -1, 0)
    x = w*np.sin(a)
    y = np.where(np.cos(a) >= 0, surface(x, z), hinge-(back-hinge)*np.cos(a))
    coords = np.stack(np.broadcast_arrays(x, y, z), -1)
    # Register the color to the measured eye centers, then fade before the
    # ears, hairline and under-chin. UVs are attached to the surface.
    u = 707.5+18.22*x+7.08*z
    v = 313.8+7.08*x-18.22*z
    uv = np.stack((u/1152, 1-v/1728), -1)
    face = grid(col, 'Head  |  orbital, nasal and lip relief', coords,
                portrait_skin(image, skin), caps=True, parent=head, uv=uv)
    expressions(face,coords)
    def fade(t):
        f = np.clip(t, 0, 1)
        return f*f*(3-2*f)
    front = fade((np.cos(a)-.115)/.351)
    mask = front*fade((z+10.87)/1.33)*fade((3.59-z)/1.74)
    mask *= fade((6.97-abs(x)-np.maximum(0, -z-3.85)*.711)/1.19)
    attribute(face,'Complexion',mask)
    # Attenuate the side light already in the photograph so the face takes
    # the same light as the neck when viewed around the room.
    balance = 1 + (.277*np.tanh(x/2.33)-.058)*mask
    # The profile is shaded by the room only. Ease out the tint along the
    # underside of the jaw, where the image ends in a dark silhouette.
    balance *= 1-.237*gauss(z+7.81,3.74)*(1-mask)*fade((x-.5)/2.16)
    blush = gauss(abs(x)-3.79,2.32)*gauss(z+2.97,1.62)*front
    attribute(face,'Undertones',np.stack((balance*(1+.079*blush),balance*(1-.032*blush),
              balance*(1-.011*blush),np.ones_like(x)),-1),'FLOAT_COLOR')
    _,top,low = eyelids(x)
    eye = front*fade((top-z+.043)/.107)*fade((z-low+.041)/.091)
    lip = front*fade((2.68-abs(x))/.99)*gauss(z+7.03-.41*(x/2.65)**2,.66)
    bridge = front*gauss(x,1.24)*gauss(z+2.9,2.69)
    # Differentiate the soft reflectance of the cheek from the nose, lips
    # and more reflective forehead. These maps travel with the head.
    forehead = front*gauss(x,3.87)*gauss(z-3.1,2.24)
    cheeks = front*gauss(abs(x)-4.1,1.92)*gauss(z+2.2,1.65)
    attribute(face,'Roughness',.491-.327*eye-.157*lip-.148*bridge-.073*forehead-.05*cheeks)
    attribute(face,'Coat Weight',.271*eye+.118*lip+.023*bridge)
    attribute(face,'Subsurface Weight',.305-.29*eye-.127*lip+.069*cheeks)
    ear = material('Warm auricle', 'C48874', .58, skin=True)
    brown = material('Fine lashes', '321E1F', .53)
    brow = material('Fine brow hairs','4A322B',.67)
    rng = np.random.default_rng(83)
    for side in (-1, 1):
        hairs = []
        q = np.linspace(0,1,9)
        for j in range(94):
            t = (j+rng.random())/94
            x = side*(1.47+3.73*t+rng.uniform(.24,.63)*q)
            z = 1.62+.456*np.sin(pi*t)-.211*t+rng.normal(0,.126)
            z += (.39-.63*t)*q+.076*np.sin(pi*q)
            hairs.append(np.stack((x,surface(x,z)-.018,z),-1))
        fine_hairs(col,head,face,'Brow hair',hairs,brow,.0067)
        ear_root = obj(col, 'Ear', at=(7.046*side, -.14, -1.98),
                       rot=(-.23, 0, side*.95), parent=head)
        oval(col, 'Ear cartilage', (0, 0, 0), (1.42, .579, 2.615), skin, parent=ear_root, n=36)
        oval(col, 'Concha', (.08*side, -.439, .13), (.779, .202, 1.619), ear, parent=ear_root)
        line(col, 'Helix', [(side*x, -.432, z) for x, z in
             ((-.87,.61),(-.77,1.61),(-.37,2.11),(.59,2.08),(1.11,1.07),(.93,-.27),(.43,-1.49))],
             .197, skin, widths=(.18,.77,1,1,.94,.8,.27), parent=ear_root)
        line(col, 'Antihelix', [(side*x, -.601, z) for x, z in
             ((-.43,1.32),(.33,1.17),(.49,.37),(.24,-.36),(.36,-1.24))],
             .154, skin, widths=(.32,.84,1,.81,.19), parent=ear_root)
        oval(col, 'Lobe', (0, -.16, -1.873), (.726, .49, .85), skin, parent=ear_root)
        ring(col, 'Gold earring', (.08*side, -.312, -2.816), (.487, .665), .058,
             gold, (pi/2, .1, -.25*side), ear_root)
        for upper,count in ((True,65),(False,34)):
            lashes = []
            for i in range(count):
                f = (i+rng.random())/count
                x = side*(2.18+2.8*f)
                _,top,low = eyelids(x)
                z = top+.023 if upper else low-.024
                y = float(surface(x,z))
                length = (.247+.342*np.sin(2.56*f))*rng.uniform(.57,1.08)
                length *= 1 if upper else .44
                spread = rng.uniform(-.29,-.1)+.967*f
                sweep = (.054*q+.705*q*q) if upper else -.72*q
                lashes.append(np.stack((x+side*length*spread*q,
                    y+.013-length*(q-.39*q*q),z+length*sweep),-1))
            fine_hairs(col,head,face,'Upper lashes' if upper else 'Lower lashes',
                       lashes,brown,.0081 if upper else .0058)


def build(parent, root, skin, gold, image):
    col = group('01   Face and earrings', parent)
    head = obj(col, 'Head tilt', at=(6.23, -5.68, 155.14), rot=(-.032, .296, -.079), parent=root)
    sculpt(col, head, skin, gold, image)
    return head


def strands(col, name, xyz, mat, root, rng, radius=.0058):
    """Native Curves geometry with radius and tip taper for every strand."""
    count, steps = xyz.shape[:2]
    # The fringe grows from farther forward on the curved scalp than the
    # long layers. Ease its highest guides into the crown in head space.
    if name in ('Feathered temples','Part and baby hairs','Loose flyaways','Window strands',
                'Loose fringe','Temple wisps'):
        head = bpy.data.objects['Head tilt']
        rotation = np.asarray(head.rotation_euler.to_matrix())
        x,y,z = np.moveaxis((xyz-np.asarray(head.location))@rotation,-1,0)
        limit = 13.62-.049*(y-.62)**2-.047*x*x
        above = 1.77*np.tanh(np.maximum(0,z-limit)/1.77)
        amount = .8*np.clip((z-8)/2.54,0,1)*np.clip((-y-2)/2.94,0,1)
        xyz = xyz-(amount*above)[...,None]*rotation[:,2]
    data = bpy.data.hair_curves.new(name)
    data.add_curves([steps]*count)
    data.set_types(type='CATMULL_ROM')
    data.position_data.foreach_set('vector', xyz.astype('f').ravel())
    taper = 1-.977*np.linspace(0, 1, steps)**2.69
    r = radius*rng.uniform(.68, 1.19, (count, 1))*taper
    data.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', r.astype('f').ravel())
    data.materials.append(mat)
    return obj(col, name, data, parent=root)


def hair_shader():
    mat = material('Soft black  |  keratin', '201B1A', .43)
    n, link = mat.node_tree.nodes, mat.node_tree.links.new
    hair = n.new('ShaderNodeBsdfHairPrincipled')
    hair.location = (0, 370)
    hair.parametrization = 'COLOR'
    hair.inputs['Color'].default_value = (.00136,.00079,.00068,1)
    hair.inputs['Roughness'].default_value = .278
    hair.inputs['Radial Roughness'].default_value = .372
    hair.inputs['Random Roughness'].default_value = .227
    hair.inputs['IOR'].default_value = 1.415
    strand = n.new('ShaderNodeHairInfo')
    strand.location = (-989,468)
    shade = n.new('ShaderNodeValToRGB')
    shade.location = (-715,546)
    shade.color_ramp.elements[0].color = (.00052,.00031,.00024,1)
    shade.color_ramp.elements[1].color = (.0112,.0063,.0041,1)
    mid = shade.color_ramp.elements.new(.74)
    mid.color = (.0028,.00159,.00126,1)
    fade = n.new('ShaderNodeMixRGB')
    fade.location,fade.label = (-315,494),'Sunlight at the tips'
    fade.blend_type = 'MULTIPLY'
    fade.inputs[2].default_value = (1.97,1.71,1.47,1)
    link(strand.outputs['Intercept'],fade.inputs[0])
    link(strand.outputs['Random'],shade.inputs[0])
    link(shade.outputs[0],fade.inputs[1])
    link(fade.outputs[0],hair.inputs['Color'])
    # Keep a Principled surface for interactive material preview.
    n['Material Output'].target = 'EEVEE'
    output = n.new('ShaderNodeOutputMaterial')
    output.target = 'CYCLES'
    output.location = (320,490)
    link(hair.outputs[0], output.inputs['Surface'])
    return mat


def groom(parent, root, head):
    from campus_mesh import sample
    col = group('02   Hair  |  center part and loose fringe', parent)
    rng = np.random.default_rng(777)
    mat = hair_shader()
    # A dark underlayer follows the actual skull from the hairline to the nape.
    a = np.linspace(-pi, pi, 160, endpoint=False)
    cut = np.interp(abs(a), [0,.48,.94,1.34,1.72,2.12,pi], [11.53,10.54,7.17,1.12,.64,-5.83,-6.8])
    z = cut+(12.43-cut)*np.linspace(0, 1, 48)[:,None]
    w, front, back, hinge = np.moveaxis(sections(SKULL, z), -1, 0)
    x = (w+.15)*np.sin(a)
    y = np.where(np.cos(a)>0, hinge-(front+hinge+.164)*np.sqrt(1-abs(np.sin(a))**2.39),
                 hinge-(back-hinge+.15)*np.cos(a))
    grid(col, 'Roots', np.stack((x, y, z+.11), -1),
         material('Root shadow', '201617'), parent=head, sub=1, caps=False)

    rot = np.array(head.rotation_euler.to_matrix())
    def world(p):
        return np.asarray(p) @ rot.T + np.asarray(head.location)

    def grow(name, guides, per, spread, length, radius, steps=47):
        t = np.linspace(0, 1, steps)
        guide = np.array([sample(path, t) for path in guides])
        if name in ('Back layers','Face frame and lengths','Feathered temples'):
            # Follow the curve of the skull, then relax the turn down the
            # shoulders over several cm. Neighboring locks share a wave,
            # with independent lengths and a slight change of phase.
            for _ in range(11):
                guide[:,15:-1] = (.244*guide[:,14:-2]+.512*guide[:,15:-1]+.244*guide[:,16:])
            across = np.linspace(-1,1,len(guide))[:,None,None]
            phase = 5*across+1.15*np.sin(17*across)+rng.normal(0,.28,across.shape)
            reach = np.clip((t[:,None]-.3)/.56,0,1)
            reach = reach**2*(3-2*reach)
            wave = 18.53*t[:,None]+phase+1.28*np.sin(6.36*t[:,None]+across)
            width = rng.uniform(.63,1.59,across.shape)
            guide[:,:,0:1] += reach*width*(np.sin(wave)+.61*np.sin(.59*wave-1.22))
            guide[:,:,1:2] += reach*(.77*width*np.cos(wave+.33)+.53*np.sin(9*t[:,None]+phase))
            t_end = rng.uniform(.867,1,(len(guide),1))*t
            guide = np.array([sample(g,t1) for g,t1 in zip(guide,t_end)])
        count = len(guide)*per
        xyz = np.repeat(guide, per, axis=0)
        offset = rng.normal(size=(count, 3, 3))
        offset[:, -1, 2] *= length
        fly = rng.random((count,1,1)) < .027
        amount = spread*(1+1.94*fly)
        drift = (offset[:,0:1]*(1-t[:,None])**2 + offset[:,1:2]*(4*t[:,None]*(1-t[:,None]))
                 +offset[:,2:3]*t[:,None]**3)
        ripple = np.sin(t[:,None]*rng.uniform(12, 26, (count,1,1))
                        + rng.uniform(0,tau,(count,1,3)))
        xyz += amount*(drift+.319*ripple)
        strands(col, name, xyz, mat, root, rng, radius)

    def cascade(s, u, depth):
        # Sweep behind the raised shoulder and around the lower shoulder.
        # The turns follow the two unequal heights of the sleeve caps.
        t = rng.uniform(0,1)
        if s < 0:
            return [(-4.25-2*u,-5.74+depth,149.01),(-5.61-2.99*u,-4.37+depth,146.01),
                    (-8.25-2.04*u,-.63+depth,144.32),(-10.37-1.77*u,4.22+depth,143.13),
                    (-11.4-2.2*u,8.75+depth,138.93),(-11.08-2.87*u,11.61+depth,132.1),
                    (-11.64-3.35*u,11.8+depth,125.3),(-12.4-3.46*u,11.45+depth,114.5+8*t)]
        return [(14.08+u*2.24,-6.89+depth,147.17),(14.46+3.1*u,-6.32+depth,142.98),
                (15.74+3.25*u,-5.16+depth,139.62),(18.76+2.23*u,-3.69+depth,137.71),
                (21.18+1.39*u,-.15+depth,134.93),(20.85+1.94*u,4.28+depth,130.51),
                (19.6+2.28*u,7.22+depth,124.29),(18.23+2.18*u,8.94+depth,112.4+9*t)]

    # Crown sections first follow the local head, then settle vertically under
    # gravity. The front locks and nape have different paths around the ears.
    for side in (-1, 1):
        guides = []
        for j in range(178):
            k = (j+rng.random())/178
            back = k**1.5
            p = 1-2*k
            h = rng.uniform(.04, 1.16)
            y0 = -5.88+14.25*k
            high = 12.72-.063*(y0-1.15)**2
            forward = max(0, 1-3.35*k)
            start = -.85+.53*k+.079*side+.104*np.sin(33*k)
            local = [(start, y0, high-.68),
                     (start+side*.41, y0-.12, high+.24+h*.39),
                     (start+side*1.95, y0-.25, high+.32+h*.52),
                     (start+side*4.66, y0-.362*p, high-.61+h*.57),
                     ((7.05+1.03*h-.95*p*p)*side, y0-1.05*p, 7.73-1.6*p*p+.48*h),
                     (side*(8.49+1.66*h-2*p*p), -6.1+15.18*k-.67*p, 3.21+.31*h),
                     (side*(8.72+1.79*h-1.67*p*p), -4.93+14.08*k, -.3),
                     (side*(8.87+1.73*h-1.39*p*p), -2.38+12.6*k, -3.81)]
            upper = world(local)
            tip = rng.uniform(103, 119)+7*p
            tail_x = side*(11.82-6.2*back+2.83*h)
            tail_y = 7.93+8.57*k+1.55*h
            x0 = 3.32+side*(10.23+2.34*h-1.58*k)
            tail = [(x0, -1.44+11.28*k+.56*h, 147.59),
                    (x0+side*1.31, 3.08+10.3*k+.49*h, 143.55),
                    (tail_x+2.16+side*2.41, tail_y-1.32, 138.57),
                    (tail_x+1.53+side*2.17, tail_y+.75, 131.42),
                    (tail_x+side*1.21, tail_y+.48, (tip+131.42)/2),
                    (tail_x+side*(1.27+np.sin(j)), tail_y-1.67, tip)]
            if forward > .82:
                tail = cascade(side, .45*h, 1.75+11*k)
            guides.append([*upper, *tail])
        grow('Face frame and lengths', guides, 62, .178, 6.33, .00485, 64)

    guides = []
    for j in range(176):
        u = (j/175-.5)*2
        q = np.cos(u*1.395)
        h = rng.uniform(.12, 2.45)
        upper = world([(u*4.63, 2.32, 11.55-2.64*u*u),
                       (u*5.45, 5.07, 11.91-2.06*u*u+.42*h),
                       (u*7.31, 8.78*q, 9.52+h*.59),
                       (u*8.57, 11.25*q, 5.77+h*.46),
                       (u*(9.07+h), (11.02+h)*q, .8),
                       (u*(9.24+h), (13.37+h)*q, -3.81)])
        x0 = u*(12.37+h)
        y0 = 10.34+2.25*q+1.55*h
        z0 = rng.uniform(92, 109)+12*u*u+1.83*np.sin(17*u)
        tail = [(x0+3.7, 10.17*q+1.08*h, 145.6+h*.8), (x0+2.47, y0-1.29, 138.9+h*.6),
                (x0, y0, 131.52), (x0+.48, y0+.59, 123.52),
                (x0+.12, y0-.52, 115.56), (x0-1.03, y0-1, z0)]
        guides.append([*upper,*tail])
    grow('Back layers', guides, 61, .246, 6.12, .0046, 61)

    # Shorter hair from the nape fills the gap behind the ears. It lies
    # underneath the back lengths and sweeps around the raised shoulder.
    guides = []
    for i in range(101):
        u = i/50-1
        reach = 10.66*u+1.1
        s = rng.uniform(-.61,1.22)
        upper = world([(5.03*u,6.55,1.6),(6.56*u,7.98,-1.77),(7.0*u,7.17,-4.45)])
        guides.append([*upper,(reach+2.6,4.75+s,146.1),(reach+1.58,6.52+s,142.1),
                (reach+1.28,9.05+s,137.94),(reach+.47,11.51+s,132.9),
                (reach-.95,12.83+s,rng.uniform(120,129))])
    grow('Nape',guides,28,.235,3.54,.0059,43)

    guides = []
    for s in (-1, 1):
        for j in range(91):
            u = np.clip((j%13+.33)/13+rng.normal(0,.009),0,1)
            end = .16+5.95*u**.93
            x0 = -.72+.62*s*u
            h = rng.uniform(-.33, .71)
            end_z = rng.uniform(.91, 1.94)-2.14*u**4+.293*np.sin(14*u)
            local = [(x0, -3.35, 11.12), (x0+s*.53, -5.35, 11.89+h),
                     (x0+s*1.57*u, -7.25, 10.24+h),
                     (x0+s*2.62*u, -8.93+.57*u, 7.1+h),
                     (x0+s*3.97*u, -9.595+1.16*u*u, 4.84),
                     (x0+s*end*.83+.43*np.sin(11*u), -9.65+1.47*u*u, 2.69),
                     (x0+s*end+.42+.56*np.sin(11*u+s*.51), -9.06+1.73*u*u, end_z)]
            guides.append(world(local))
    grow('Loose fringe', guides, 4, .052, 2.31, .0039, 31)

    # Short overlapping hair at the part breaks up the exposed root line.
    for s in (-1,1):
        paths = []
        for j in range(106):
            u = rng.uniform(0,1)
            h = rng.uniform(-.28,.56)
            start = -.8+rng.uniform(-.24,.25)
            paths.append(world([(start,-2.91,11.34),(start+s*.31,-4.32,12.57+h),
                    (start+s*(.17+1.46*u),-6.87,11.27+h),
                    (start+s*(.23+2.77*u),-8.54+u*.52,9.01+h),
                    (start+s*(.45+3.86*u),-9.28+u*.71,6.19+1.1*u+h),
                    (start+s*(.81+4.26*u),-9.58+u*.96,rng.uniform(3.65,6.06)+1.02*u)]))
        grow('Part and baby hairs',paths,6,.127,2.57,.0042,28)

    # Overlapping curved sections feather the hairline into the side lengths.
    for s in (-1,1):
        layers = []
        for j in range(114):
            u = j/113
            h = rng.uniform(-.21,.59)
            start = -.78+s*.46*u
            local = [(start, -3.91+u, 10.92+.42*u),
                     (start+s*(.33+u), -5.41+u, 11.67+h+u*.51),
                     (start+s*(1.26+2.17*u), -7.54+.71*u, 10.19+h+.98*u),
                     (start+s*(2.75+2.42*u), -8.83+1.4*u, 7.63+h+1.09*u),
                     (s*(4.28+2.47*u), -8.35+1.75*u, 4.99+h),
                     (s*(6.05+1.89*u), -6.928+1.81*u, 2.21),
                     (s*(7.21+1.35*u), -5.27+1.87*u, .25),
                     (s*(7.95+1.13*u), -3.83+1.77*u, -2.43)]
            side = world(local)
            tail = cascade(s, u, h+1.73*u)
            layers.append([*side,*tail])
        grow('Feathered temples',layers,14,.148,4.48,.0053,63)

    # Sparse finer hairs interrupt the heavier temple groups and the long
    # back edge. Let each guide fall to its own height instead of a blunt cut.
    gloss = hair_shader()
    bsdf = next(n for n in gloss.node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED')
    gloss.node_tree.links.remove(bsdf.inputs['Color'].links[0])
    bsdf.inputs['Color'].default_value = (.0061,.0039,.0031,1)
    bsdf.inputs['Roughness'].default_value = .32
    for s in (-1,1):
        overlay = []
        for i in range(429):
            k = rng.uniform(0,1)
            h = rng.uniform(-.37,.6)
            upper = world([(-.65, -4.17,10.52),(-.72+1.71*s,-5.77,12.42+h),
                           (-.53+s*(3.21+2.12*k),-7.44+1.07*k,10.67+h),
                           (s*(4.48+2.51*k),-8.75+2.56*k,7.04+h),
                           (s*(6.52+1.84*k),-7.12+2.12*k,3.49),
                           (s*(7.66+1.81*k),-5.44+3.91*k,-.61)])
            tail = cascade(s,k,-.86+3*k)
            if k < .36:
                if s < 0:
                    tail = [(-3.21-h,-7.6,149.2),(-4.87-h,-8.86,144.12),
                            (-7.45-h,-8.84,142.88),(-10.61,-7.38,142.61),(-12.41,-4.51,143.48+h)]
                else:
                    tail = [(13.75+h,-7.62,147.2),(12.91+h,-7.41,143.51),
                            (12.68+h,-8.43,140.52),(14.88+h,-8.36,138.39),
                            (17.72,-6.56,138.27+h),(19.38,-4.17,137.27+h)]
            overlay.append([*upper,*tail])
        t = np.linspace(0,1,49)
        xyz = np.array([sample(path,t) for path in overlay])
        xyz += rng.uniform(.12,.54,(len(xyz),1,1))*np.sin(t[:,None]*rng.uniform(9,15,(len(xyz),1,1))+
                                                        rng.uniform(0,tau,(len(xyz),1,3)))
        strands(col,'Loose flyaways',xyz,gloss,root,rng,.0041)

    # Looser strands over the temple and beyond the main silhouette catch
    # narrow streaks of window light. Each group follows a different curl.
    for s in (-1,1):
        paths = []
        for j in range(221):
            u = rng.uniform(0,1)
            r = rng.uniform(-.77,.87)
            top = world([(-.72+u*.25,-4.48+u,11.26),(-.68+s*1.16,-5.41,12.74+.74*u),
                         (-.38+s*(3.86+u),-7.36+.68*u,11.33+r),
                         (s*(5.11+2.73*u),-8.31+u,7.97+r),(s*(7.12+2.56*u),-6.4+1.6*u,3.14),
                         (s*(8.21+2.21*u),-4.47+2.17*u,-1.25)])
            paths.append([*top,*cascade(s,u+.14,r-1.08)])
        t = np.linspace(0,1,68)
        xyz = np.array([sample(path,t*rng.uniform(.65,1.018)) for path in paths])
        phase = rng.uniform(0,tau,(len(xyz),1,3))
        xyz += (.19+.83*t[:,None])*np.sin(phase+t[:,None]*rng.uniform(15,26,(len(xyz),1,1)))
        strands(col,'Window strands',xyz,gloss,root,rng,.0048)

    # The part is tilted with the skull. A few short locks slip in front
    # of the shoulders, then turn independently as they touch the cotton.
    for s in (-1,1):
        t = np.linspace(0,1,65)
        paths = []
        for j in range(26):
            u = (j+rng.random())/26
            lean = np.sin(7*u+.68*s)
            start = world([(-.79,-3.5,11.12),(-.6+s*.95,-5.64,12.14+.47*u),
                           (s*(2.92+u),-7.96+.54*u,10.21+.52*u),
                           (s*(4.87+1.16*u),-8.45+.88*u,7.31),
                           (s*(5.96+1.27*u),-7.94+.95*u,3.82),
                           (s*(6.62+1.12*u),-6.31+.96*u,.4)])
            if s>0:
                ends = [(12.46+1.7*u,-11.53+u,149.16),
                        (12.41+1.32*u,-10.02+.49*u,145.23),
                        (11.06+2.4*u,-10.04+.89*u,141.65),
                        (11.68+2.55*u,-10.83+.95*u,138.28),
                        (13.94+1.52*u+.68*lean,-10.15+1.09*u,135.59),
                        (14.08+1.89*u+lean,-9.03+.44*u,132.24+1.06*lean),
                        (12.78+1.89*u+lean,-10.37+.21*u,129.44+1.25*lean)]
            else:
                ends = [(-1.81-1.23*u,-11.25+u,153.53),
                        (-2.06-1.64*u,-10.93+.92*u,149.37),
                        (-3.53-2.52*u,-9.67+.57*u,145.57),
                        (-6.54-1.49*u,-9.69+.35*u,142.68),
                        (-7.12-1.61*u+.68*lean,-10.69+.31*u,139.76),
                        (-6.65-1.41*u+.64*lean,-11.56+.13*u,136.63+.96*lean)]
            v = t*rng.uniform(.748,1.)
            path = sample([*start,*ends],v)
            path[:,0] += v**2*(.57*lean+.37*np.sin(18*v+u*5))
            path[:,1] += v**2*(.27*np.cos(14*v+u*5)-.28)
            paths.append(path)
        xyz = np.repeat(paths,8 if s<0 else 17,axis=0)
        phase = rng.uniform(0,tau,(len(xyz),1,3))
        xyz += rng.normal(0,.062,(len(xyz),1,3)) + (.051+.054*t[:,None])*np.sin(phase+13*t[:,None])
        strands(col,'Temple wisps',xyz,mat,root,rng,.00465)
