"""A small test arena made in Blender.
In Blender:    Scripting tab > Open > arena.py > Run
In a terminal: blender -b -P arena.py
"""
import math
import os
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)


def paint(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb, 1)
    return m


WOOD, RED, GREEN = paint('wood', (.55, .33, .15)), paint('red', (.8, .1, .1)), paint('green', (.1, .6, .2))


def finish(name, mat):
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    # Apply rotation and scale, or the model changes size in Gazebo
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def box(name, size, loc, mat, pitch=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, pitch, 0))
    bpy.context.object.scale = size
    finish(name, mat)


# Walls: a 4 m x 4 m room, origin in the middle, floor at z = 0
for i, (sx, sy, x, y) in enumerate([(4.1, .1, 0, 2), (4.1, .1, 0, -2), (.1, 4.1, 2, 0), (.1, 4.1, -2, 0)]):
    box('wall%d' % i, (sx, sy, .4), (x, y, .2), WOOD)
box('ramp', (.8, .6, .02), (1.2, 0, .05), GREEN, math.radians(-8))
for i, (x, y) in enumerate([(0, 1.2), (-1.1, .6), (-.6, -1.2)]):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.12, depth=.4, location=(x, y, .2))
    finish('barrel%d' % i, RED)

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'meshes', 'arena.dae')
bpy.ops.wm.collada_export(filepath=out)
print('saved', out)
