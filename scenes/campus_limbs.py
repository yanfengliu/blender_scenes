"""Sleeves, posed arms, hands, legs and heeled ankle boots in centimeters."""
from math import pi, tau
import bpy
import numpy as np
import campus_hands
from campus_mesh import (attribute, contact, group, grid, leather_finish, line, loft, material, obj, oval,
                         ring, sections, shell)
from campus_textiles import stitches, lint


DESK_HEIGHT = 82.47


def sleeves(col, root, knit):
    # Shoulder heads are eased into the bodice. The lower band flares slightly.
    cotton = bpy.data.materials['White  |  spun cotton']
    for side in (-1, 1):
        table = [(0,2.1,3.32),(.054,3.86,5.08),(.173,4.92,6.39),(.29,5.21,6.61),
                 (.61,4.98,6.26),(.94,4.82,5.61),(1,4.91,5.67)]
        if side < 0:
            start,end = [-11.73,-1.59,142.71],[-18.21,-1.83,127.84]
        else:
            start,end = [16.36,-1.27,137.42],[16.71,-.87,119.96]
        t = np.linspace(0,1,121)[:,None]
        a = np.linspace(-pi,pi,193)
        w,d = np.moveaxis(sections(table,t),-1,0)
        center = (1-t)*np.array(start)+t*np.array(end)
        wrinkles = (.174*np.sin(9*a+t*3)+.093*np.sin(17*a-1.07*t))*np.sin(pi*t)**.4
        wrinkles += .33*np.cos(34*t+2*np.sin(a))*np.maximum(0,-np.sin(a)*side)**6
        wrinkles += .191*np.sin(22*t+6*a+.71*np.sin(a*5))*np.sin(t*pi)**2*np.maximum(0,np.cos(a))
        # Drag from the armhole diminishes toward the coverstitched hem.
        drag = t-.74+side*.154*np.sin(a)+.064*np.cos(2*a)
        wrinkles += (.151*np.exp(-(drag/.059)**2)-.09*np.exp(-((drag-.054)/.026)**2))*np.maximum(0,np.cos(a))**2
        wrinkles += .056*np.sin(16*a+.3*side)*np.exp(-((t-.87)/.131)**2)
        wrinkles += .062*np.exp(-((t-.962)/.035)**2)-.045*np.exp(-((t-.923)/.011)**2)
        w += .29*np.sin(t*pi)**.55
        room = (.295 if side<0 else .234)*np.exp(-((t-.79)/.248)**2)
        w += room
        d += room
        x = center[:,0:1]+(w+wrinkles)*np.sin(a)
        y = center[:,1:2]-(d+wrinkles)*np.cos(a)
        z = center[:,2:3]+np.sin(a)*((-1.37 if side<0 else 1.04)*t+.34*side)
        coords = np.stack([x,y,z],-1)
        uv = np.stack(np.broadcast_arrays(a*11/tau+.029*np.sin(6*t+3*a),
                                           -t*5.18+.034*np.sin(3*a+t*2.6)),-1)
        sleeve = grid(col,'Short sleeve',coords[::-1],knit,cycle=False,uv=uv[::-1],parent=root)
        for idx in (-10,-7):
            stitches(col,'Coverstitch',sleeve,coords[idx,:-1],cotton,.242,.015,closed=True)
        lint(col,sleeve,cotton,6,418+side)
        shell(sleeve,.137,.036)
        # Close the small crown of the sleeve under the shoulder seam.
        grid(col,'Sleeve cap',[coords[0,:-1],coords[0,:-1]*.34+.66*np.array(start)],
             knit,caps=False,parent=root)
        oval(col,'Shoulder seam',start,(2.14,3.39,.341),knit,parent=root)


def arm(col, root, side, skin, nail):
    # Coordinates follow the two different weight paths from shoulder to wrist.
    if side < 0:
        path = [(-16.42,-1.84,132.6,3.78,4.27),(-18.53,-1.78,126.44,4.13,4.78),
                (-20.89,-1.44,119,4.03,4.66),(-23.03,-1.19,113.41,3.48,3.99),
                (-24.86,-1.02,109,3.35,3.76),(-27.13,-.79,105.77,3.73,3.98)]
        path = [(x-2.84*np.exp(-((z-110)/12.8)**2),y+1.31*np.exp(-((z-121)/6.)**2),z,w,d)
                for x,y,z,w,d in path]
        path += [(-31.34,.39,100.15,3.32,3.62),(-32.74,1.89,94.48,2.63,3.05),
                 (-33.88,3.32,90.86,1.91,2.59),(-34.65,4.13,89.31,1.77,2.51),
                 (-36.47,5.52,87.11,1.57,2.42)]
    else:
        path = [(17.28,-1.02,126,4.03,4.45),(16.79,-.85,119.8,4.26,4.95),
                (15.38,.24,115.06,3.98,4.29),(13.94,1.77,108.07,3.57,3.97),
                (13.87,2.41,105.14,3.66,3.91),(14.13,3.21,101.91,3.83,4.08),
                (14.84,5.1,96.26,3.18,3.54)]
        path = [(x+.75*np.exp(-((z-84)/9.75)**2),y+6.22*np.exp(-((z-84)/13.71)**2),z,w,d)
                for x,y,z,w,d in path]
        path += [(17.38,11.58,89.81,2.29,3.07),(18.43,12.73,86.37,1.86,2.64),
                 (18.85,13.13,84.44,1.67,2.49)]
    campus_hands.arm(col,root,side,skin,nail,path,DESK_HEIGHT)


def arms(parent,root,skin,tee_col,knit):
    col = group('04   Arms and hands',parent)
    nail = material('Rosewater  |  nails','DDA19B',.298)
    pigment = nail.node_tree.nodes.new('ShaderNodeAttribute')
    pigment.attribute_name = 'Nail bed'
    pigment.location = (-376,120)
    plate = nail.node_tree.nodes['Principled BSDF'].inputs
    nail.node_tree.links.new(pigment.outputs['Color'],plate['Base Color'])
    plate['Coat Weight'].default_value = .184
    plate['Coat Roughness'].default_value = .221
    sleeves(tee_col,root,knit)
    for s in (-1,1):
        arm(col,root,s,skin,nail)


def boot(col,root,side,x,y,angle,leather,rubber,stitch,brass):
    shoe = obj(col,'Ankle boot',at=(x,y,0),rot=(0,0,angle),parent=root)
    # Lift the rear of the shoe above the instep, leaving the toe and the
    # rubber heel cap in contact with the floor.
    def rise(v):
        t = np.clip((v+10.25)/12.05,0,1)
        return 6.14*t*t*(3-2*t)
    a = np.arange(72)*tau/72
    def section(rx,ry,cy,z,amount):
        sy = cy-ry*np.sign(np.cos(a))*abs(np.cos(a))**.799
        sx = rx*np.sin(a)*(1-.189*np.cos(a)**2+.089*np.cos(a))
        sx += side*.268*np.exp(-((sy+4)/3.86)**2)
        return np.stack((sx,sy,z+amount*rise(sy)),-1)
    sole = [section(4.64*k,12.79*k,-6.19,z,1) for k,z in
            ((.87,0),(.95,0),(.997,.013),(1,.1),(1,.76),(.992,.924),(.95,.951))]
    grid(col,'Leather sole',sole,rubber,caps=True,sub=1,parent=shoe)
    rows = [section(*p) for p in [
            (4.46,12.53,-6.19,.795,1),(4.51,12.52,-6.19,1.13,1),
            (4.56,12.52,-6.16,2.27,1),(4.47,12.17,-5.98,3.18,1),
            (4.32,10.81,-4.84,3.99,1),(4.12,8.23,-2.23,4.38,.99),
            (3.91,6.41,-.73,7.07,.633),(3.94,5.82,-.22,9.98,.425),
            (4.22,5.52,-.19,12.47,.101),(3.99,5.36,-.1,13.59,.04),
            (4.32,5.31,-.05,14.23,0),(4.07,5.27,-.07,15.16,0),
            (4.21,5.51,0,18.2,0),(4.47,5.73,0,22.55,0),(4.49,5.74,0,22.72,0)]]
    # Shallow flex creases across the instep and a pieced heel counter.
    for j,row in enumerate(rows):
        row[:,1] += .32*np.cos(a)**5*np.sin(j*2.47+1.84*np.sin(a))*np.exp(-((j-9)/2.64)**2)
    shell(grid(col,'Boot upper',rows,leather,sub=2,parent=shoe),.174)
    for row in (rows[-1],sole[-2]):
        line(col,'Welt',row,.078,stitch,loop=True,poly=True,parent=shoe)
    loft(col,'Stacked heel',[(.2,1.31,1.66,0,3.4),(.81,1.37,1.7,0,3.4),
         (4.67,1.77,2.11,0,3.42),(5.73,2.36,2.63,0,3.28),(6.24,2.91,3.04,0,3.13),
         (6.51,2.94,3.17,0,3.1)],leather,parent=shoe,power=.65)
    loft(col,'Heel cap',[(0,1.31,1.67,0,3.4),(.03,1.33,1.67,0,3.4),
         (.39,1.39,1.71,0,3.4),(.486,1.35,1.68,0,3.4)],rubber,parent=shoe,power=.65)
    for sign in (-1,1):
        pts = [(4.23*sign,-6.93,2.27),(4.04*sign,-4.18,6.35),
               (4.01*sign,-1.14,12.1),(4.09*sign,-.62,16.8),(4.47*sign,-.38,22.69)]
        line(col,'Side seam',pts,.062,stitch,parent=shoe)
        line(col,'Piped quarter',[(x*.99,y-.28,z+.091) for x,y,z in pts],.035,stitch,parent=shoe)
    line(col,'Topstitch',rows[-1]-(0,0,.41),.048,stitch,loop=True,poly=True,parent=shoe)
    line(col,'Heel back seam',[(0,row[36,1]+.021,row[36,2]) for row in rows],.057,stitch,parent=shoe)
    ring(col,'Zip pull',(-4.6*side,-.4,21.58),(.26,.563),.076,brass,(pi/2,0,pi/2),shoe)


def legs(parent,root,skin):
    col = group('05   Legs and footwear',parent)
    leather = leather_finish('Boots  |  polished espresso','2D2021',polished=True)
    rubber = material('Rubber','131115',.52)
    stitch = material('Welt cord','392C2B',.406)
    brass = material('Antique brass','AB7E4D',.379,.77)
    leg_skin = skin.copy()
    leg_skin.name = 'Legs  |  warm knees'
    tree = leg_skin.node_tree
    layer = tree.nodes.new('ShaderNodeAttribute')
    layer.attribute_name = 'Warmth'
    layer.location = (-571,836)
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.location = (-222,583)
    mix.inputs[2].default_value = (.931,.776,.715,1)
    color_input = tree.nodes['Principled BSDF'].inputs['Base Color']
    tree.links.new(color_input.links[0].from_socket,mix.inputs[1])
    tree.links.new(layer.outputs['Fac'],mix.inputs[0])
    tree.links.new(mix.outputs[0],color_input)
    contact(leg_skin,5.7,.36)
    # Carry the weight on the forward foot, tucked under the high hip. The
    # other foot steps back and its knee releases toward the viewer.
    # Height, half width, depth, forward offset from shin or thigh axis.
    profile = [(14,3.03,4.07,0), (19,3.24,4.21,.05), (23,3.56,4.56,.1),
               (28,3.93,5.08,-.18), (33,4.68,5.95,-.63),
               (37,5.12,6.28,-.78), (41,5.14,5.94,-.51),
               (46.1,4.61,5.22,-.04), (49.9,4.99,5.52,.08),
               (53.3,5.18,5.82,.06), (59.5,6.12,6.98,.09),
               (67.1,7.41,8.39,.16), (76.5,8.35,9.53,.16),
               (82.5,8.46,10.01,.02), (87,7.99,9.57,0), (92.54,7.25,9.02,0)]
    # The body continues down the thighs to the bound edge at 82 cm.
    # Finish each leg just inside that edge, preserving the sampled rings.
    z = np.linspace(14,92.54,231)
    z = z[z<84,None]
    a = np.arange(112)*tau/112
    w,d,offset = np.moveaxis(sections(profile,z),-1,0)
    def bell(center,width):
        return np.exp(-((z-center)/width)**2)

    # Each boot, ankle, kneecap and hip share one forward direction. The hip
    # anchors follow the pelvis under the tilted waistband.
    for side,foot,hip,angle,flex in [
            (-1,(-12.06,-4.12),(-13.83,-.69),-.231,2.39),
            (1,(4.91,12.09),(2.29,.53),.091,8.42)]:
        lateral = np.array([np.cos(angle),np.sin(angle)])
        forward = np.array([np.sin(angle),-np.cos(angle)])
        ankle = np.asarray(foot)
        top = np.asarray(hip)
        knee = .535*ankle+.465*top + flex*forward - side*.31*lateral
        # Keep the shin nearly straight between the boot and the patella.
        # A single cubic between these two level tangents bowed the shin.
        shin = knee-ankle
        center = sections([(14,*ankle),(21,*ankle),
                           (26,*(ankle+.157*shin)),(44,*(ankle+.802*shin)),(50.7,*knee),
                           (80,*(top+side*.41*lateral)),(92.54,*top)],z[:,0])
        inner = np.maximum(0,-side*np.sin(a))
        outer = np.maximum(0,side*np.sin(a))
        front = np.maximum(0,np.cos(a))
        # Higher outer calf, teardrop above the inner knee, shallow hollows
        # either side of the patella and a fine anterior shin ridge.
        u = w*np.sin(a)
        u += side*(.362*bell(40.27,4.09)+.43*bell(62,7.6))*outer**4
        u -= side*(.618*bell(54.62,3.25)+.547*bell(35.57,4.46))*inner**4
        u -= side*.32*bell(72.15,7.45)*inner**3
        v = d*np.cos(a)+offset
        v += .47*bell(50.58,2.83)*front**7
        v -= .27*bell(50.1,2.48)*np.exp(-((abs(np.sin(a))-.53)/.22)**2)*front
        v -= .081*bell(48.07,.98)*front**10
        v += .26*bell(53.81,2.15)*inner**2*front
        v += .185*bell(37.32,8.31)*np.exp(-((np.sin(a)+side*.18)/.24)**2)*front
        v += .25*bell(49.86,1.27)*np.maximum(0,-np.cos(a))**4
        # A soft diamond behind the relaxed knee and the two unequal heads
        # of the calf interrupt the otherwise cylindrical silhouette.
        rear = np.maximum(0,-np.cos(a))
        v += (.22+.031*flex)*bell(50.1,1.47)*rear**9
        v -= rear**2*(.382*bell(38.16,5.1)*inner + .229*bell(40.5,4.23)*outer)
        v -= .117*bell(53.14,1.27)*front**9
        v += .18*bell(60.6,5.73)*front**4*outer
        xy = center[:,None,:]+u[...,None]*lateral+v[...,None]*forward
        # The top ring follows the sewn band, independent of foot rotation.
        fade = np.clip((z-69)/11,0,1)
        blend = fade*fade*(3-2*fade)
        neutral = .092 if side>0 else -.062
        cross = np.array([np.cos(neutral),np.sin(neutral)])
        ahead = np.array([np.sin(neutral),-np.cos(neutral)])
        band = top+side*.41*cross+u[...,None]*cross+v[...,None]*ahead
        xy += blend[...,None]*(band-xy)
        # Ease the upper inner thighs into a small contact patch without
        # letting one mesh pass through the other beneath the hem.
        mid = -.5*(14.74-2.94)+.13*bell(88,10)
        margin = (xy[:,:,0]-mid)*side
        xy[:,:,0] += side*.31*np.logaddexp(0,(.034-margin)/.31)
        join = np.clip((z-82.27)/1.57,0,1)**2
        xy += .07*join[...,None]*(center[:,None,:]-xy)
        xyz = np.dstack((xy,np.broadcast_to(z,u.shape)))
        leg = grid(col,'Leg',xyz,leg_skin,caps=True,parent=root)
        color = bell(50.7,3.75)*(.23+.72*front**2)+.23*bell(47.94,1.02)*front
        color += .23*bell(35,7.45)*np.abs(np.sin(a))+.24*bell(66,8.3)*inner**2
        attribute(leg,'Warmth',color)
        boot(col,root,side,*foot,angle,leather,rubber,stitch,brass)
