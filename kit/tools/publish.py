"""Publish the self-contained kit generated in tmp/kit/source.blend."""
import bpy
from pathlib import Path
out=Path(__file__).resolve().parents[1]
for sub in ['glb','preview']:(out/sub).mkdir(exist_ok=True)
scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
print([(s.name,len(s.objects)) for s in scenes])
library,street=scenes
assert 'Lantern Exchange' in library.name
bpy.context.window.scene=library
bpy.context.view_layer.update()
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active
        sp.overlay.show_overlays=False
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=8
        sp.shading.type='MATERIAL'
        sp.shading.use_scene_lights=True
        sp.shading.use_scene_world=True
for s in scenes:
    s.render.filepath='//preview/'+('Modules' if s==library else 'Street')+'.png'
assert len([c for c in library.collection.children if c.asset_data])==10
assert all(i.packed_file for i in bpy.data.images if i.name.startswith('LE'))
bpy.context.preferences.filepaths.save_version=0
if not bpy.data.filepath.endswith('Lantern-Exchange.blend'):bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lantern-Exchange.blend'),compress=True,relative_remap=False)
def export(name,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    bpy.context.view_layer.update()
    assert len(bpy.context.selected_objects)==len(objects)
    ok=bpy.ops.export_scene.gltf(filepath=str(out/'glb'/(name+'.glb')),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_extras=True,export_animations=False,export_image_format='AUTO')
    assert 'FINISHED' in ok
for c in library.collection.children:
    if not c.asset_data:continue
    layer=library.view_layers[0].layer_collection.children[c.name]
    layer.exclude=False
    bpy.context.view_layer.update()
    parent=next(o for o in c.objects if not o.parent)
    pos=parent.location.copy()
    parent.location=(0,0,0)
    export(parent['kit_id'],list(c.objects))
    parent.location=pos
    if parent['kit_id'] in ('Span','Post'):layer.exclude=True
bpy.context.window.scene=street
export('Market_Street',list(next(c for c in street.collection.children if c.name.startswith('Street')).objects))
for s in scenes:
    bpy.context.window.scene=s
    if '--export-only' not in __import__('sys').argv:bpy.ops.render.render(write_still=True)
