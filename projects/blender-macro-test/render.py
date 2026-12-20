import bpy, math, random, os
from mathutils import Vector

# 10-second vertical Blender macro test: 10 frames, 1 frame per second.
random.seed(42)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
# Support Blender versions with both classic Eevee and Eevee Next.
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 16
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_samples"):
    scene.eevee.taa_samples = 16
scene.frame_start = 1
scene.frame_end = 10
scene.render.fps = 1
scene.render.fps_base = 1.0
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
os.makedirs("out/frames", exist_ok=True)
scene.render.filepath = os.path.abspath("out/frames/frame_")

def mat(name, color, rough=0.5, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    return m

skin = mat("Warm skin", (0.48, 0.22, 0.16))
shadow = mat("Skin crease", (0.20, 0.06, 0.045))
hair = mat("Dark hair", (0.012, 0.006, 0.004), 0.35)
steel = mat("Brushed steel", (0.48, 0.56, 0.60), 0.22, 0.8)
black = mat("Handle black", (0.012, 0.016, 0.018), 0.25)

def sphere(name, loc, scale, material, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if rot:
        o.rotation_euler = rot
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o

def curve(name, points, material, radius):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = radius
    c.bevel_resolution = 2
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points)-1)
    for i, p in enumerate(points):
        s.bezier_points[i].co = p
        s.bezier_points[i].handle_left_type = "AUTO"
        s.bezier_points[i].handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    c.materials.append(material)
    return o

def cube(name, loc, dims, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    b = o.modifiers.new("Rounded edges", "BEVEL")
    b.width = 0.035
    b.segments = 3
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

# Stylized close-up arm and torso.
sphere("Upper torso", (-0.35, 0.5, -0.35), (1.55, 0.72, 2.0), skin, (0,0,-0.12))
sphere("Raised upper arm", (0.85, 0.35, 1.0), (0.62, 0.62, 1.8), skin, (0,-0.25,-0.35))
sphere("Shoulder", (0.38, 0.35, 1.35), (0.82, 0.68, 0.82), skin)
curve("Underarm crease", [(-0.15,-0.28,0.48),(0.25,-0.34,0.36),(0.62,-0.30,0.50)], shadow, 0.018)

# Fine hairs with a short animated trim effect.
for i in range(260):
    x = random.uniform(-0.12, 0.82)
    z = random.uniform(0.28, 0.92)
    y = -0.34 + random.uniform(-0.025, 0.02)
    length = random.uniform(0.18, 0.48)
    lean = random.uniform(-0.28, 0.28)
    strand = curve("Hair strand %03d" % i,
        [(x,y,z),(x+lean*0.5,y-0.02,z-length*0.5),(x+lean,y-0.03,z-length)],
        hair, random.uniform(0.003,0.006))
    strand.data.bevel_depth = 0.005
    strand.data.keyframe_insert(data_path="bevel_depth", frame=1)
    strand.data.bevel_depth = 0.0
    strand.data.keyframe_insert(data_path="bevel_depth", frame=random.randint(5,10))

# Scissor blades and hinge.
pivot = (0.42,-1.0,-0.05)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.07, depth=0.12,
                                    location=pivot, rotation=(math.pi/2,0,0))
bpy.context.object.data.materials.append(steel)
a = cube("Scissor blade A", (0.25,-1.0,0.38), (0.09,0.05,0.95), steel)
b = cube("Scissor blade B", (0.59,-1.0,0.38), (0.09,0.05,0.95), steel)
for label, loc in [("Handle loop A",(0.10,-1.0,-0.72)),("Handle loop B",(0.78,-1.0,-0.72))]:
    bpy.ops.mesh.primitive_torus_add(major_radius=0.24, minor_radius=0.055,
        major_segments=32, minor_segments=10, location=loc, rotation=(math.pi/2,0,0))
    bpy.context.object.name = label
    bpy.context.object.data.materials.append(black)
curve("Handle arm A",[(0.25,-1,-0.48),(0.33,-1,-0.20),(0.40,-1,-0.05)],black,0.045)
curve("Handle arm B",[(0.62,-1,-0.48),(0.54,-1,-0.20),(0.45,-1,-0.05)],black,0.045)

def hinge_parent(obj, name):
    h = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(h)
    h.location = pivot
    bpy.context.view_layer.update()
    obj.parent = h
    obj.matrix_parent_inverse = h.matrix_world.inverted()
    return h

ha = hinge_parent(a, "Upper blade hinge")
hb = hinge_parent(b, "Lower blade hinge")
for frame in range(1,11):
    angle = 0.04 + 0.34 * (0.5 - 0.5*math.cos(2*math.pi*(frame-1)/4))
    ha.rotation_euler.z = angle
    hb.rotation_euler.z = -angle
    ha.keyframe_insert(data_path="rotation_euler", frame=frame)
    hb.keyframe_insert(data_path="rotation_euler", frame=frame)

# Camera and studio lighting.
bpy.ops.object.camera_add(location=(0.35,-7.5,1.0))
cam = bpy.context.object
cam.rotation_euler = (Vector((0.35,-0.1,0.15))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens = 62
scene.camera = cam
def area(name, loc, energy, size, color):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.name = name
    l.data.energy = energy
    l.data.shape = "DISK"
    l.data.size = size
    l.data.color = color
    l.rotation_euler = (Vector((0,0,0))-l.location).to_track_quat("-Z","Y").to_euler()
area("Warm key",(-3,-4,5),650,4,(1.0,0.78,0.68))
area("Cool fill",(3,1,3),420,3,(0.68,0.88,1.0))
area("Front light",(0,-4,0),180,2,(1.0,0.92,0.84))
scene.world.color = (0.18,0.18,0.18)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("out/blender-macro-test.blend"))
bpy.ops.render.render(animation=True)
