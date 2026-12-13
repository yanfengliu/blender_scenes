"""Connected arm and hand meshes. Local axes run to the little finger, palm and fingertips."""
from math import pi, tau

import bpy
import numpy as np
from mathutils import Vector
from campus_mesh import attribute, grid, mesh, rgb, shell, tint


def unit(v):
    return v/np.linalg.norm(v)


def plane(tangent, across):
    x = unit(across-tangent*(tangent@across))
    return x,np.cross(tangent,x)


def arm(col,root,side,skin,nail,path,desk):
    rest = side<0
    wrist = np.array(path[-1][:3])
    # The supporting hand is pronated. The hanging hand is partly turned
    # toward the leg. Each wrist continues the two axes of the forearm.
    along = unit(np.array((-.827,.531,-.171) if rest else (.132,.109,-1)))
    across,palmar = plane(along,np.array((.531,.827,0) if rest else (-.354,.934,.04)))
    palmar *= -side
    frame = np.stack((across,palmar,along))
    points,faces,nail_beds,parts = [],[],[],[]

    def add(p):
        i = len(points)
        points.append(p)
        return i

    def loop(coords):
        return [add(p) for p in coords]

    def join(a,b,skip=None):
        assert len(a)==len(b)
        for j in range(len(a)):
            if skip and j in skip:
                continue
            k = (j+1)%len(a)
            faces.append((a[j],a[k],b[k],b[j]))

    # Start with elliptical rings along the arm. Preserve cross-section area
    # through the turn of the wrist rather than stretching it in world axes.
    angle = np.arange(40)*tau/40-.4*pi
    previous = None
    for i,(x,y,z,w,d) in enumerate(path):
        center = np.array((x,y,z))
        before = np.array(path[max(i-1,0)][:3])
        after = np.array(path[i+1][:3]) if i+1<len(path) else center+2*along
        axis = unit(after-before)
        if rest and i==len(path)-1:
            center -= .53*along
            axis = unit(.52*axis+.48*along)
        t = np.clip((107-z)/19,0,1)
        u,v = plane(axis,across*t+(1-t)*np.array((0,1.,0)))
        # Bony outer elbow, shallow inner crease and the radial muscle
        # below it. Keep the wrist narrower between its two bony landmarks.
        elbow = 108.76 if rest else 106.8
        width = w+.239*np.exp(-((z-elbow)/1.79)**2)*np.cos(angle)**4
        depth = d+.284*np.exp(-((z-elbow+6.06)/4.06)**2)*np.sin(angle)**2
        depth += .181*np.exp(-((z-path[-1][2]-1.54)/1.27)**2)*np.sin(angle)**4
        ring = loop(center+np.outer(depth*np.sin(angle),u)+side*np.outer(width*np.cos(angle),v))
        if previous is None:
            faces.append(tuple(reversed(ring)))
        else:
            join(previous,ring)
        previous = ring

    def place(p):
        return wrist+np.asarray(p)@frame

    # At the knuckles the two broad faces each split into four spans. The
    # intervening edges are shared with the finger webs and the thumb saddle.
    edges = np.array([-3.61,-1.736,.168,1.943,3.51])
    knuckles = np.array([9.09,9.48,9.25,8.61,7.94])
    palms = []
    for j,(z,width,depth,bow) in enumerate([
            (.73,2.49,1.53,-.11),(1.43,2.69,1.47,-.19),
            (2.25,2.89,1.51,-.24),(3.36,3.14,1.49,-.275),
            (4.46,3.26,1.43,-.32),(5.56,3.35,1.35,-.347),
            (6.58,3.43,1.24,-.354),(7.48,3.57,1.14,-.365),
            (8.29,3.59,1.065,-.375),(9.07,3.61,.875,-.365)]):
        row = []
        transition = np.clip((z-.55)/7.2,0,1)
        for i,theta in enumerate(angle):
            # 0..16 across the back of the hand, 20..36 back over the palm.
            u = min(i,16,36-i) if i<=36 else 0
            f = u/4
            p = np.interp(f,np.arange(5),edges)
            edge = (i-16)/4 if 16<=i<=20 else (40-i)/4 if i>=36 else None
            across_face = (1 if i>=20 else -1) if edge is None else 2*edge-1
            x0 = p*width/3.61
            y0 = depth*across_face*(.94-.236*(x0/width)**2)
            if edge is not None:
                x0 += np.sign(x0)*.19*np.sin(pi*edge)
            # Flat back, thenar and hypothenar pads, tendons and a shallow
            # transverse arch at the four different knuckle heights.
            x = (1-transition)*width*np.sin(theta)+transition*x0
            y = bow-(1-transition)*depth*np.cos(theta)+transition*y0
            y += (.39*transition+.134)*(x/width)**2
            if across_face>0:
                pad = .52*np.exp(-((x+1.92)/1.41)**2)+.32*np.exp(-((x-2.28)/1.31)**2)
                y += (pad-.21)*np.exp(-((z-4.19)/2.38)**2)*across_face
            else:
                ridges = np.cos(tau*(f-.5))
                y -= (.222*np.exp(-((z-8.13)/.734)**2)+.077*transition)*ridges*abs(across_face)
            h = z+np.clip((z-4)/5,0,1)*(np.interp(f,np.arange(5),knuckles)-9.07)
            row.append(place((x,y,h)))
        # Leave out the interior of the thumb opening while keeping the same
        # indices for the four sides of its boundary.
        ring = loop(row[:37])+[None]*3 if 3<=j<=5 else loop(row)
        join(previous,ring,{36,37,38,39} if 3<=j<=6 else None)
        previous = ring
        palms.append(ring)

    # Each web curves from the back of the knuckle to the finger pad.
    partitions = [[previous[i%40] for i in range(40,35,-1)]]
    for i in (4,8,12):
        a,b = previous[i],previous[36-i]
        arc = [(1-r)*points[a]+r*points[b]+(.24*np.sin(pi*r)-.06*r)*along
               for r in (.25,.5,.75)]
        partitions.append([a,*loop(arc),b])
    partitions.append(previous[16:21])

    phi = np.arange(16)*tau/16-pi/4
    # Each row is length beyond web, radius, splay, then absolute bend of
    # proximal, middle and distal phalanges in the palm plane.
    fingers = [(6.98,.884,-.126,(7,26,17),(6,19,28)),
               (7.55,.904,-.021,(8,26,18),(10,28,38)),
               (7.07,.842,.046,(11,31,25),(14,35,47)),
               (5.72,.732,.128,(16,38,31),(18,42,53))]
    rings = [(.061,1.02),(.176,.949),(.314,.891),(.386,.915),(.409,.946),
             (.427,.949),(.447,.956),(.465,.925),(.521,.846),(.624,.798),
             (.68,.815),(.696,.827),(.716,.839),(.737,.838),(.754,.811),
             (.804,.771),(.878,.765),(.922,.74),(.959,.651),
             (.987,.413),(1,.137)]
    creases = []
    for i,(length,radius,splay,supported,hanging) in enumerate(fingers):
        base = (previous[4*i:4*i+4]+partitions[i+1][:-1]+
                [previous[36-4*(i+1)+k] for k in range(4)]+partitions[i][:0:-1])
        root_pt = (np.array(points)[base].mean(axis=0)-wrist)@frame.T
        k = np.deg2rad(supported if rest else hanging)
        if not rest:
            splay *= .57
        def finger_lattice(pitch):
            xyz = []
            # Smooth tangents through the two interphalangeal joints.
            joint = np.array([0,.364,.483,.657,.766,1])
            angles = np.array([k[0],k[0],k[1],k[1],k[2],k[2]])+pitch
            t = np.linspace(0,1,121)
            bend = np.interp(t,joint,angles)
            directions = np.stack((np.full_like(t,splay),np.sin(bend),np.cos(bend)),axis=1)
            directions /= np.linalg.norm(directions,axis=1,keepdims=True)
            spine = root_pt + np.vstack((np.zeros(3),np.cumsum(directions[:-1],axis=0)))*(length/120)
            for f,scale in rings:
                idx = round(f*120)
                t0 = directions[idx]
                u,v = plane(t0,np.array((1.,0.,0.)))
                pad = .104*np.exp(-((f-.898)/.081)**2)
                shape = np.cos(phi)
                # Round finger pads, flatter nail bed and knuckle creases.
                h = scale*radius*(.94+.045*np.exp(-((f-.414)/.085)**2))
                y = -h*shape+pad*np.maximum(0,-shape)
                if f>.797:
                    y += .085*np.maximum(0,shape)**6
                if f in (.427,.716):
                    y += .047*np.maximum(0,shape)**3
                if f in (.465,.754):
                    y -= .068*np.maximum(0,-shape)**3
                xyz.append(spine[idx]+np.outer(radius*scale*np.sin(phi),u)+np.outer(y,v))
            return np.array(xyz),spine[104],t0,u,-v
        pitch = 0.
        if rest:
            # Fit pads to the desk one at a time. The pinky carries less
            # weight, so the edge of the palm can stay slightly raised.
            a,b = -.32,.51
            for _ in range(12):
                pitch = .5*(a+b)
                low = place(finger_lattice(pitch)[0])[:,:,2].min()
                if low>desk+(.109 if i==3 else 0):
                    a = pitch
                else:
                    b = pitch
        xyz,origin,tan,u,normal = finger_lattice(pitch)
        first = len(points)
        for layer,(f,_) in zip(place(xyz),rings):
            ring = loop(layer)
            if f in (.427,.716,.465,.754):
                direction = 1 if f in (.427,.716) else -1
                creases.extend(j for j,r in zip(ring,np.cos(phi)) if direction*r>.43)
            join(base,ring)
            base = ring
        faces.append(tuple(base))
        parts.append((first,len(points)))
        nail_beds.append((origin,tan,u,normal,.557*radius,.624*length/7.16))

    # The thumb grows out of an opening in the palm and has its own plane
    # of opposition. The near edge of the saddle becomes the index web.
    base = (palms[2][36:40]+[palms[j][0] for j in range(2,6)]+
            [palms[6][i] for i in (0,39,38,37)]+[palms[j][36] for j in range(6,2,-1)])
    controls = np.array([(-3.79,.45,4.87,1.55),(-4.37,.69,5.57,1.31),
                  (-4.74,.96,6.39,1.112),(-4.91,1.31,7.03,1.008),
                  (-4.97,1.72,7.82,.893),(-4.99,2.08,8.49,.841),
                  (-4.96,2.23,8.87,.876),(-4.9,2.34,9.11,.854),
                  (-4.74,2.51,9.51,.792),(-4.59,2.67,9.95,.761),
                  (-4.45,2.79,10.29,.671),(-4.36,2.88,10.54,.434),
                  (-4.32,2.94,10.64,.143)])
    if rest:
        t = np.linspace(0,1,len(controls))
        controls[:,0] -= .86*t
        controls[:,1] -= .504*t
        controls[:,2] -= .43*t
    tip_tan = unit(controls[-2,:3]-controls[7,:3])
    first = len(points)
    for j,(x,y,z,r) in enumerate(controls):
        tangent = unit(controls[min(j+1,len(controls)-1),:3]-controls[max(j-1,0),:3])
        if j<2:
            tangent = unit(tangent+np.array([-1.4+.97*j,0,0]))
        elif j>=8:
            tangent = tip_tan
        dorsal,wide = plane(tangent,np.array((-.66,-.86,.08)))
        phi0 = phi-pi/2
        layer = [x,y,z]+r*(np.outer(np.cos(phi0),dorsal)+np.outer(np.sin(phi0),wide))
        if j==0:
            layer = .52*layer+.48*((np.array(points)[base]-wrist)@frame.T)
        ring = loop(place(layer))
        join(base,ring)
        base = ring
    faces.append(tuple(base))
    parts.append((first,len(points)))
    nail_beds.append((controls[9,:3]-.195*tip_tan,tip_tan,wide,dorsal,.559,.647))
    if not rest:
        faces = [face[::-1] for face in faces]

    mat = skin.copy()
    mat.name = 'Skin  |  hand and forearm'
    tint(mat,'Flush')
    name = 'Right arm and hand' if rest else 'Left arm and hand'
    ob = mesh(col,name,points,faces,mat,sub=2,parent=root)
    # Interpolated selections retain the identity of each digit after
    # subdivision and allow local sculpting without moving its neighbours.
    labels = ('Index','Middle','Ring','Little','Thumb')
    for label,(lo,hi) in zip(labels,parts):
        ob.vertex_groups.new(name=label).add(list(range(lo,hi)),1.,'REPLACE')
    attribute(ob,'Joint lines',np.isin(np.arange(len(points)),creases))
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=ob.modifiers[0].name)
    verts = ob.data.vertices
    xyz = np.empty((len(verts),3),'f')
    verts.foreach_get('co',xyz.ravel())
    xyz += np.array(ob.location)
    # Ease the inner upper arm away from the jersey. Leave the outside of
    # the deltoid seated in the sleeve. The loaded forearm passes the bag
    # before bending back towards the three pads on the desk.
    x,y,z = xyz.T
    fade = np.clip((z-89)/6,0,1)
    if rest:
        x -= (.755*np.exp(-((z-99.2)/6.83)**2)+.315*np.exp(-((z-108)/6.51)**2))*fade**2*(3-2*fade)
        x -= 1.26*np.exp(-((z-124.47)/5.37)**2)*np.clip((x+20.84)/3.84,0,1)
    else:
        x += .416*np.exp(-((z-115.71)/5.75)**2)*np.clip((17.75-x)/4.16,0,1)
    local = (xyz-wrist)@frame.T
    # Low ridges fan from the wrist to the four knuckles.
    u,v,w = local.T
    for base in (edges[:-1]+edges[1:])*.5:
        axis = base*(.35+.65*w/8.7)
        ridge = np.exp(-((u-axis)/.367)**2-((w-5.84)/2.83)**2)
        ridge *= np.clip((-v-.55)/.74,0,1)*np.clip((10.29-w)/1.36,0,1)
        xyz -= (.079 if rest else .05)*ridge[:,None]*palmar
    warmth = np.exp(-((xyz[:,2]-108.6)/3.23)**2)*.38
    warmth += .51*np.exp(-((local[:,2]-8.33)/1.14)**2)+.42*np.exp(-((local[:,2]-14.2)/3.64)**2)
    shine = 1-.105*np.exp(-((xyz[:,2]-(128 if rest else 120))/2.4)**2)
    joint = np.empty(len(verts),'f')
    ob.data.attributes['Joint lines'].data.foreach_get('value',joint)
    warmth += 1.03*joint
    shine -= .173*joint
    shine -= .061*np.clip(local[:,2]/7,0,1)
    # Let the pads flatten under load. The contact boundary is tangent to
    # the tabletop, with a continuous transition to the sides of each pad.
    if rest:
        low = xyz[:,2]-desk
        # Fit each pad to the plane, including the small clearance created
        # by subdivision. The thumb can move without shifting the fingers.
        t = np.clip((low-.039)/.157,0,1)
        xyz[:,2] = desk+np.where(low<.196,t*t*(.196+(.392-.157)*(1-t)),low)
    verts.foreach_set('co',(xyz-np.array(ob.location)).astype('f').ravel())
    ob.data.update()
    attribute(ob,'Flush',np.stack([shine,shine-.17*warmth,shine-.165*warmth,np.ones_like(shine)],-1),'FLOAT_COLOR')
    bpy.context.view_layer.update()

    # Project curved nail plates onto the actual subdivided distal phalanges.
    # A softly squared free edge follows the pad, with a rounded cuticle.
    for label,(origin,tan,wide,normal,rx,ry) in zip(labels,nail_beds):
        normal = Vector(normal@frame)
        rows = []
        pigment = []
        for v in np.linspace(-.994,.993,23):
            row = []
            half_width = rx*(1-abs(v)**(2.31 if v<0 else 3.84))**.46
            for u in np.linspace(-1,1,11):
                at = place(origin+tan*(v*ry)+wide*(u*half_width))
                start = Vector(at)-ob.location+1.38*normal
                hit,co,n,_ = ob.ray_cast(start,-normal,distance=1.56)
                if not hit or n.dot(normal)<.28:
                    raise RuntimeError(f'{name} {label} nail lost skin contact at {u:.2f}, {v:.2f}')
                row.append(np.array(co+ob.location+float(.017+.027*(1-u*u)*(1-v*v))*n))
                # Translucent pink bed, pale crescent at the root and free edge.
                pale = np.clip((v-.73+.154*u*u)*9,0,1)
                pale += .47*np.clip((-v-.645-.54*u*u)*6,0,1)
                color = (1-pale)*np.array(rgb('D7948C'))+pale*np.array(rgb('F6D4BF'))
                pigment.append(color)
            rows.append(row)
        mid = len(rows)//2
        du = np.subtract(rows[mid][6],rows[mid][4])
        dv = np.subtract(rows[mid+1][5],rows[mid-1][5])
        plate = grid(col,label+' nail',rows,nail,cycle=False,parent=root,sub=1,
                     reverse=np.dot(np.cross(du,dv),normal)<0)
        attribute(plate,'Nail bed',pigment,'FLOAT_COLOR')
        shell(plate,.033)
