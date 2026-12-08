import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
E=unreal.MaterialEditingLibrary;ROOT='/Game/DreamSeeker/Levels/LastRace'
m=A.load_asset(ROOT+'/Materials/M_LastRaceInk');old=E.get_material_property_input_node(m,unreal.MaterialProperty.MP_EMISSIVE_COLOR);output=E.get_material_property_input_node_output_name(m,unreal.MaterialProperty.MP_EMISSIVE_COLOR)
eye=E.create_material_expression(m,unreal.MaterialExpressionEyeAdaptation,200,350);divide=E.create_material_expression(m,unreal.MaterialExpressionDivide,450,0);assert E.connect_material_expressions(old,output,divide,'A');assert E.connect_material_expressions(eye,'',divide,'B');assert E.connect_material_property(divide,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR);E.recompile_material(m);assert A.save_loaded_asset(m,False)
unreal.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)
original=A.load_asset('/Engine/EngineMaterials/Widget3DPassThrough')
if original:
 wm=A.duplicate_asset(original.get_path_name(),ROOT+'/Materials/M_LastRaceWorldWidget')
 old=E.get_material_property_input_node(wm,unreal.MaterialProperty.MP_EMISSIVE_COLOR);output=E.get_material_property_input_node_output_name(wm,unreal.MaterialProperty.MP_EMISSIVE_COLOR)
 eye=E.create_material_expression(wm,unreal.MaterialExpressionEyeAdaptation,200,350);divide=E.create_material_expression(wm,unreal.MaterialExpressionDivide,450,0);assert E.connect_material_expressions(old,output,divide,'A');assert E.connect_material_expressions(eye,'',divide,'B');assert E.connect_material_property(divide,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR);E.recompile_material(wm);assert A.save_loaded_asset(wm,False)
 bp=A.load_asset(ROOT+'/BP_LastRaceSwimmer')
 for h in sub.k2_gather_subobject_data_for_blueprint(bp):
  o=data.get_object_for_blueprint(data.get_data(h),bp)
  if o and isinstance(o,unreal.WidgetComponent):o.set_material(0,wm)
 compile_save(bp)
unreal.log('LAST_RACE_EXPOSURE_FIXED')
