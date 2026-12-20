import bpy, math, os, subprocess
from mathutils import Vector

part = int(os.environ.get("PART_INDEX","1"))
texts = [
"In the chaos of war, one soldier suffered a wound that should have ended his story.",
"A bullet struck his head. The injury was catastrophic, and survival seemed almost impossible.",
"Medics rushed him from the battlefield, fighting to keep him alive.",
"At the hospital, surgeons faced a terrifying challenge: how could he possibly recover?",
"Against the odds, he survived the operation. But survival was only the beginning.",
"His recovery was long and painful, demanding patience, care, and extraordinary determination.",
"The story spread because the human body can sometimes endure what seems unimaginable.",
"His survival reminds us that real medical outcomes are complex—and every case is unique."
]
if not 1 <= part <= 8: raise ValueError("PART_INDEX must be 1..8")
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
s.render.resolution_x=540; s.render.resolution_y=960; s.render.resolution_percentage=100
s.render.fps=24; s.frame_start=1; s.frame_end=144
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGB"
s.render.filepath=os.path.abspath("frames/f_")
s.world.color=(.008,.012,.022); s.view_settings.view_transform="Standard"
def mat(n,c,metal=0,rough=.55,em=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF")
 p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 if em: p.inputs["Emission Color"].default_value=(*c,1); p.inputs["Emission Strength"].default_value=em
 return m
skin=mat("Skin",(.48,.27,.19)); shadow=mat("Skin shadow",(.22,.10,.075)); hair=mat("Dark hair",(.025,.018,.016))
uniform=mat("Olive military uniform",(.075,.12,.065)); web=mat("Fabric details",(.18,.21,.13))
boots=mat("Boot leather",(.025,.022,.02),.05); metal=mat("Medical steel",(.35,.42,.46),.65)
white=mat("Hospital white",(.72,.78,.78)); red=mat("Warning red",(.45,.025,.018),0,.35,1)
glass=mat("Cool glass",(.025,.11,.16),.2,.2); floor=mat("Dark cinematic floor",(.018,.025,.035))
def uv(n,loc,sc,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc)
 o=bpy.context.object; o.name=n; o.scale=sc; o.data.materials.append(ma); bpy.ops.object.shade_smooth(); return o
def cube(n,loc,sc,ma,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=sc
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bevel:
  b=o.modifiers.new("Rounded edges","BEVEL"); b.width=bevel; b.segments=3
 o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
 return o
def cyl(n,loc,r,depth,ma):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=loc)
 o=bpy.context.object; o.name=n; o.data.materials.append(ma)
 b=o.modifiers.new("Soft edges","BEVEL"); b.width=.035; b.segments=2
 return o
hospital=part>=3
if hospital:
 cube("Hospital floor",(0,0,-.35),(18,18,.5),floor); cube("Hospital wall",(0,4,4),(18,.3,9),white)
 for x in [-5,-2,1,4]:
  cube("Window",(x,3.78,5.3),(2.2,.08,2.2),glass,.03)
  cube("Window divider",(x,3.7,5.3),(.06,.1,2.2),white,.01)
 cube("Bed base",(0,0,.35),(3.8,1.5,.25),metal); cube("Mattress",(0,0,.65),(3.7,1.45,.42),white)
 for x in [-1.7,1.7]: cyl("Bed leg",(x,0,.05),.07,.6,metal)
 cube("Monitor",(2.7,1.1,2.4),(.9,.35,1.1),floor); cube("Monitor screen",(2.7,.9,2.45),(.72,.04,.75),glass,.02)
 curve=bpy.data.curves.new("ECG trace","CURVE"); curve.dimensions="3D"; curve.bevel_depth=.018
 sp=curve.splines.new("POLY"); pts=[(2.35,.86,2.35),(2.48,.86,2.35),(2.55,.86,2.65),(2.65,.86,2.1),(2.76,.86,2.42),(2.95,.86,2.42),(3.1,.86,2.35)]
 sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts): p.co=(*co,1)
 ob=bpy.data.objects.new("ECG trace",curve); bpy.context.collection.objects.link(ob); ob.data.materials.append(red)
else:
 cube("Wet battlefield",(0,0,-.35),(24,24,.5),floor)
 for i in range(9):
  x=-7+i*1.8; cyl("Smoke column",(x,4,2.8+(i%3)*.4),.55,5,shadow)
  uv("Smoke cloud",(x,4,5.5),(1.1,.8,1.5),floor)
 for i in range(6): cube("Rubble",(i*1.5-4,1,.0),(.6,.7,.25),metal,.05)
# Soldier character, face details and uniform
cube("Soldier torso",(0,0,1.55),(1.05,.62,1.35),uniform,.18)
uv("Neck",(0,-.02,2.28),(.23,.24,.28),skin); uv("Soldier head",(0,-.05,2.78),(.48,.43,.58),skin)
uv("Hair cap",(0,-.03,3.18),(.49,.43,.22),hair)
for x in [-.49,.49]: uv("Ear",(x,-.04,2.8),(.12,.13,.18),skin)
uv("Nose",(0,-.48,2.77),(.10,.12,.16),skin)
for x in [-.19,.19]:
 uv("Eye socket",(x,-.435,2.91),(.105,.035,.065),shadow); uv("Eye",(x,-.466,2.91),(.045,.025,.035),white)
 uv("Pupil",(x,-.49,2.91),(.018,.012,.024),hair); uv("Eyebrow",(x,-.46,3.02),(.13,.035,.035),hair)
uv("Mouth",(0,-.46,2.61),(.11,.025,.025),shadow)
for z in [1.95,1.65]: cube("Uniform chest pocket",(0,-.326,z),(.28,.035,.25),web,.025)
for x in [-.65,.65]:
 arm=uv("Upper sleeve",(x,-.02,1.72),(.25,.28,.62),uniform)
 fore=uv("Forearm",(x*1.08,-.13,1.1),(.19,.22,.52),uniform)
 hand=uv("Hand",(x*1.08,-.2,.72),(.16,.15,.2),skin)
 for obj in [arm,fore,hand]:
  obj.keyframe_insert(data_path="location",frame=1); obj.location.z += .08 if x<0 else -.06
  obj.keyframe_insert(data_path="location",frame=72); obj.location.z -= .08 if x<0 else -.06
  obj.keyframe_insert(data_path="location",frame=144)
for x in [-.29,.29]:
 cube("Trouser leg",(x,.02,.55),(.34,.42,.95),uniform,.12); uv("Boot",(x,-.12,.12),(.23,.38,.17),boots)
if part in [1,2,3]:
 for x in [-2.4,2.4]:
  uv("Medic helmet",(x,-.1,2.3),(.38,.36,.25),white); cube("Medic uniform",(x,0,1.35),(.75,.48,1.3),white,.12)
if part in [3,4,5]:
 for x in [-2.2,2.2]:
  cube("Surgical lamp arm",(x,1.8,4),(.12,.12,2.2),metal); uv("Surgical lamp",(x,1.7,5.1),(.7,.4,.18),white)
if part in [6,7,8]: cube("Recovery chair",(2,0,.8),(1.2,1.2,1.6),metal)
if part>=2: uv("Head bandage",(0,-.15,3.08),(.51,.43,.17),white)
# Camera push-in and chapter-specific framing
bpy.ops.object.camera_add(location=(4.7,-10.5,4.0)); cam=bpy.context.object; s.camera=cam; cam.data.lens=52
target=Vector((0,0,2.0))
for f,dx in [(1,.35),(72,0),(144,-.28)]:
 cam.location=(4.7+dx+(part%3)*.25,-10.5,4.0+dx*.25)
 cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
 cam.keyframe_insert(data_path="location",frame=f); cam.keyframe_insert(data_path="rotation_euler",frame=f)
for loc,power,color,size in [((-4,-6,8),2100,(.62,.75,1),6),((4,1,6),1500,(1,.42,.2),4),((0,5,7),1800,(.25,.42,.8),3)]:
 bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size
 l.rotation_euler=(Vector((0,0,2))-l.location).to_track_quat("-Z","Y").to_euler()
def camera_text(name,body,loc,size,material):
 bpy.ops.object.text_add(); t=bpy.context.object; t.name=name; t.data.body=body
 t.data.align_x="CENTER"; t.data.align_y="CENTER"; t.data.size=size; t.data.extrude=.001
 t.data.materials.append(material); t.parent=cam; t.location=loc; t.rotation_euler=(0,0,0); return t
caption=camera_text("English narration subtitle",texts[part-1],(0,-1.55,-7.2),.19,mat("Subtitle white",(.98,.98,1),0,.4,1))
caption.data.space_character=1.05
camera_text("Chapter marker",f"THE SURVIVAL STORY / {part:02d}",(0,2.15,-7.2),.13,mat("Chapter gold",(.95,.58,.22),0,.4,1))
s.frame_set(1); os.makedirs("frames",exist_ok=True); os.makedirs("render-output",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("scene-part.blend")); bpy.ops.render.render(animation=True)
subprocess.run(["espeak-ng","-s","158","-v","en-us","-w","voice.wav",texts[part-1]],check=True)
subprocess.run(["ffmpeg","-y","-framerate","24","-i","frames/f_%04d.png","-i","voice.wav","-vf","scale=1080:1920:flags=lanczos,format=yuv420p","-af","apad=pad_dur=6,atrim=0:6","-t","6","-c:v","libx264","-preset","ultrafast","-crf","20","-r","24","-c:a","aac","-b:a","128k","-shortest",f"render-output/part-{part}.mp4"],check=True)
