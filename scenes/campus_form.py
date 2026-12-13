"""Independent fitted body, with a continuous opaque surface from neckline to thighs."""
from math import pi, tau

import numpy as np
import bpy

from campus_mesh import attribute, finish, grid, material, mesh, sections

# Height, half-width, anterior and posterior depth, center Y, lateral center.
BODICE = [
    (89.9,17.268,11.62,12.51,.22,-5.73), (92.9,16.29,11.21,12.064,.15,-5.34),
    (96.2,14.742,10.527,11.14,.011,-4.66),
    (101,12.21,9.57,10.4,0,-3.6), (104,12.31,9.48,10.46,0,-3.24),
    (107.8,12.17,9.54,10.67,-.26,-2.63), (111,12.38,9.99,10.67,-.43,-2.16),
    (113.4,12.86,10.28,10.72,-.57,-1.76),
    (114.52,13.24,10.45,10.83,-.68,-1.58),
    (115.69,13.96,10.63,10.94,-.78,-1.39),
    (117.37,14.61,10.84,11.06,-.86,-1.18),
    (119.72,15.09,11.05,11.26,-.98,-.84),
    (121.66,15.22,11.18,11.35,-1.11,-.53),
    (124.51,14.98,11.25,11.27,-1.27,-.03),
    (127.74,14.57,11.09,10.91,-1.41,.41),
    (131.76,14.67,10.62,10.47,-1.63,1.08),
    (135.3,15.23,9.71,9.61,-1.87,1.73),
    (138.05,16.5,8.54,8.57,-2.19,2.17),
    (139.41,15.84,7.65,7.87,-2.32,2.46),
    (140.38,12.04,6.45,7.03,-2.48,2.66),
    (141.59,7.13,5.42,5.81,-2.69,2.96),
    (142.87,5.44,4.89,5.37,-2.95,3.35),
    (145.05,4.74,4.67,5.24,-3.44,3.89),
    (149.37,4.92,4.61,5.55,-4.1,4.85),
    (151.58,4.62,4.27,5.47,-4.65,5.45)]


def landmarks(h,a):
    w, fd, bd, cy, cx = np.moveaxis(sections(BODICE, h), -1, 0)
    c, u = np.cos(a), np.sin(a)
    delta = np.exp(-((h-121.69)/6.84)**2)
    cx = cx-1.61*delta-1.22*np.exp(-((h-112)/7.2)**2)-.29*np.exp(-((h-136)/6.4)**2)
    front = np.maximum(c, 0.)
    x = (w+.64*delta)*u-1.73*u**7*np.exp(-((h-123.4)/6.46)**2)
    # More of the volume lies out to the sides and lower than the rib cage.
    # The supporting arm raises the fabric slightly on just one side.
    x += 1.45*u*front**1.27*delta
    side = np.tanh(x/2.83)
    z = h-.162*x+(.47*side-.14)*delta*front
    y = cy + bd*np.maximum(-c, 0) - fd*front**.86
    center = x+.11*delta+.049*(h-121)
    r = np.sqrt(center*center+.253)
    # Use one continuous volume for each side. Its height follows the
    # loaded shoulder, with a long upper slope into the chest wall and a
    # tighter lower radius. The lateral extent varies with height.
    rise = h-119.64+.11*side
    radius = 6.52+.94*np.tanh(rise/3.65)
    t2 = (rise/radius)**2
    # Flatten the radial falloff at the crown, letting it roll under at
    # the lower edge instead of producing a triangular profile.
    ease = 5.69*(1+.37*t2)*np.exp(-t2-.11*t2*t2)
    spread = 6.57+.49*np.tanh(rise/3.72)
    arc = np.exp(-((r-7.87-.1*side+.066*rise)/spread)**2)
    y -= ease*(.312+1.062*arc)*front**.62*(1+.017*side)
    outer = np.exp(-((r-10.13)/4.47)**2)
    support = np.exp(-((rise+2.16)/4.22)**2)
    y -= 1.09*support*outer*front**.85
    lower = np.exp(-((rise+3.46-.24*side)/3.35)**2-((r-6.97)/5.2)**2)
    y -= .619*lower*front**.65
    x += .64*support*u*front
    return x,y,z,cx,cy,fd,ease,center,c,u,front,side,r,outer


def shape(h,a):
    """Anatomical cross sections are independent of the cut and tension of the tee."""
    x,y,z,cx,cy,fd,ease,center,c,u,front,side,r,outer = landmarks(h,a)
    valley = .879+.038*(h-122)**2
    y += .162*ease*np.exp(-(center/valley)**2)*front
    y -= .229*np.exp(-((h-137.59-.159*np.abs(x))/.48)**2)*front
    y += .225*np.exp(-((h-138.26)/.973)**2-(x/1.76)**2)*front
    y -= .156*np.exp(-((np.abs(x)-2.31-.19*(h-141))/.651)**2)*front*np.exp(-((h-141)/4)**2)
    # The armholes taper toward the rib cage. The waist and back have
    # their own clearances, independent of the wrinkles of the outer layer.
    waist = np.clip((h-97.6)/5.82,0,1)
    ease_side = np.clip((141.8-h)/2.57,0,1)*waist*waist*(3-2*waist)
    clearance = (.451+.263*u*u+.21*np.maximum(-c,0))*ease_side
    clearance += .17*np.exp(-((h-104.48)/1.91)**2)
    clearance += .364*np.exp(-((h-101.32)/2.156)**2)*np.maximum(0,-c)**3
    clearance += .192*np.exp(-((h-140.28)/1.424)**2)
    clearance *= 1-front**5*np.clip((h-125.7)/2.34,0,1)
    y += c*clearance
    x -= u*clearance
    z -= .205*np.exp(-((h-141.33)/1.84)**2)
    # Ease the side of the pelvis into a flatter front over the thighs.
    lift = np.clip((102-h)/12.1,0,1)
    lift = lift*lift*(3-2*lift)
    z = z+.162*x*lift
    x += .92*u*c*c*lift
    y -= (1.44*u*u*c+.44*front*u*u)*lift
    back = np.maximum(-c,0)**3
    y -= .27*np.exp(-((h-102)/5.96)**2-(x/2.38)**2)*back
    # Round the seat toward each leg before dividing the leg openings.
    y -= lift*back*(1.46*np.exp(-(x/3.87)**2)-.35*np.exp(-((np.abs(x)-7.4)/4.5)**2))
    y -= lift*back*(.94+1.43*np.exp(-(x/4.19)**2))*np.exp(-((h-86.1)/4.84)**2)
    z -= lift*1.87*back*np.exp(-(x/5.6)**2)
    # The front wraps under the pelvis well below the fullest hip. Let
    # the raised thigh lead and sweep the two hip flexures out to the sides.
    z -= 4.86*lift*front**4
    y += front**2*(2.43-.215*side)*np.exp(-(x/5.75)**2-((z-84.21)/4.36)**2)
    y += front**3*(.768+.433*side)*np.exp(-((z-89.84)/5.91)**2)
    sweep = z-85.34-.782*np.sqrt(x*x+2.8)+.14*x
    y += (.264*np.exp(-(sweep/1.55)**2)-.082*np.exp(-((sweep-1.98)/1.44)**2))*front**2*u*u*4.21
    return np.stack(np.broadcast_arrays(x+cx,y,z),-1)


def legs(points,faces,zones,n):
    """Branch one pelvic ring into two closed short legs with a shared inseam."""
    total = 2*n//3
    web_count = total-n//2
    mid = (points[0][0]+points[n//2][0])*.5
    hems = []
    inner = []
    for t in np.linspace(0,1,web_count+1)[1:-1]:
        p = (1-t)*points[n//2]+t*points[0]
        p[2] -= 1.61*np.sin(pi*t)**.71
        inner.append(len(points))
        points.append(p)

    for side in (-1,1):
        start = 0 if side>0 else n//2
        rim = [(start+i)%n for i in range(n//2+1)]
        rim += inner if side>0 else inner[::-1]
        top = np.array([points[i] for i in rim])
        # Derive the fitted hem from the existing posed thigh. This leaves
        # pose and leg shape untouched when either outer garment is hidden.
        leg = bpy.data.objects['Leg.001' if side>0 else 'Leg']
        verts = np.empty((len(leg.data.vertices),3),'f')
        leg.data.vertices.foreach_get('co',verts.ravel())
        rings = verts.reshape(-1,112,3)+np.asarray(leg.location)
        row = rings[abs(rings[:,0,2]-81.95).argmin()]
        angle = np.arange(total)/total + (-.125 if side>0 else .375)
        bottom = np.stack([np.interp(angle,np.arange(112)/112,v,period=1) for v in row.T],-1)
        bottom[:,:2] += .213*np.stack([np.sin(tau*angle),-np.cos(tau*angle)],-1)
        bottom[:,2] += .327*side*np.sin(tau*angle)
        bottom[:,0] = mid+side*np.maximum(.022,side*(bottom[:,0]-mid))
        # Carry the tangent of each side panel across the hip join.
        delta = shape(89.9,np.arange(start,start+n//2+1)*tau/n)
        delta -= shape(90.38,np.arange(start,start+n//2+1)*tau/n)
        extension = np.vstack([delta,np.linspace(delta[-1],delta[0],web_count+1)[1:-1]])
        extension[:,2] = 0
        # Turn the inseam across the saddle before descending each thigh.
        # An immediate vertical drop pinched two rows into a sharp fold.
        turn = np.exp(-((top[:,0]-mid)/1.47)**2)
        width = .135+.69*(1-np.exp(-(top[:,1]/5.84)**2))
        height = top[:,2]-bottom[:,2]
        transition = 1-.56/height
        grain = np.stack([np.sin(tau*angle),-np.cos(tau*angle)],-1)
        for j in range(1,45):
            # Space the edge loops in centimetres. A constant number of
            # equally spaced rows used to leave much thinner inside hems.
            t = (transition*min(1,j/37)+(1-transition)*max(0,(j-37)/7))[:,None]
            factor = t*t*(3-2*t)
            path = (1-factor)*top+factor*bottom
            tangent = t*(1-t)**3
            path += extension*height[:,None]/.48*t*(1-t)**2*(1-turn[:,None])
            path[:,2] = top[:,2]-height*(t[:,0]-turn*tangent[:,0])
            path[:,0] += side*turn*width*tangent[:,0]*7.95
            dist = path[:,2]-bottom[:,2]
            roll = .052*np.exp(-((dist-.32)/.204)**2)-.034*np.exp(-((dist-.659)/.118)**2)
            path[:,:2] += (roll*(1-turn))[:,None]*grain
            layer = np.arange(len(path))+len(points)
            points.extend(path)
            faces.extend(zip(layer,np.roll(layer,-1),np.roll(rim,-1),rim))
            stripe = (np.abs(np.sin(np.arange(total)*tau/n))>.918)&(np.arange(total)<n//2)
            zones.extend(np.where(j>37,2,stripe.astype(int)))
            if j==39:
                hems.append(layer)
            rim = layer
        faces.append(tuple(rim[::-1]))
        zones.append(0)
    return hems


def ease_inseam(points,faces):
    """Blend the two six-way joins into the fabric while keeping the hems fixed."""
    xyz = np.asarray(points)
    x,y,z = xyz.T
    q = np.asarray([face for face in faces if len(face)==4],dtype=int)
    # Every closed quad contributes its next edge once per corner.
    near = np.exp(-((x+5.73)/3.15)**4)*np.clip((91.3-z)/2.87,0,1)
    near *= np.clip((z-83.05)/1.32,0,1)*(1-np.exp(-(y/4.12)**2))
    ids = np.flatnonzero(near>.004)
    local = np.full(len(xyz),-1,dtype=int)
    local[ids] = np.arange(len(ids))
    source = local[q.ravel()]
    adjacent = np.roll(q,-1,axis=1).ravel()
    keep = source>=0
    source,adjacent = source[keep],adjacent[keep]
    weight = .47*near[ids,None]
    counts = np.bincount(source)[:,None]
    for _ in range(94):
        neighbors = np.stack([np.bincount(source,weights=v) for v in xyz[adjacent].T],-1)
        xyz[ids] += weight*(neighbors/counts-xyz[ids])
    return xyz


def shoulders(col,root,base,edge):
    """Fill the deltoids and carry the fitted surface onto both upper arms."""
    for side in (-1,1):
        if side<0:
            start,end = [-11.91,-1.59,142.34],[-17.79,-1.56,130.23]
        else:
            start,end = [16.04,-1.27,137.03],[16.85,-1.07,122.66]
        t = np.linspace(0,1,81)[:,None]
        a = np.arange(112)*tau/112
        w,d = np.moveaxis(sections([(0,1.24,2.14),(.071,3.01,4.02),(.23,4.37,5.42),
                                     (.47,4.69,5.73),(.76,4.48,5.53),(1,4.28,5.21)],t),-1,0)
        center = (1-t)*np.array(start)+t*np.array(end)
        x = center[:,0:1]+w*np.sin(a)
        y = center[:,1:2]-d*np.cos(a)
        z = center[:,2:3]+np.sin(a)*((-1.1 if side<0 else .85)*t+.24*side)
        o = grid(col,'Shoulder  |  fitted cap',np.stack([x,y,z],-1)[::-1],base,caps=True,parent=root)
        o.data.materials.append(edge)
        for face in list(o.data.polygons)[:224]:
            face.material_index = 1


def interlock(name,color,scale):
    """Stretch fine yarn variation along the fitted panels in object space."""
    mat = material('Form  |  '+name,color,grain=scale,sheen=.154)
    nodes,wire = mat.node_tree.nodes,mat.node_tree.links.new
    yarn = next(n for n in nodes if n.type=='TEX_NOISE')
    direction = nodes.new('ShaderNodeVectorMath')
    direction.location,direction.operation = (-1055,-275),'MULTIPLY'
    direction.inputs[1].default_value = (1,1,.31)
    coord = yarn.inputs['Vector'].links[0].from_node
    coord.location = (-1295,-275)
    wire(coord.outputs['Object'],direction.inputs[0])
    wire(direction.outputs[0],yarn.inputs['Vector'])
    surface = nodes['Principled BSDF'].inputs
    bump = surface['Normal'].links[0].from_node
    bump.inputs['Distance'].default_value = .013
    dye = nodes.new('ShaderNodeMixRGB')
    dye.location = (-621,491)
    for i,factor in enumerate((.79,1.21),1):
        dye.inputs[i].default_value = tuple(v*factor for v in mat.diffuse_color[:3])+(1,)
    wire(yarn.outputs['Fac'],dye.inputs[0])
    wire(dye.outputs[0],surface['Base Color'])
    finish(mat,yarn.outputs['Fac'],.546,.781)
    return mat


def build(parent,root,skin,image):
    """One editable body surface from neck to upper legs, including its opaque finish."""
    from campus_head import portrait_skin
    from campus_mesh import group
    col = group('03   Body  |  fitting form',parent)
    base = interlock('slate blue','385166',18)
    inset = interlock('side panels','243948',21)
    edge = interlock('binding','6D919A',25)
    neck = portrait_skin(image,skin)
    neck.name = 'Warm skin  |  throat and collarbones'
    n = 336
    a = np.arange(n)*tau/n
    neckline = 126.17+15.05*(1-np.maximum(np.cos(a),0)**12)
    # Give the binding clearance beneath the V where it turns over each shoulder.
    neckline -= 1.12*np.exp(-((np.cos(a)-.724)/.297)**2)
    # The scoop, side insets and edging are face regions of the same mesh.
    # There is no detachable skin under the fitted surface.
    split = 312
    h = np.vstack([np.linspace(89.9,neckline,split,endpoint=False),
                   np.linspace(neckline,151.57,151)])
    xyz = shape(h,a)
    points = list(xyz.reshape(-1,3))
    idx = np.arange((len(h)-1)*n)
    nxt = idx+1-n*((idx+1)%n==0)
    faces = list(zip(idx,nxt,nxt+n,idx+n))
    panel = np.abs(np.sin(a))>.918
    zones = np.where(idx//n>=split,3,np.where(idx//n>=split-3,2,panel[idx%n].astype(int))).tolist()
    faces.append(tuple(range(len(points)-n,len(points))))
    zones.append(3)
    hems = legs(points,faces,zones,n)
    points = ease_inseam(points,faces)

    # Texture only the exposed throat and collarbones. The color transfer
    # uses fixed landmarks and does not change with the shirt opening.
    q = np.sin(a)/np.interp(h,[124,130,135,139,141,145,151],[.48,.56,.58,.53,.79,.87,.9])
    ref = [(124,911,432,541,663),(126,870,426,551,685),(130,792,430,565,710),
           (134,710,451,586,725),(137,650,479,601,730),(139,610,502,610,709),
           (141,572,542,623,691),(144,520,574,638,692),(147,468,594,651,697)]
    y,left,c,right = np.moveaxis(sections(ref,h),-1,0)
    x = c+np.where(q<0,q*(c-left),q*(right-c))
    y += q*(right-left)*.081
    def padded(values,fill=0):
        return np.pad(values.ravel(),(0,len(points)-h.size),constant_values=fill)
    uv = np.stack([padded(x/1152),padded(1-y/1728)],-1)
    o = mesh(col,'Body  |  neck to thighs',points,faces,base,parent=root,uv=uv)
    for mat in (inset,edge,neck):
        o.data.materials.append(mat)
    o.data.polygons.foreach_set('material_index',np.asarray(zones,'i'))
    o.data.update()
    from campus_textiles import stitches
    thread = material('Form  |  edge thread','86A7AC',.69,sheen=.17)
    for ring in hems:
        stitches(col,'Bound leg edge',o,points[ring],thread,.257,.012,closed=True)
    def smooth(t):
        f = np.clip(t,0,1)
        return f*f*(3-2*f)
    chain = 594+(y-688)*np.where(x<594,.622,-1.42)
    clear = np.maximum(smooth((abs(x-chain)-6)/15),smooth((y-692)/18))
    clear *= smooth((np.hypot(x-594,y-694)-12)/17)
    mask = smooth((1.02-abs(q))/.23)*smooth(np.cos(a)/.48)*clear
    mask *= smooth((h-128)/4)*smooth((145-h)/3)
    attribute(o,'Complexion',padded(.61*mask*(1-.53*np.exp(-(x-c)**2/284))))
    hue = 1-.323*np.exp(-((h-146)/5.79)**2)-.118*np.exp(-((h-139.61)/2.35)**2)
    hue = padded(hue*(1+.111*q.clip(-1,1)*mask),1.)
    attribute(o,'Undertones',np.stack((hue,hue*.998,hue*.997,np.ones_like(hue)),-1),'FLOAT_COLOR')
    for name,value in (('Roughness',.534),('Coat Weight',0),('Subsurface Weight',.275)):
        attribute(o,name,np.full(len(points),value))
    shoulders(col,root,base,edge)
