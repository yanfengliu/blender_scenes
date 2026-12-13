"""Cut panels for a fitted cotton tee, knife-pleated skirt and jewelry."""
from math import cos, pi, sin, tau

import bmesh
import bpy
from mathutils import Vector
import numpy as np
from campus_mesh import (grid, group, leather_finish, line, loft, material, obj, oval, ring, sections,
                         shell, sample, tube)
from campus_textiles import distance, lint, serge_uv, stitches, textile
from campus_form import BODICE, landmarks, shape
import campus_form


def torso(h,a):
    """Cut the shirt separately. It follows the body guide at the sides
    and stretches across the front, with additional length at the waist."""
    x,y,z,cx,cy,fd,ease,center,c,u,front,side,r,outer = landmarks(h,a)
    # A continuous jersey panel spans the center under lateral tension.
    # Release it toward the V and near the lower edge of the rib cage.
    plane = cy-fd-ease*(1.017+.017*side)
    blend = np.clip((130.3-h)/5.91,0,1)
    tension = np.exp(-(r/6.47)**4)*front*blend*blend*(3-2*blend)
    lower = np.clip((h-109.6)/6.4,0,1)
    tension *= lower*lower*(3-2*lower)
    y -= tension*.54*np.logaddexp(0,(y-plane)/.54)
    # The knit hangs from the broadest part and returns gradually to the
    # waist. Its bias follows the weight-bearing side, independent of the
    # surface profile underneath.
    bridge = (1.37+.46*outer)*np.exp(-((h-110.95+.22*side)/3.92)**2)
    bridge += .55*np.exp(-((h-115.59-.28*side)/1.94)**2-((r-6.75)/5.27)**2)
    bridge += .33*np.exp(-((h-109.35+.34*side)/2.32)**2-(r/8)**2)
    y -= front**1.28*bridge
    fold = (.137*np.sin(2.07*h+1.79*np.sin(4*a)+.17*x) +
            .089*np.sin(3.51*h+5*a))*np.exp(-((h-107)/4.03)**2)*(.19+.73*np.abs(u))
    fold += .118*np.sin(2.33*h+12*a)*np.exp(-((h-112.1)/3.1)**2)*np.abs(u)
    fold += .158*np.sin(1.71*h-4*np.cos(5*a))*np.exp(-((h-133)/5)**2)*np.abs(u)**3
    # Diagonal compression creases run into the tucked waist.
    for height,slope,width,amount in [(114.1,.37,.4,.072),(113.62,.32,.47,-.063),
            (112.11,-.23,.3,.115),(109.67,.14,.34,.102),(105.21,-.21,.35,.223)]:
        fold += amount*np.exp(-((h-height-slope*abs(x)-.065*x+.51*np.sin(.39*x))/width)**2)*front**2
    fold += .137*np.sin(19*a+.223*h)*np.exp(-((h-134)/6.53)**2)*front
    pull = h-120.19-.47*(r-6.3)-.034*(r-6.3)**2
    fold += outer*front*(.088*np.exp(-((pull-.52)/.57)**2)-.064*np.exp(-(pull/.49)**2))
    drag = h-113.27-.046*(r-6.46)**2-.29*side
    fold += (.177*np.exp(-((drag+.94)/.524)**2)-.094*np.exp(-((drag+.28)/.342)**2)
             +.125*np.exp(-((drag+1.92)/.394)**2))*np.exp(-((r-8.14)/5.47)**2)*front
    fold += outer*front*.044*np.exp(-((h-116+.12*r)/.69)**2)
    # Cloth pulled across the front picks up two small diagonal ripples
    # where it comes free. Ease these out before the side seam.
    release = h-114.17-.077*(r-6.84)**2-.28*side-.15*np.sin(.83*x)
    fold += (.124*np.exp(-((release+.37)/.61)**2)-.074*np.exp(-((release-.35)/.44)**2)
             )*np.exp(-((r-8.73)/3.38)**2)*front
    fold += .123*np.sin(7*a+2.1*h+.36*x)*np.exp(-((h-114.6+.093*x*x)/3)**2)*u*u
    # Low puckers where the waist is caught by the skirt band and
    # shallow transverse folds where material is held by the side seams.
    at_waist = np.exp(-((h-105.54)/1.67)**2)
    fold += at_waist*(.102*np.sin(24*a+.91*h)+.063*np.sin(39*a-.25*h))
    pull = h-109.81-.37*x+.022*x*x+.47*np.sin(.48*x)
    fold += (.24*np.exp(-(pull/.71)**2)-.129*np.exp(-((pull-.794)/.385)**2))*front
    fold += .175*np.sin(h*1.58+3*a+.174*x)*np.exp(-((h-107.84)/3.37)**2)*front
    dx = r-(6.74+.25*side)
    fold += front*np.exp(-((r-10.8)/3.43)**2)*(.117*np.sin(3.52*h-.82*x+2*np.sin(4*a))
         *np.exp(-((h-126.22-.67*dx)/2.56)**2))
    # Hold the back tuck inside the waistband.
    fold -= .414*np.maximum(0,-c)**2*np.clip((106.17-h)/1.77,0,1)
    x = x + (.225+fold)*u
    y = y - (.222+fold)*c
    return np.stack(np.broadcast_arrays(x+cx, y, z), -1)


def aperture(h):
    # Straight cut from the center point to the shoulders, easing into the neck.
    half = np.interp(h,[127.72,131.76,135.3,138.05,139.41,140.38,141.65,143,149],
                         [0,2.47,4.71,6.19,6.75,6.81,6.04,4.7,4.17])
    return np.arcsin(np.minimum(.999,half/sections(BODICE,h)[...,0]))


def tee(col, root, knit):
    collar = textile(True, binding=True)
    cotton = material('White  |  spun cotton','F7F4EE',.741,sheen=.261)
    heights = np.r_[np.linspace(101,127.72,196,endpoint=False),np.linspace(127.72,141.65,119)]
    h = heights[:,None]
    opening = aperture(h)
    a = opening+np.linspace(0,1,369)*(tau-2*opening)
    # Continuous grain across the center front, widening over the fullest
    # sections. Closing the front leaves a single point at the base of the V.
    wale = a+.018*np.sin(5*a+.17*h)+.009*np.sin(6*a+.34*h)
    wale += .038*np.sin(2*a)*np.maximum(np.cos(a),0)*np.exp(-((h-120.7)/6.26)**2)
    course = (h+.23*np.sin(a*4+.37*h)-.087*np.cos(6*a+.18*h))/3.22
    uv = np.stack([wale*27/tau,course],-1)
    panel = grid(col,'T-shirt  |  jersey body',torso(h,a),knit,cycle=False,uv=uv,parent=root)
    cloth = bmesh.new()
    cloth.from_mesh(panel.data)
    cloth.verts.ensure_lookup_table()
    ends = [cloth.verts[j*a.shape[1]+i] for j in np.flatnonzero(opening[:,0]==0)
            for i in (0,a.shape[1]-1)]
    bmesh.ops.remove_doubles(cloth,verts=ends,dist=.0001)
    cloth.to_mesh(panel.data)
    cloth.free()
    panel.data.update()
    lint(col,panel,cotton,5,173)
    shell(panel,.113)

    # One strip runs from the V along the right shoulder, around the back
    # of the neck and down the opposite side. Its ends meet at a miter.
    edge = np.linspace(127.72,141.65,152)
    alpha = aperture(edge)
    nape = np.linspace(alpha[-1],tau-alpha[-1],132)[1:-1]
    u = np.r_[alpha,nape,tau-alpha[::-1]][:,None]
    top = np.r_[edge,np.full(len(nape),edge[-1]),edge[::-1]][:,None]
    t = np.linspace(0,1,16)
    # Measure perpendicular width on the surface. A constant offset in
    # height spreads the trim several times too wide across the shoulder.
    path = torso(top,u)[:,0]
    tangent = np.gradient(path,axis=0)
    tangent /= np.linalg.norm(tangent,axis=-1,keepdims=True)
    guide = np.linspace(0,2.18,64)
    dh = 1.44+.31*np.exp(-((top-127.72)/1.46)**2)
    da = np.sin(u)*np.exp(-((top-134.61)/4.11)**4)*.129
    spans = torso(top-guide*dh,u+guide*da)
    widths = np.linalg.norm(np.cross(np.diff(spans,axis=1),tangent[:,None]),axis=2)
    widths = np.c_[np.zeros(len(path)),np.cumsum(widths,axis=1)]
    amount = np.array([np.interp(1.19*t,w,guide) for w in widths])
    for _ in range(12):
        amount[1:-1] = .25*(amount[:-2]+amount[2:])+.5*amount[1:-1]
    amount[[0,-1]] = amount[[0,-1]].mean(axis=0)
    h = top-dh*amount
    a = u+da*amount
    band = torso(h,a)
    turn = .075+.062*np.sin(np.pi*t)**.47+.041*np.exp(-((t-.102)/.105)**2)
    normal = np.cross(np.gradient(band,axis=1),np.gradient(band,axis=0))
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    normal[[0,-1]] = normal[[0,-1]].mean(axis=0)
    band += normal*turn[None,:,None]
    length = distance(band[:,7])[:,None]
    uv = np.stack(np.broadcast_arrays(length/2.61,t*.489),-1)
    rib = grid(col,'Mitered V-neck',band,collar,cycle=False,parent=root,uv=uv)
    stitches(col,'Neck topstitch',rib,band[:,-3],cotton,pitch=.239)
    stitches(col,'Miter stitch',rib,band[0],cotton,pitch=.18)
    lint(col,rib,cotton,9,175)
    shell(rib,.086,.022)


def necklace(col, root, gold):
    path = []
    for u in np.linspace(-1,1,135):
        h = 135.79+5.32*abs(u)**.92
        w = sections(BODICE,h)[0]
        a = np.arcsin((5.653*u-.71*(1-abs(u)))/w)
        path.append(shape(h,a)+(0,-.141,0))
    line(col,'Fine chain',path,.031,gold,parent=root,poly=True)
    loop = [path[-1],(8.94,-6.33,140.88),(9.08,-4.98,141.27),(8.42,-1.08,142.37),
            (4.05,2.52,143.64),(-1.68,1.29,144.4),(-2.31,-4.31,143.53),
            (-2.92,-6.46,142.74),path[0]]
    line(col,'Chain  |  clasp side',loop,.03,gold,parent=root)
    x,y,z = path[len(path)//2]
    ring(col,'Bail',(x,y-.08,z-.19),(.108,.169),.045,gold,(pi/2,0,0),root)
    flower = obj(col,'Gold flower pendant',at=(x,y-.49,z-.67),rot=(-.46,0,0),parent=root)
    for t in np.arange(6)*pi/3:
        oval(col,'Filigree',(sin(t)*.255,0,cos(t)*.255),(.104,.089,.185),gold,(0,t,0),flower,n=16)
    oval(col,'Center stone',(0,-.056,0),(.159,.091,.159),gold,parent=flower)


def skirt(col, root):
    navy = textile(False)
    seam = material('Tonal topstitch','303958',.68,grain=33,sheen=.19)
    wool = material('Navy  |  brushed tips','293250',.79,sheen=.33)
    waistband = obj(col, 'Skirt  |  waist', at=(-3.35,0,103.87),rot=(0,.116,0),parent=root)
    # The pressed band folds back inside at both edges. The pleats sit under
    # the lower lip. Small channels mark the two rows of topstitching.
    a = np.arange(192)*tau/192
    band = []
    for z,roll in [(-3.1,-.22),(-3.3,-.151),(-3.34,-.028),(-3.27,.049),
            (-3.14,.061),(-3.09,.018),(-3.04,-.009),(-2.98,.018),(-2.88,.04),
            (-2.13,.01),(-1.09,.01),(-.17,.023),(.004,.055),(.071,.009),
            (.116,-.009),(.187,.049),(.292,.048),(.38,-.02),(.37,-.168),(.243,-.231)]:
        ease = roll+.065*np.sin(5*a+z*.49)+.047*np.cos(12*a-z*.33)+.019*np.sin(32*a+z*.2)
        w,d = 13.427-.284*z+ease,10.989-.228*z+ease
        band.append(np.stack([w*np.sin(a),-d*np.cos(a),z+.036*np.sin(7*a)],-1))
    facing = grid(col,'Faced waistband',band,navy,sub=1,parent=waistband)
    serge_uv(facing,band)
    for row in (band[6],band[14]):
        stitches(col,'Waistband topstitch',facing,row,seam,closed=True)
    lint(col,facing,wool,5,641)
    shell(facing,.057)
    # One continuous folded surface. Each return goes back underneath the next
    # panel. Knife pleats open as the cloth clears the hips.
    sections_n = 30
    profile = [(-.48,-.42),(-.435,-.13),(-.39,0),(.24,.04),(.46,0),(.488,-.062),
               (.482,-.15),(.354,-.54),(.349,-.718),(.365,-.804),(.495,-.572)]
    rows = []
    for t in np.linspace(0,1,113):
        row = []
        w,d,cy = sections([(0,13.56,10.94,0),(.049,14.04,11.34,.018),(.23,16.78,12.46,.39),(.55,19.87,14.38,.89),
                           (1,24.13,16.21,1.28)],t)
        for i in range(sections_n):
            for arc, fold in profile:
                a = (i+arc+.135+.056*sin(3.4*t+i))*tau/sections_n
                a += t*(.042*sin(4*a+2*t)+.068*t+.022*sin(9*a+5*t))
                lift = t**2*(.68*sin(5*a+.22)+.4*sin(9*a+2*t)+.15*sin(16*a))
                ease = min(1,t/.126)**2
                wrinkles = .36*sin(13*a+5*t)*t + .234*sin(8*t+3*a)*ease
                # Compression near the bag spreads into shallower ridges
                # across the front. Keep adjacent returns on the same fold.
                roll = t-.52-.093*sin(3*a+.36)-.046*sin(8*a-2.6*t)
                crush = (.354*sin(31*roll)+.142*sin(56*roll+sin(a*7))) * np.exp(-(roll/.157)**2)
                wrinkles += crush*(.59-.49*sin(a))*(.54+.49*cos(a))
                wrinkles += .39*sin(19*t+6*a)*np.exp(-((t-.432)/.21)**2)*sin(a)**4
                # Individual panels bow between their pressed edges. Small
                # drag lines fan down from the point where the pleat opens.
                wave = .5+.5*cos(tau*(arc-.01))
                wrinkles += wave*(.069+.131*sin(5*a+5*t)+.071*sin(21*a-3*t))*ease
                wrinkles += .095*sin(29*a+9*t)*np.exp(-((t-.147)/.099)**2)
                wrinkles += .087*sin(13*a+46*t)*np.exp(-((t-.947)/.044)**2)
                rad = wrinkles+fold*(.417+1.17*t+.285*t*sin(6*a+1.12))
                rad -= .318*max(0,sin(a))**3*np.exp(-((t-.022)/.052)**2)
                rad -= .313*max(0,-sin(a))**21*np.exp(-((t-.236)/.137)**2)
                # Give the pleat returns space over the hip without moving
                # the waistband, the hem or the side against the bag.
                front = max(0,cos(a))
                hip = 1.08*np.exp(-((t-.523)/.213)**2)
                hip += .58*np.exp(-((t-.224)/.144)**2)*max(0,-sin(a))
                rad += hip*min(1.,t/.122)*min(1.,front*2.3)
                rad += .352*np.exp(-((t-.522)/.137)**2)*sin(a)**8
                x = (w+rad)*sin(a)
                y = cy-(d+rad)*cos(a)
                z = 101.37-23.48*t-.107*x*(1-.79*t)+lift
                row.append((x-3.49-t*3.15,y,z))
        rows.append(row)
    rows = np.asarray(rows[::-1])
    cloth = grid(col,'Thirty knife pleats',rows,navy,sub=1,parent=root)
    serge_uv(cloth,rows)
    stitches(col,'Hem topstitch',cloth,rows[4],seam,.298,.013,closed=True)
    lint(col,cloth,wool,8,329)
    shell(cloth,.118)


def build(parent,root,skin,gold,image):
    campus_form.build(parent,root,skin,image)
    knit = textile(True)
    tee_col = group('T-shirt  |  separate garment',parent)
    tee(tee_col,root,knit)
    necklace(group('Pendant and chain',parent),root,gold)
    skirt(group('Skirt  |  separate garment',parent),root)
    satchel(parent,root)
    return tee_col,knit


def satchel(parent, root):
    col = group('06   Shoulder bag', parent)
    leather = leather_finish('Fine black grain','1F2025')
    edge = material('Burnished edge','28262A',.333,grain=16)
    lining = material('Bag lining','322524',.732,grain=16)
    hardware = material('Pale brass','D1B684',.235,.869)
    bag = obj(col,'Structured shoulder bag',at=(-25.73,-.25,95.81),rot=(.081,.334,.215),parent=root)
    bag.scale.x = .73
    body = loft(col,'Gusset',[(0,3.62,11.56),(.27,4.38,12.17),(1.27,4.68,12.49),
                (4,4.86,12.36),(13,3.82,11.44),(18.69,2.14,10.55),(19.44,1.67,10.34),
                (19.56,1.63,10.25)],leather,n=72,caps=False,power=.49,parent=bag)
    shell(body,.19)
    loft(col,'Bound base',[(-.13,3.68,11.54),(.14,4.06,11.79),(.53,4.17,11.99)],
         leather,n=64,power=.46,parent=bag)
    loft(col,'Zipper inset',[(18.87,1.81,10.14),(19.36,1.53,10.08)],
         lining,power=.5,parent=bag)
    for side in (-1,1):
        # Trace a stitched seam on the evaluated leather, including its taper.
        bpy.context.view_layer.update()
        surface = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        path = []
        for z in np.linspace(.45,19.15,105):
            origin = Vector((side*15,-17,z))-body.location
            hit,pt,normal,_ = surface.ray_cast(origin,Vector((-side*15,17,0)))
            if not hit:
                raise RuntimeError('Lost contact with bag surface')
            path.append(tuple(body.location+pt+.018*normal))
        line(col,'Leather piping',path,.057,edge,parent=bag,poly=True)
        ring(col,'Handle ring',(0,side*10.63,20.69),(1.59,1.32),.171,hardware,(pi/2,0,0),bag)
        tube(col,'Ring tab',[(0,side*11.54,15.01,.569,.133),(0,side*11.42,16.84,.714,.204),
              (0,side*10.39,19.02,.717,.217),(0,side*10.64,19.81,.696,.262)],
              leather,parent=bag)
        oval(col,'Rivet',(0,side*11.65,16.14),(.217,.119,.218),hardware,parent=bag)
    bpy.context.view_layer.update()
    ends = [tuple(bag.matrix_local @ Vector((0,side*10.63,21.81))) for side in (-1,1)]
    path = [ends[0],(-16.58,-12.84,118.6),(-16.68,-13.44,122.48),(-14.57,-11.52,130.88),
            (-12.87,-9.11,138.34),(-11.65,-7.57,142.08),(-11.4,-2.1,143.63),
            (-11.54,1.18,143.22),(-12.16,5.55,141.48),(-13.37,9.74,136.91),
            (-16.12,10.1,128.48),(-18.43,10.86,121.65),ends[1]]
    points = sample(path,np.linspace(0,1,137))
    band = np.array([points+(dx,0,0) for dx in np.linspace(-.922,.922,5)]).transpose(1,0,2)
    shell(grid(col,'Strap',band,leather,cycle=False,sub=1,parent=root),.204,.048)
    for s in (-1,1):
        line(col,'Edge paint',points+(.881*s,0,0),.047,edge,parent=root,poly=True)
        line(col,'Saddle stitch',points+(.71*s,-.045,.025),.027,edge,parent=root,poly=True)
    for z in (18.16,19.31):
        ring(col,'Keeper',(0,-10.8,z),(.953,.452),.086,hardware,parent=bag)
    tube(col,'Folded strap tab',[(*p,w,.219) for p,w in zip(points[:8],[.814,.929,.941,.941,.92,.92,.92,.72])],
         leather,parent=root)
    ring(col,'Zip pull',(.173,-11.55,17.67),(.291,1.32),.112,hardware,(pi/2,0,-.21),bag)
