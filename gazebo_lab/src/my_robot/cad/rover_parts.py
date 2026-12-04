"""Rover: three printable parts from one list of dimensions (all in mm).

In FreeCAD:    Macro > Macros... > open this file > Execute
In a terminal: freecadcmd rover_parts.py
Writes STL (print and simulate) and STEP (open in Fusion 360) to ../meshes
"""
import os
import FreeCAD as App
import Part
import MeshPart
from FreeCAD import Vector as V

# ---- change these, run again, and every part updates ----
LENGTH, WIDTH, HEIGHT = 160, 110, 40   # chassis box
WALL = 2                               # wall and floor thickness
AXLE_X = 120                           # back edge to wheel axle
WHEEL_R, WHEEL_W = 33, 20              # wheel radius and width
SHAFT_D, SHAFT_FLAT = 5.6, 3.9         # TT motor shaft + 0.2 mm clearance
MOTOR_HOLE = 10                        # hole in the side wall for the shaft
SCREW = 3.2                            # M3 clearance hole
MOUNT = 30                             # lid holes for cad/lidar_mount.py, at (+-30, +-30)

# Origin of the chassis = middle of the wheel axle (this becomes base_link)
X0, Y0, Z0 = -AXLE_X, -WIDTH / 2, -HEIGHT / 2
POSTS = [(x, y) for x in (X0 + 6, X0 + LENGTH - 6) for y in (Y0 + 6, -Y0 - 6)]


def chassis():
    box = Part.makeBox(LENGTH, WIDTH, HEIGHT, V(X0, Y0, Z0))
    room = Part.makeBox(LENGTH - 2 * WALL, WIDTH - 2 * WALL, HEIGHT,
                        V(X0 + WALL, Y0 + WALL, Z0 + WALL))
    body = box.cut(room)
    for x, y in POSTS:                                   # posts for the lid screws
        body = body.fuse(Part.makeCylinder(5, HEIGHT, V(x, y, Z0)))
    for x, y in POSTS:
        body = body.cut(Part.makeCylinder(1.4, 15, V(x, y, -Z0 - 15)))
    shaft = Part.makeCylinder(MOTOR_HOLE / 2, WIDTH + 2, V(0, Y0 - 1, 0), V(0, 1, 0))
    return body.cut(shaft).removeSplitter()


def lid():                                               # origin: centre, underside
    plate = Part.makeBox(LENGTH, WIDTH, WALL, V(-LENGTH / 2, Y0, 0))
    for x, y in POSTS:
        plate = plate.cut(Part.makeCylinder(SCREW / 2, WALL, V(x - X0 - LENGTH / 2, y, 0)))
    for x in (-MOUNT, MOUNT):
        for y in (-MOUNT, MOUNT):
            plate = plate.cut(Part.makeCylinder(SCREW / 2, WALL, V(x, y, 0)))
    return plate.cut(Part.makeCylinder(8, WALL, V(0, 0, 0)))   # cable hole


def wheel():                                             # axis along z: prints flat
    disc = Part.makeCylinder(WHEEL_R, WHEEL_W, V(0, 0, -WHEEL_W / 2))
    for i in range(5):
        hole = Part.makeCylinder(7, WHEEL_W, V(20, 0, -WHEEL_W / 2))
        hole.rotate(V(0, 0, 0), V(0, 0, 1), 72 * i)
        disc = disc.cut(hole)
    shaft = Part.makeCylinder(SHAFT_D / 2, WHEEL_W, V(0, 0, -WHEEL_W / 2))
    flat = Part.makeBox(SHAFT_D, SHAFT_FLAT, WHEEL_W, V(-SHAFT_D / 2, -SHAFT_FLAT / 2, -WHEEL_W / 2))
    return disc.cut(shaft.common(flat))


try:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meshes')
except NameError:
    out = os.path.expanduser('~')
out = os.path.normpath(out)
doc = App.newDocument('Rover')
for name, make in (('chassis', chassis), ('lid', lid), ('wheel', wheel)):
    shape = make()
    doc.addObject('Part::Feature', name).Shape = shape
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.1, AngularDeflection=0.3)
    mesh.removeDuplicatedPoints()
    mesh.harmonizeNormals()
    mesh.write(os.path.join(out, name + '.stl'))
    shape.exportStep(os.path.join(out, name + '.step'))
    print('%-8s volume %6.1f cm3  solid=%s  watertight=%s' %
          (name, shape.Volume / 1000, shape.isValid(), mesh.isSolid()))
doc.recompute()
