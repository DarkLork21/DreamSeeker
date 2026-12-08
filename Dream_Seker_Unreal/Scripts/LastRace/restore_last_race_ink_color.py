import unreal,json
from pathlib import Path
A=unreal.EditorAssetLibrary;E=unreal.MaterialEditingLibrary
ROOT='/Game/DreamSeeker/Levels/LastRace'
original=A.load_asset('/Game/DreamSeeker/PlayerArt/DreamInk')
unreal.log('LAST_RACE_INK_SOURCE_COMPRESSION '+str(original.get_editor_property('compression_settings')))
path=ROOT+'/Materials/T_LastRaceInkColor';tex=A.load_asset(path) if A.does_asset_exist(path) else A.duplicate_asset(original.get_path_name(),path)
tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_DEFAULT);tex.set_editor_property('compression_no_alpha',False);tex.set_editor_property('srgb',True);assert A.save_loaded_asset(tex,False)
m=A.load_asset(ROOT+'/Materials/M_LastRaceInk')
# The parameter sampled by both colour and opacity shares the same underlying texture.
sample=E.get_material_property_input_node(m,unreal.MaterialProperty.MP_EMISSIVE_COLOR);assert sample;sample.set_editor_property('texture',tex)
E.recompile_material(m);assert A.save_loaded_asset(m,False)
unreal.log('LAST_RACE_INK_COLOR_RESTORED')
