"""Seminar room in warm maple, aluminum and plaster, with a weekly timetable."""
from math import pi, sin, cos, tau
from pathlib import Path
from random import Random

import bpy
import numpy as np

from campus_mesh import box, contact, finish, mesh, group, line, loft, material, obj, oval, rgb, ring
from campus_limbs import DESK_HEIGHT


def mottled(name, low, high, scale, rough, *, wood=False):
    mat = material(name,high,rough,grain=5)
    nodes, wire = mat.node_tree.nodes, mat.node_tree.links.new
    coord = nodes.new('ShaderNodeTexCoord')
    stretch = nodes.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = scale
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1
    noise.inputs['Detail'].default_value = 5
    noise.inputs['Roughness'].default_value = .66
    mix = nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = rgb(low)
    mix.inputs[2].default_value = rgb(high)
    for i,node in enumerate((coord,stretch,noise,mix)):
        node.location = (-1210+262*i,424)
    wire(coord.outputs['Object'],stretch.inputs[0])
    wire(stretch.outputs[0],noise.inputs['Vector'])
    wire(noise.outputs['Fac'],mix.inputs[0])
    wire(mix.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    # Follow the grain with shallow relief and vary the finish at the
    # same scale. Keep the finer wear of the varnish independent.
    if wood:
        noise.inputs['Distortion'].default_value = .165
        noise.inputs['Roughness'].default_value = .56
    height = nodes.new('ShaderNodeBump')
    height.label,height.location = ('Wood fibers' if wood else 'Surface relief'),(-281,-189)
    height.inputs['Strength'].default_value = .3 if wood else .21
    height.inputs['Distance'].default_value = .017 if wood else .024
    normal = nodes['Principled BSDF'].inputs['Normal']
    old = normal.links[0].from_node
    old.location = (-570,-318)
    old.inputs['Distance'].default_value = .009
    wire(old.outputs[0],height.inputs['Normal'])
    wire(noise.outputs['Fac'],height.inputs['Height'])
    wire(height.outputs[0],normal)
    finish(mat,noise.outputs['Fac'],rough-.119,rough+.119,.145 if wood else 0)
    mix.location = (-394,698)
    return mat


def desks(col):
    oak = mottled('Quarter sawn maple','66371B','DFAC6D',(.039,2.16,4.36),.414,wood=True)
    binding = mottled('Edgeband','81502F','BB8457',(.066,1.23,6.34),.469,wood=True)
    contact(oak,3.5,.38)
    steel = material('Brushed steel','999C9C',.336,.693,grain=17)
    black = mottled('Chair shell','111722','2D3541',(.53,.53,.53),.411)
    foot = material('Rubber feet','373637',.605)
    def table(x,y,z,angle):
        desk = obj(col,'Seminar desk',at=(x,y,0),rot=(0,0,angle))
        box(col,'Maple top',(0,0,z-1.26),(88,47,2.52),oak,1.19,parent=desk)
        box(col,'Veneer edge',(0,0,z-1.73),(88.018,47.018,.677),binding,.321,parent=desk)
        box(col,'Modesty rail',(0,19,z-9.5),(78,2.45,13.87),steel,.68,parent=desk)
        for s in (-1,1):
            box(col,'Rail',(0,19*s,z-4.31),(79.12,2.77,3.64),steel,.49,parent=desk)
            for t in (-1,1):
                line(col,'Tubular leg',[(38*s,18*t,1.51),(38*s,18*t,z-3.06)],1.39,steel,parent=desk)
                for level in (3.03,z-6.91):
                    ring(col,'Ferrule',(38*s,18*t,level),(1.39,1.39),.11,steel,parent=desk)
                loft(col,'Glide',[(0,1.59,1.59,38*s,18*t),(.19,1.62,1.62,38*s,18*t),
                     (2.5,1.58,1.58,38*s,18*t),(2.56,1.53,1.53,38*s,18*t)],foot,parent=desk,n=20)
            for u in (-1,1):
                oval(col,'Rail fastener',(34.22*u,20.42*s,z-4.13),(.423,.116,.423),steel,parent=desk)
        return desk

    def chair(x,y,angle):
        seat = obj(col,'Chair',at=(x,y,0),rot=(0,0,angle))
        box(col,'Moulded seat',(0,0,47),(42,40,5.26),black,2.54,parent=seat)
        back = box(col,'Back rest',(0,20,83),(42.6,5.53,23.13),black,2.67,(-.095,0,0),seat)
        back.modifiers['Rolled edges'].segments = 8
        # Press the backrest into a shallow curve around the occupant.
        sub = back.modifiers.new('Horizontal sections','SUBSURF')
        sub.subdivision_type = 'SIMPLE'
        sub.levels = sub.render_levels = 4
        bend = back.modifiers.new('Moulded back','SIMPLE_DEFORM')
        bend.deform_method = 'BEND'
        bend.deform_axis = 'Z'
        bend.angle = -.437
        for s in (-1,1):
            line(col,'Chrome rail',[(17*s,-19,1.19),(17*s,-17,42),(17*s,-13,44),
                (17*s,14,44),(17*s,17.56,42),(17*s,21,1.23)],1.18,steel,parent=seat)
            line(col,'Seat back post',[(17*s,16.84,40),(17*s,17.72,59),
                 (17*s,20.1,83.84)],1.13,steel,parent=seat)
            for d in (-19,21):
                box(col,'Rubber tip',(17*s,d,1.25),(2.69,2.68,2.52),foot,.61,parent=seat)

    table(-16.66,37.75,DESK_HEIGHT,.389)
    chair(26.5,65,-.273)
    chair(-63,59,.123)
    rear = table(58.52,123,83.22,-.154)
    chair(52.47,150.21,-.064)
    table(-96,134.49,79.37,.27)
    chair(-78.71,153,.24)
    pages = material('Page edges','F8F0DD',.731)
    detail = material('Page shadow','A5937E',.78)
    covers = [material('Book cloth',code,.578) for code in ('40506B','D8CEBF','779092','854643')]
    for i in range(4):
        book = obj(col,'Reference book',at=(-14+i*.62,-3,83.22+2.59*i),rot=(0,0,.309-.086*i),parent=rear)
        box(col,'Pages',(0,0,1.3),(16.69,22,2.29),pages,.079,parent=book)
        for z in (.43,.87,1.43,1.58,2.07):
            box(col,'Signatures',(0,-11.014,z),(16.61,.028,.024),detail,0,parent=book)
        for z in (.09,2.499):
            box(col,'Cloth cover',(0,0,z),(17.15,22.38,.178),covers[i],.077,parent=book)
        box(col,'Spine',(-8.51,0,1.3),(.311,22.38,2.51),covers[i],.1,parent=book)
    rose = material('Enamel  |  dusty rose','EBACB6',.32,.163)
    bottle = obj(col,'Insulated mug',at=(3.02,-4,83.22),parent=rear)
    loft(col,'Bottle',[(0,3.22,3.22),(.66,3.83,3.83),(16.84,3.82,3.82),
         (17.46,3.58,3.58),(18.43,3.22,3.22),(18.61,3.21,3.21)],rose,parent=bottle)
    for z,r,m in ((18.37,3.21,steel),(19.22,3.19,rose),(20.04,2.92,black)):
        loft(col,'Threaded cap',[(z,r,r),(z+.08,r+.1,r+.1),(z+.83,r,r),(z+.95,r-.05,r-.05)],m,parent=bottle)


def schedule(col,metal,white):
    marker = material('Dry erase marker','25313A')
    board = obj(col,'Weekly schedule',at=(-33.7,198,173.24),rot=(0,-.036,-.045))
    box(col,'Aluminum frame',(0,0,0),(45.62,1.76,53.55),metal,.78,parent=board)
    box(col,'Whiteboard',(0,-.932,0),(44.32,.45,52.23),white,.2,parent=board)
    box(col,'Pen rest',(0,-2,-26.61),(44,3.71,.71),metal,.27,parent=board)
    for s in (-1,1):
        for t in (-1,1):
            box(col,'Corner',(s*21.99,-.61,t*25.84),(2.23,1.66,2.28),marker,.51,parent=board)
    for i in range(3):
        line(col,'Marker',[(-19+i*9,-2.41,-25.72),(-11+i*9,-2.41,-25.72)],.491,
             [white,marker,metal][i],parent=board)
    # Convert the Japanese lettering to mesh so the file needs no system font.
    font = next(Path('/System/Library/Fonts').glob('* W3.ttc'), None)
    label = bpy.data.fonts.load(str(font)) if font else bpy.data.fonts[0]
    text = bpy.data.curves.new('Timetable lettering','FONT')
    text.font = label
    text.body = ('今週の予定\n\n月：講義\n火：ゼミ\n水：レポート〆切\n木：図書館\n金：アルバイト'
                 if font else 'This week\n\nMon   Lecture\nTue   Seminar\nWed   Paper due\nThu   Library\nFri    Work')
    text.size = 5.16
    text.space_line = 1.053
    text.offset = .061
    text.materials.append(marker)
    letters = obj(col,'Monday to Friday',text,at=(-18.21,-1.24,18.42),rot=(pi/2,0,0),parent=board)
    bpy.context.view_layer.update()
    data = bpy.data.meshes.new_from_object(letters.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj(col,'Weekly notes',data,letters.location,letters.rotation_euler,board)
    bpy.data.objects.remove(letters,do_unlink=True)
    bpy.data.curves.remove(text)
    if font:
        bpy.data.fonts.remove(label)
    line(col,'Underline',[(-18,-1.31,16.72),(-1,-1.31,16.92),(4,-1.31,16.58)],.09,marker,parent=board)
    rng = Random(308)
    pink = material('Rose stationery','F2B4BB')
    green = material('Green magnets','3E7555')
    for i,(x,y,z,w,h) in enumerate([(-48,199.86,134,14.6,23.1),(-32,199.85,138,11.9,18.62),
                                    (-14,196.03,160,12,17),(-9.76,195.6,165,9.5,15.9)]):
        page = obj(col,'Notice',at=(x,y,z),rot=(0,rng.uniform(-.12,.12),0))
        box(col,'Paper',(0,0,0),(w,.12,h),pink if i==1 else white,.03,parent=page)
        oval(col,'Magnet',(0,-.26,h*.45),(.58,.321,.58),green,parent=page)
        for j in range(13):
            start = -w*.415
            for k in range(1 if j==0 else rng.randint(2,4)):
                width = w*rng.uniform(.125,.254) if j else w*.542
                if start+width>w*.428:
                    break
                box(col,'Print',(start+width/2,-.085,h*(.34-j*.055)),(width,.015,.437 if not j else .167),
                    marker,0,parent=page)
                start += width+.34


def window(col,metal,white):
    plant = material('New leaves','6D893F',.59)
    stem = material('Rosemary','364F29')
    light = material('Haze','DFF4FF')
    p = light.node_tree.nodes['Principled BSDF'].inputs
    p['Emission Color'].default_value = rgb('F2F8FF')
    p['Emission Strength'].default_value = 3.83
    box(col,'Bright sky',(-178,374,166),(306,2,319),light)
    box(col,'Sill',(-121,194,110),(122,22.47,3.61),white,.29)
    for x in (-63.49,-68.81,-128.48,-179.19):
        box(col,'Mullion',(x,198.48,174.1),(3.7,9.13,128.3),metal,.41)
        box(col,'Frame',(x+.51,193.1,174.1),(2.86,1.92,128.29),white,.32)
    box(col,'Latch',(-67.36,190.77,164.6),(1.37,2.39,16.5),metal,.47)
    pot = material('Stoneware','ADA79A',.62)
    loft(col,'Sill planter',[(111.8,3.3,3.3,-76.6,189.22),(113,3.81,3.81,-76.6,189.22),
        (120.26,4.76,4.76,-76.6,189.22),(120.48,4.74,4.74,-76.6,189.22)],pot)
    rng = Random(911)
    for j in range(19):
        a = tau*j/19
        x,y,z = -76.6+9.61*sin(a),189.22+6.17*cos(a),rng.uniform(120.68,131)
        line(col,'Stem',[(-76.6,189.22,119.72),(-76.6+5.1*sin(a),189.22+3.6*cos(a),z+.76),(x,y,z)],.067,stem)
        oval(col,'Leaf',(x,y,z),(1.14,.31,2.13),plant,(a,1.18,sin(a)),n=12)
    # Soft out-of-focus foliage beyond the open window.
    greens = [material('Tree canopy',c,.71) for c in ('689456','9BBA63','C8D485','537248','A8BC84')]
    # Group leaves on rising boughs at different depths. Transmitted daylight
    # through the thin blades keeps the canopy bright beside the room.
    for mat in greens:
        inputs = mat.node_tree.nodes['Principled BSDF'].inputs
        inputs['Emission Color'].default_value = mat.diffuse_color
        inputs['Emission Strength'].default_value = .721
        verts, faces = [], []
        for i in range(108):
            x0 = rng.uniform(-215,-72)
            z0 = 119 + 28*cos(x0*.071) + 20*sin(x0*.035)
            point = np.array([x0,rng.uniform(280,361),rng.uniform(z0-77,z0+27)])
            for j in range(68):
                c = point + np.array([rng.gauss(0,7),rng.gauss(0,6),rng.gauss(0,5.4)])
                a = rng.uniform(0,tau)
                x = np.array((cos(a),.29,sin(a)))*rng.uniform(.86,2.45)
                y = np.array((-sin(a),rng.uniform(-1.7,1.61),cos(a)))*rng.uniform(.36,1.03)
                base = len(verts)
                verts.extend([c-x,c-.5*x-.81*y,c+.33*x-y,c+x,c+.33*x+y,c-.5*x+.81*y])
                faces.append(tuple(range(base,base+6)))
        mesh(col,'Maple branches',verts,faces,mat,smooth=False)


def build():
    floor = group('Ground')
    tile = mottled('Warm gray linoleum','585657','938F88',(1.71,1.71,1.71),.472)
    contact(tile,8.4,.44)
    box(floor,'Floor',(0,0,-1.08),(2200,2200,2.16),tile,0)
    col = group('Seminar room')
    plaster = mottled('Warm plaster','BFB4A5','DCD6CA',(.071,.086,.064),.827)
    white = material('Enamel','E6E6DF',.426)
    metal = material('Aluminum','999B98',.396,.45)
    for x,z,w,h in ((153,156,429,320),(-274,156,190,320),(-120.5,54,119,112),(-120.5,278,119,80)):
        box(col,'Window wall',(x,205,z),(w,10,h),plaster,.03)
    box(col,'Skirting board',(0,198,4.57),(744,2.47,9.14),metal)
    window(col,metal,white)
    schedule(col,metal,white)
    desks(col)
