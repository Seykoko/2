import bpy, math, os
from mathutils import Vector
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
if hasattr(scene,"eevee") and hasattr(scene.eevee,"taa_render_samples"): scene.eevee.taa_render_samples=24
scene.frame_start=1; scene.frame_end=240; scene.render.fps=12
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGB"
os.makedirs("out/frames",exist_ok=True); scene.render.filepath=os.path.abspath("out/frames/frame_")
def material(name,color,metal=0,rough=.45):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 return m
skin=material("Warm natural skin",(0.48,.22,.14),0,.42); dark=material("Hair",(0.025,.012,.008)); shirt=material("Deep blue jacket",(.025,.07,.16)); white=material("Eye whites",(.9,.88,.8)); iris=material("Iris",(.12,.22,.3)); black=material("Pupils",(.006,.008,.012)); gold=material("Warm gold",(.9,.48,.12),.55,.25)
def uv(name,loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def cube(name,loc,scale,mat,bevel=.15):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
 if bevel: b=o.modifiers.new("Soft tailored edges","BEVEL"); b.width=bevel; b.segments=4
 o.modifiers.new("Weighted normals","WEIGHTED_NORMAL"); return o
# Character centered in a cinematic studio; body and expressive face.
torso=uv("Animated torso",(0,0,0.15),(1.0,.52,1.35),shirt)
neck=uv("Neck",(0,-.02,1.42),(.30,.30,.42),skin)
head=uv("Human head",(0,-.08,2.15),(.68,.57,.88),skin)
# ears, nose, eyes, brows, mouth
for x in [-.68,.68]: uv("Ear",(x,-.06,2.18),(.16,.13,.24),skin)
uv("Nose",(0,-.62,2.13),(.13,.18,.23),skin)
for x in [-.25,.25]:
 uv("Eye white",(x,-.585,2.38),(.17,.075,.12),white)
 uv("Iris",(x,-.65,2.38),(.075,.035,.078),iris)
 uv("Pupil",(x,-.68,2.38),(.035,.02,.045),black)
 brow=uv("Expressive eyebrow",(x,-.60,2.56),(.20,.055,.045),dark); brow.rotation_euler.y= (-.12 if x<0 else .12)
uv("Mouth",(0,-.57,1.91),(.19,.045,.045),dark)
# sculpted hair cap and locks
uv("Hair cap",(0,-.02,2.78),(.69,.57,.36),dark)
for x in [-.48,-.24,0,.24,.48]: uv("Hair lock",(x,-.40,2.75),(.17,.18,.27),dark)
# arms and hands with pivot empties
parts=[]
for side in [-1,1]:
 shoulder=uv("Shoulder",(side*.88,0,.72),(.36,.38,.42),shirt)
 arm=uv("Upper arm",(side*1.12,-.02,.10),(.28,.30,.78),shirt)
 hand=uv("Hand",(side*1.15,-.10,-.72),(.23,.20,.25),skin)
 parts.append((arm,hand,side))
# collar and jacket detail
cube("Jacket center",(0,-.49,.1),(.16,.12,1.65),gold,.04)
# simple dark studio floor
floor=material("Midnight floor",(.012,.022,.045),.15,.32)
cube("Stage",(0,0,-1.35),(200,200,.2),floor,0)
# animation: breathing, head turn, arm gesture, camera dolly and orbit
for f in range(1,241,4):
 t=(f-1)/239
 torso.scale.z=1.35+0.025*math.sin(t*math.pi*8); torso.keyframe_insert(data_path="scale",frame=f)
 head.rotation_euler.z=.10*math.sin(t*math.pi*2); head.keyframe_insert(data_path="rotation_euler",frame=f)
 for arm,hand,side in parts:
  arm.rotation_euler.y=side*(.12+.42*max(0,math.sin(t*math.pi*2)))
  arm.keyframe_insert(data_path="rotation_euler",frame=f)
  hand.rotation_euler.x=.12*math.sin(t*math.pi*4); hand.keyframe_insert(data_path="rotation_euler",frame=f)
# Camera animated cinematic push-in with slight side move
bpy.ops.object.camera_add(location=(3,-9,2.25)); cam=bpy.context.object; scene.camera=cam; cam.data.lens=52
for f in [1,60,120,180,240]:
 t=(f-1)/239
 cam.location=(3-1.4*t,-9+1.1*t,2.25+.25*math.sin(t*math.pi))
 target=Vector((0,-.05,1.0+.15*math.sin(t*math.pi*2)))
 cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler(); cam.keyframe_insert(data_path="location",frame=f); cam.keyframe_insert(data_path="rotation_euler",frame=f)
def area(name,loc,power,size,color):
 bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color; l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat("-Z","Y").to_euler()
area("Warm key",(-4,-5,6),900,4,(1,.72,.52)); area("Cool fill",(4,-3,3),650,3,(.48,.68,1)); area("Rim",(0,3,5),1100,3,(.3,.55,1))
scene.world.color=(.035,.035,.035); scene.view_settings.view_transform="Standard"; scene.view_settings.look="AgX - Medium High Contrast"
scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("out/cinematic-human.blend")); bpy.ops.render.render(animation=True)
