"""Blender geometry in GIANTS world coordinates (Y up, +Z forwards)."""
from collections import defaultdict
from math import cos, sin, tau
import bmesh
from mathutils import Vector

COLORS = {
    'black': (0.013, 0.016, 0.018, 1.0),
    'rubber': (0.024, 0.027, 0.029, 1.0),
    'steel': (0.154, 0.17, 0.18, 1.0),
    'silver': (0.62, 0.65, 0.66, 1.0),
    'amber': (1.0, 0.25, 0.015, 1.0),
    'red': (0.66, 0.018, 0.012, 1.0),
    'grey': (0.055, 0.065, 0.072, 1.0),
    'panel': (0.84, 0.816, 0.748, 1.0),
    'frame': (0.043, 0.051, 0.062, 1.0),
    'reflector': (0.75, 0.008, 0.006, 1.0),
    'opticChrome': (0.52, 0.56, 0.58, 1.0),
    'opticGlass': (0.76, 0.85, 0.89, 0.2),
    'rubyShade': (0.21, 0.003, 0.006, 1.0),
    'rubyGlass': (0.64, 0.006, 0.008, 0.38),
    'amberGlass': (1.0, 0.32, 0.004, 0.37),
    'litTurnLeft': (1.0, 0.36, 0.008, 1.0),
    'litTurnRight': (1.0, 0.36, 0.008, 1.0),
    'cabDark': (0.005, 0.006, 0.008, 1.0),
    'cabAmberCup': (0.49, 0.082, 0.002, 1.0),
    'tailRed': (0.153, 0.003, 0.006, 1.0),
    'stopRed': (0.153, 0.003, 0.006, 1.0),
    'reverseWhite': (0.39, 0.42, 0.46, 1.0),
    'rearWine': (0.103, 0.002, 0.003, 1.0),
    'rearOchre': (0.23, 0.046, 0.001, 1.0),
}


class Geometry:
    def __init__(self):
        self.parts = defaultdict(list)
        self.part('Aufbau')

    def part(self, name, anchor=2):
        self.current = (anchor, name)

    def face(self, mat, points):
        points = list(map(Vector, points))
        for i in range(1,len(points)-1):
            a,b,c = points[0],points[i],points[i+1]
            n = (b-a).cross(c-a)
            if n.length > 1e-10:
                self.parts[self.current,mat].append((a,b,c,n.normalized()))

    def box(self, mat, center, size, bevel=0, angle=0):
        mesh = bmesh.new()
        bmesh.ops.create_cube(mesh, size=1)
        for v in mesh.verts:
            v.co = Vector([a*b for a,b in zip(v.co,size)])
        if bevel:
            bmesh.ops.bevel(mesh, geom=list(mesh.edges), offset=min(bevel,min(size)*.45),
                            segments=1, affect='EDGES')
        for f in mesh.faces:
            points=[]
            for v in f.verts:
                x,y,z = v.co
                points.append(Vector(center)+Vector((x,y*cos(angle)-z*sin(angle),
                                                     y*sin(angle)+z*cos(angle))))
            self.face(mat,points)
        mesh.free()

    def rod(self, mat, start, end, radius, sides=12):
        a,b = Vector(start),Vector(end)
        axis=(b-a).normalized()
        u=axis.orthogonal().normalized()*radius
        v=axis.cross(u)
        ring=[u*cos(tau*i/sides)+v*sin(tau*i/sides) for i in range(sides)]
        for i,r in enumerate(ring):
            s=ring[i-1]
            self.face(mat,[a+s,a+r,b+r,b+s])
        self.face(mat,[a+r for r in reversed(ring)])
        self.face(mat,[b+r for r in ring])
