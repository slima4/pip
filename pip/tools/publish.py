"""Run in background Blender on the generated Pip-source.blend."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
out=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s.name.startswith('Pip | Character')
rig=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.parent==rig and o.type=='MESH')
ad=rig.animation_data
assert len(ad.nla_tracks)==5
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active;sp.overlay.show_overlays=False
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=6
        sp.shading.type='MATERIAL';sp.shading.use_scene_lights=True;sp.shading.use_scene_world=True
bpy.ops.object.select_all(action='DESELECT')
for ob in (rig,body):ob.select_set(True)
bpy.context.view_layer.objects.active=rig
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pip.blend'),compress=True,relative_remap=False)
ok=bpy.ops.export_scene.gltf(filepath=str(out/'Pip.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_anim_slide_to_zero=True,export_frame_range=False,export_skins=True,export_image_format='AUTO')
assert 'FINISHED' in ok
if '--no-render' not in sys.argv:
    (out/'preview').mkdir(exist_ok=True)
    s.cycles.samples=12
    for name,key,f,xyz in [('Rear','Idle',1,(.46,-5,1.36)),('Front','Idle',1,(-.67,5,1.42)),('Stride','Run',1,(3.4,-3.6,1.86))]:
        ad.action=bpy.data.actions[key];s.frame_set(f)
        s.camera.location=xyz
        s.camera.rotation_euler=(Vector((-.19 if name!='Stride' else -.13,0,.585))-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(out/'preview'/(name+'.png'))
        bpy.ops.render.render(write_still=True)
