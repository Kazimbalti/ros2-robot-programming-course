"""LiDAR mount for the rover: a plate with a 45 degree cone, so it prints without supports.

In FreeCAD:    Macro > Macros... > open this file > Execute
In a terminal: freecadcmd lidar_mount.py
Origin: centre of the underside (this becomes mount_link)
"""
import os
import FreeCAD as App
import Part
import MeshPart
from FreeCAD import Vector as V

PLATE, PLATE_T = 70, 3                 # square plate and its thickness
HOLE_XY, SCREW = 30, 3.2               # M3 holes at (+-30, +-30), same as the lid
CONE_R1, CONE_R2, CONE_H = 15, 30, 15  # 45 degrees: 15 mm wider over 15 mm of height
CABLE = 16                             # cable hole diameter

body = Part.makeBox(PLATE, PLATE, PLATE_T, V(-PLATE / 2, -PLATE / 2, 0))
body = body.fuse(Part.makeCone(CONE_R1, CONE_R2, CONE_H, V(0, 0, PLATE_T)))
body = body.cut(Part.makeCylinder(CABLE / 2, PLATE_T + CONE_H, V(0, 0, 0)))
for x in (-HOLE_XY, HOLE_XY):
    for y in (-HOLE_XY, HOLE_XY):
        body = body.cut(Part.makeCylinder(SCREW / 2, PLATE_T, V(x, y, 0)))
body = body.removeSplitter()

try:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meshes')
except NameError:
    out = os.path.expanduser('~')
out = os.path.normpath(out)
doc = App.newDocument('LidarMount')
doc.addObject('Part::Feature', 'lidar_mount').Shape = body
mesh = MeshPart.meshFromShape(Shape=body, LinearDeflection=0.1, AngularDeflection=0.3)
mesh.removeDuplicatedPoints()
mesh.harmonizeNormals()
mesh.write(os.path.join(out, 'lidar_mount.stl'))
body.exportStep(os.path.join(out, 'lidar_mount.step'))
print('lidar_mount  height %.0f mm  volume %.1f cm3  solid=%s  watertight=%s' %
      (body.BoundBox.ZMax, body.Volume / 1000, body.isValid(), mesh.isSolid()))
doc.recompute()
