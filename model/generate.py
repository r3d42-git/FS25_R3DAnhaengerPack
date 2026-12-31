"""Generate an editable R3D trailer study from the authored geometry."""
from collections import defaultdict
from math import cos, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import dk_layout
import dk20_layout
import tk20_layout
import trailer_layout
from drawbar import LEG_Z
from geometry import COLORS, Geometry
from layout import DROP
from mechanics import TOP
from trailer_model import visual
from turntable import BED_DROP

ZERO = (0, 0, 0)
SMOOTH = {'Chassis', 'Turntable', 'Tongue', 'Ram'}


def axes(point):
    x, y, z = point
    return Vector((x, -z, y))


def collection(name, parent, hidden=False):
    group = bpy.data.collections.new(name)
    parent.children.link(group)
    group.hide_viewport = group.hide_render = hidden
    return group


def material(key):
    existing = bpy.data.materials.get(key)
    if existing is not None:
        return existing
    mat = bpy.data.materials.new(key)
    mat.diffuse_color = COLORS[key]
    mat.metallic = .72 if key in {'steel', 'silver', 'opticChrome'} else .06
    mat.roughness = .33 if key != 'rubber' else .74
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Alpha'].default_value = mat.diffuse_color[3]
    shader.inputs['Metallic'].default_value = mat.metallic
    shader.inputs['Roughness'].default_value = mat.roughness
    return mat


def pivot(group, name, position, parent=None, parent_position=ZERO, size=.07):
    obj = bpy.data.objects.new(name, None)
    group.objects.link(obj)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = size
    obj.parent = parent
    obj.location = axes(Vector(position) - Vector(parent_position))
    return obj


def emit(group, name, key, triangles, parent, origin=ZERO, smooth=False):
    points = {}
    faces = [tuple(points.setdefault(tuple(p), len(points)) for p in (a, b, c))
             for a, b, c, _ in triangles]
    center = Vector(origin)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([axes(Vector(p) - center) for p in points], [], faces)
    mesh.materials.append(material(key))
    if smooth:
        # Keep the same smoothing threshold as the exported R3D meshes.
        adjacent = defaultdict(list)
        for a, b, c, normal in triangles:
            for point in (a, b, c):
                adjacent[tuple(point)].append(normal)
        normals = [
            axes(sum((other for other in adjacent[tuple(point)] if normal.dot(other) > .986),
                     Vector()).normalized())
            for a, b, c, normal in triangles for point in (a, b, c)
        ]
        mesh.polygons.foreach_set('use_smooth', [True] * len(faces))
        mesh.normals_split_custom_set(normals)
    obj = bpy.data.objects.new(name, mesh)
    group.objects.link(obj)
    obj.parent = parent


def wheel_model(width, radius):
    """Simple treadless wheel shaped from nominal width and rolling radius."""
    rim_radius = .28575
    half = width / 2
    rings = [
        (-half * .74, rim_radius), (-half, radius - .105),
        (-half * .88, radius - .025), (-half * .68, radius),
        (half * .68, radius), (half * .88, radius - .025),
        (half, radius - .105), (half * .74, rim_radius),
    ]
    n = 48
    vertices = [(x, r * cos(tau * i / n), r * sin(tau * i / n))
                for x, r in rings for i in range(n)]
    faces = []
    for ring in range(len(rings)):
        start = ring * n
        end = ((ring + 1) % len(rings)) * n
        for i in range(n):
            next_i = (i + 1) % n
            faces.append((start + i, start + next_i, end + next_i, end + i))
    faces.extend((tuple(reversed(range(n))), tuple(range(len(vertices) - n, len(vertices)))))
    mesh = bpy.data.meshes.new(f'Wheel proxy {width * 1000:g} mm')
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material('rubber'))
    mesh.materials.append(material('silver'))
    for polygon in mesh.polygons[:-2]:
        polygon.use_smooth = True
    mesh.polygons[-2].material_index = mesh.polygons[-1].material_index = 1
    return mesh


def add_wheels(group, spec, root, steering, steering_pos):
    width, radius, stations = (.385, .53, (.98,)) if steering else (.315, .525, (.77, 1.135))
    mesh = wheel_model(width, radius)
    for axle, z in enumerate(spec.AXLES, 1):
        parent = steering if axle == 1 and steering else root
        origin = Vector(steering_pos if parent is steering else ZERO)
        for side, sign in (('L', 1), ('R', -1)):
            for offset, x in enumerate(stations, 1):
                obj = bpy.data.objects.new(f'Wheel proxy {axle}{side}.{offset}', mesh)
                group.objects.link(obj)
                obj.parent = parent
                obj.location = axes(Vector((sign * x, radius, z)) - origin)


def trailer(scene, spec, x):
    geometry = Geometry()
    visual(geometry, spec)
    body = spec.BODY
    steerable = spec in (dk_layout, dk20_layout)
    drop = BED_DROP if steerable else DROP
    group = collection(spec.NAME, scene.collection)
    frame = collection(f'{spec.NAME} | Fahrgestell', group)
    tipping = collection(f'{spec.NAME} | Pritsche', group)
    extensions = collection(f'{spec.NAME} | Bordwanderhöhung', group, hidden=True)
    wheels = collection(f'{spec.NAME} | Platzhalterräder', group)

    root = pivot(frame, spec.NAME, (x, 0, 0), size=.18)
    mounted = {}

    def lower(position):
        return position[0], position[1] - drop, position[2]

    steering, steering_pos = None, ZERO
    if steerable:
        steering_pos = spec.PIVOT
        steering = pivot(frame, 'Drehkranz', steering_pos, root)
        tongue = pivot(frame, 'Deichselgelenk', spec.HINGE, steering, steering_pos)
        mounted.update(Turntable=(steering, steering_pos), Tongue=(tongue, spec.HINGE))
    else:
        point = (0, 0, LEG_Z + spec.EXTEND)
        foot = pivot(frame, 'Stützfuß', point, root)
        mounted['Feet'] = foot, point

    parent, previous = root, ZERO
    for side, pin in body.pins.items():
        parent = pivot(tipping, 'Kippachse ' + side, lower(pin), parent, previous)
        previous = lower(pin)
    bed = pivot(tipping, 'Pritsche', lower(ZERO), parent, previous)
    mounted['Bed'] = bed, ZERO
    for side, position in body.pivots.items():
        mounted[side] = pivot(tipping, 'Bordwand ' + side, position, bed), position
    for side, position in body.catches.items():
        mounted['lock' + side] = pivot(tipping, 'Verriegelung ' + side, position, bed), position
    ram = pivot(tipping, 'Hubzylinder', lower(body.ram), root)
    mounted['Ram'] = ram, ZERO
    for stage in range(1, body.stages + 1):
        part = f'Tube{stage}'
        ram = pivot(tipping, f'Zylinderstufe {stage}', ZERO, ram)
        mounted[part] = ram, ZERO

    for ((_, part), key), triangles in geometry.parts.items():
        if part in TOP:
            target, parent, origin = extensions, bed, ZERO
        elif part in mounted:
            parent, origin = mounted[part]
            target = frame if part in {'Turntable', 'Tongue', 'Feet'} else tipping
        else:
            target, parent, origin = frame, root, ZERO
        emit(target, f'{part}_{key}', key, triangles, parent, origin,
             smooth=part in SMOOTH or part.startswith('Tube'))
    add_wheels(wheels, spec, root, steering, steering_pos)
    print(f'{spec.NAME}: {len(geometry.parts)} model meshes, '
          f'{sum(len(faces) for faces in geometry.parts.values()):,} triangles')


def main():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Start Blender in background mode without a project file.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'R3D Anhänger-Pack'
    scene.unit_settings.system = 'METRIC'
    for spec, x in zip((trailer_layout, dk_layout, dk20_layout, tk20_layout), (-6, -2, 2, 6)):
        trailer(scene, spec, x)

    for workspace in bpy.data.workspaces:
        for screen in workspace.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    view = area.spaces.active
                    view.shading.color_type = 'MATERIAL'
                    view.overlay.show_extras = False
                    view.region_3d.view_distance = 23
                    view.region_3d.view_location = (0, -.62, 1.5)
                    view.region_3d.view_rotation = Vector((7, -13, 9)).to_track_quat('Z', 'Y')
                    view.region_3d.view_perspective = 'ORTHO'

    output = HERE.parent / 'build' / 'R3D-AnhaengerPack.blend'
    output.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output))


if __name__ == '__main__':
    main()
