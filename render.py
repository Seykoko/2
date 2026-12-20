import bpy, math, os, subprocess
from mathutils import Vector
part=int(os.environ.get("PART_INDEX","1"))
texts=[
"Roy Sullivan was a park ranger in Virginia, and lightning seemed to have a strange obsession with him.",
"In 1942, a lightning bolt struck him while he was escaping a burning watchtower.",
"But that was only the beginning.",
"Years later, lightning struck him again and again.",
"His hair caught fire, his eyebrows burned away, and he suffered painful injuries.",
"Even after changing his habits to avoid storms, lightning kept finding him.",
"By 1977, Roy had survived seven lightning strikes.",
"He became known as the man who survived being struck by lightning more times than anyone else recorded by Guinness World Records."
]
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
s.render.resolution_x=540; s.render.resolution_y=960; s.render.resolution_percentage=100
s.render.fps=12; s.frame_start=1; s.frame_end=72
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGB"
s.render.filepath=os.path.abspath("frames/f_")
s.world.color=(.008,.012,.025)
s.view_settings.view_transform="Standard"
def mat(n,c,metal=0,rough=.5,em=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 if em: p.inputs["Emission Color"].default_value=(*c,1); p.inputs["Emission Strength"].default_value=em
 return m
skin=mat("Ranger skin",(.42,.22,.14)); coat=mat("Forest ranger jacket",(.035,.12,.10)); pants=mat("Dark trousers",(.025,.035,.045)); wood=mat("Burning timber",(.20,.065,.025)); ground=mat("Wet ground",(.012,.025,.04),.15); gold=mat("Lightning",(.55,.78,1),0,.2,5); fire=mat("Fire", (1,.16,.012),0,.3,3)
def uv(n,loc,sc,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc); o=bpy.context.object; o.name=n; o.scale=sc; o.data.materials.append(ma); bpy.ops.object.shade_smooth(); return o
def cube(n,loc,sc,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=sc; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma); b=o.modifiers.new("Soft edges","BEVEL"); b.width=.08; b.segments=2; return o
# landscape, rain-dark forest and watchtower
cube("Ground",(0,0,-.25),(30,30,.5),ground)
for i in range(14):
 x=-8+(i%7)*2.6; y=3+(i//7)*5
 trunk=cube("Pine trunk",(x,y,1),(.35,.35,2),wood)
 uv("Pine crown",(x,y,2.7),(1.05,1.0,2.0),mat("Pine green "+str(i),(.012,.055,.045)))
# watchtower appears in early chapters, silhouette remains later
for z in [1.2,2.4,3.6]:
 cube("Tower leg",(2.7,2,z),(.16,.16,1.3),wood)
for z in [1.2,2.4,3.6]:
 cube("Tower crossbeam",(2.7,2,z),(2.2,.16,.16),wood)
cube("Watch platform",(2.7,2,4.25),(2.8,2.2,.25),wood)
cube("Watch cabin",(2.7,2,5.1),(2.1,1.8,1.6),wood)
# Roy, stylized but fully 3D
uv("Head",(-1,-1,2.2),(.48,.42,.58),skin)
uv("Hair",(-1,-.98,2.68),(.49,.42,.2),pants)
cube("Torso",(-1,-1,1.15),(.95,.52,1.25),coat)
for x in [-1.32,-.68]:
 uv("Arm",(x,-1,1.25),(.19,.2,.65),coat)
 uv("Hand",(x,-1, .62),(.16,.15,.18),skin)
for x in [-1.28,-.72]:
 cube("Leg",(x,-1,.25),(.28,.35,.9),pants)
# storm cloud
for i in range(9):
 uv("Storm cloud",(i*.9-3,3,7+(.3 if i%2 else 0)),(1.35,.8,.75),mat("Cloud"+str(i),(.045,.065,.10)))
# Lightning bolt geometry
def bolt():
 pts=[(2.4,2,9),(1.9,1.8,7.8),(2.35,1.7,7.1),(1.2,1.3,5.7),(1.7,1.1,4.8),(-.2,.1,2.7)]
 cu=bpy.data.curves.new("Lightning bolt","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.075; cu.bevel_resolution=3
 sp=cu.splines.new("POLY"); sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts): p.co=(*co,1)
 ob=bpy.data.objects.new("Lightning bolt",cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(gold)
 return ob
light=bolt(); light.hide_render=True; light.keyframe_insert(data_path="hide_render",frame=1); light.hide_render=False; light.keyframe_insert(data_path="hide_render",frame=25); light.hide_render=True; light.keyframe_insert(data_path="hide_render",frame=48); light.hide_render=False; light.keyframe_insert(data_path="hide_render",frame=65)
# fire around tower in the 1942 scene and recurring flash on later parts
if part in [2,3,5]:
 for i in range(12):
  x=1.7+(i%4)*.55; z=4.5+(i//4)*.55
  uv("Flame",(x,1.5,z),(.18,.18,.45),fire)
# lightning aftermath visual detail: smoke / scorched hair cue, not graphic
if part==5:
 uv("Scorched hair",(-1,-.98,2.68),(.5,.43,.17),wood)
# camera
bpy.ops.object.camera_add(location=(7,-15,7)); cam=bpy.context.object; s.camera=cam; cam.data.lens=48
target=Vector((0,0,3))
cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
for f in [1,72]:
 cam.location=(7-(part%3)*.6,-15+(.5 if f==72 else 0),7+.3*(f/72))
 cam.keyframe_insert(data_path="location",frame=f)
# lights
for typ,loc,power,color,size in [("AREA",(-5,-8,10),1700,(.35,.55,1),7),("AREA",(5,2,8),1300,(1,.35,.12),5),("AREA",(0,5,9),1800,(.2,.4,1),4)]:
 bpy.ops.object.light_add(type=typ,location=loc); l=bpy.context.object; l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size; l.rotation_euler=(Vector((0,0,2))-l.location).to_track_quat("-Z","Y").to_euler()
# Caption plate parented to camera, high contrast English subtitle
bpy.ops.object.text_add()
tx=bpy.context.object; tx.name="Narration caption"; tx.data.body=texts[part-1]; tx.data.align_x="CENTER"; tx.data.align_y="CENTER"; tx.data.size=.22; tx.data.extrude=.001
tx.data.materials.append(mat("Caption white",(.96,.97,1),0,.4,1))
tx.parent=cam; tx.location=(0,-1.45,-5.8); tx.rotation_euler=(0,0,0)
# cinematic camera movement and subtle breathing
s.frame_set(1)
os.makedirs("frames",exist_ok=True); os.makedirs("render-output",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("scene-part.blend"))
bpy.ops.render.render(animation=True)
# Make a fixed six-second clip with generated English narration.
subprocess.run(["espeak-ng","-s","175","-v","en-us","-w","voice.wav",texts[part-1]],check=True)
subprocess.run(["ffmpeg","-y","-framerate","12","-i","frames/f_%04d.png","-i","voice.wav","-vf","scale=1080:1920:flags=lanczos,format=yuv420p","-af","apad=pad_dur=6,atrim=0:6","-t","6","-c:v","libx264","-preset","ultrafast","-crf","22","-r","12","-c:a","aac","-b:a","128k","-shortest",f"render-output/part-{part}.mp4"],check=True)
