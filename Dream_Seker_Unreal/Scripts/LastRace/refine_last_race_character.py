"""Use the team's sheet with a complete masked shader and cutscene-safe UI."""
import unreal,struct
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace';E=unreal.MaterialEditingLibrary
texture=A.load_asset('/Game/DreamSeeker/PlayerArt/DreamInk')
width=texture.blueprint_get_size_x();height=texture.blueprint_get_size_y()
path=ROOT+'/Materials/M_LastRaceInk';m=A.load_asset(path) if A.does_asset_exist(path) else tools.create_asset('M_LastRaceInk',ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
E.delete_all_material_expressions(m);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED);m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True);m.set_editor_property('opacity_mask_clip_value',.2)
def node(cls,x,y):return E.create_material_expression(m,cls,x,y)
def link(a,b,p,output=''):assert E.connect_material_expressions(a,output,b,p)
uv=node(unreal.MaterialExpressionTextureCoordinate,-1000,0);scale=node(unreal.MaterialExpressionConstant2Vector,-1000,150);scale.set_editor_property('r',192/width);scale.set_editor_property('g',192/height)
mul=node(unreal.MaterialExpressionMultiply,-800,0);link(uv,mul,'A');link(scale,mul,'B')
cx=node(unreal.MaterialExpressionScalarParameter,-1000,350);cx.set_editor_property('parameter_name','CellX');cx.set_editor_property('default_value',0)
cy=node(unreal.MaterialExpressionScalarParameter,-1000,500);cy.set_editor_property('parameter_name','CellY');cy.set_editor_property('default_value',768)
offset=node(unreal.MaterialExpressionAppendVector,-750,350);link(cx,offset,'A');link(cy,offset,'B')
size=node(unreal.MaterialExpressionConstant2Vector,-750,550);size.set_editor_property('r',width);size.set_editor_property('g',height)
divide=node(unreal.MaterialExpressionDivide,-550,350);link(offset,divide,'A');link(size,divide,'B')
add=node(unreal.MaterialExpressionAdd,-350,0);link(mul,add,'A');link(divide,add,'B')
sample=node(unreal.MaterialExpressionTextureSampleParameter2D,-100,0);sample.set_editor_property('parameter_name','CharacterSheet');sample.set_editor_property('texture',texture);link(add,sample,'UVs')
assert E.connect_material_property(sample,'RGB',unreal.MaterialProperty.MP_EMISSIVE_COLOR);assert E.connect_material_property(sample,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
E.recompile_material(m);assert A.save_loaded_asset(m,False)
for path in (ROOT+'/BP_LastRaceSwimmer',ROOT+'/BP_LastRaceRival'):
 bp=A.load_asset(path)
 for h in sub.k2_gather_subobject_data_for_blueprint(bp):
  o=data.get_object_for_blueprint(data.get_data(h),bp)
  if o and isinstance(o,unreal.StaticMeshComponent) and o.get_name().startswith('InkQuad'):
   o.set_material(0,m);o.set_editor_property('hidden_in_game',False);o.set_editor_property('visible',True)
 for raw in L.list_graphs(bp):
  g=unreal.BlueprintGraphEditor.get_graph_editor(raw)
  for n in g.list_all_nodes():
   if str(n.get_node_title()).replace(' ','')=='SetMaterial':
    pins={str(p.get_pin_name()):p for p in n.list_input_pins()}
    if 'Material' in pins and 'M_NaiaInk' in str(pins['Material'].get_pin_value()):assert pins['Material'].set_pin_value(m.get_path_name())
 if path.endswith('BP_LastRaceSwimmer'):
  for name in ('KickLeft','KickRight'):
   raw=next(r for r in L.list_graphs(bp) if r.get_name()==name);g=unreal.BlueprintGraphEditor.get_graph_editor(raw);G=Graph(g,8000);entry=g.find_graph_entry_pin();old=entry.list_connected_pins()[0];entry.break_pin_links();guard=G.branch(entry,G.math('Not_PreBool',A=G.read('RaceLocked')));G.link(guard.find_then_pin(),old)
  raw=next(r for r in L.list_graphs(bp) if r.get_name()=='UpdateLucidityBarVisibility');g=unreal.BlueprintGraphEditor.get_graph_editor(raw);G=Graph(g,8500)
  n=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetVisibility');p=n.find_input_pin('bNewVisibility');old=p.list_connected_pins()[0];p.break_pin_links();G.put(p,G.math('BooleanAND',A=old,B=G.math('Not_PreBool',A=G.read('RaceLocked'))))
 compile_save(bp)
unreal.log('LAST_RACE_CHARACTER_REFINED sheet='+str(width)+'x'+str(height))
