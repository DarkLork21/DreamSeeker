import unreal
from pathlib import Path
A=unreal.EditorAssetLibrary
p='/Game/DreamSeeker/Levels/LastRace/Materials/T_LastRaceInkColor'
t=A.load_asset(p)
for name in ('lod_bias','max_texture_size','mip_gen_settings','filter','lod_group','never_stream'):
 unreal.log('INK_TEXTURE '+name+' '+str(t.get_editor_property(name)))
t.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
t.set_editor_property('never_stream',True)
t.set_editor_property('lod_bias',0)
t.set_editor_property('max_texture_size',2048)
t.set_editor_property('filter',unreal.TextureFilter.TF_BILINEAR)
assert A.save_loaded_asset(t,False)
unreal.log('LAST_RACE_INK_FULL_RESOLUTION')
