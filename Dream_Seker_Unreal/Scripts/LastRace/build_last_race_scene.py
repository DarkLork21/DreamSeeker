"""Preserve the current pool, create its darker final-memory counterpart, and wire the hub."""
import unreal,math,ast,json
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace';BASE='/Game/DreamSeeker/Levels/AgainstTheTide';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway';E=unreal.MaterialEditingLibrary
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)
def flat_material(name,rgb,alpha=None):
 path=ROOT+'/Materials/'+name;m=A.load_asset(path) if A.does_asset_exist(path) else tools.create_asset(name,ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
 E.delete_all_material_expressions(m);m.set_editor_property('two_sided',True)
 c=E.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-300,0);c.set_editor_property('constant',unreal.LinearColor(*rgb,1));m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);E.connect_material_property(c,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
 if alpha is not None:
  m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT);o=E.create_material_expression(m,unreal.MaterialExpressionConstant,-300,200);o.set_editor_property('r',alpha);E.connect_material_property(o,'',unreal.MaterialProperty.MP_OPACITY)
 E.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);E.recompile_material(m);assert A.save_loaded_asset(m,False);return m
night=flat_material('M_TheLastNight',(.006,.012,.024));night.set_editor_property('is_sky',True);E.recompile_material(night);A.save_loaded_asset(night,False)
window=flat_material('M_LastWindow',(.014,.028,.045),.12);water=flat_material('M_LastDeepWater',(.007,.035,.058),.14);lamp=flat_material('M_LastFaintLamp',(.085,.12,.16));shafts=flat_material('M_LastColdShaft',(.12,.20,.32),.018)
assert levels.load_level(BASE+'/LV_AgainstTheTide')
for a in list(actors.get_all_level_actors()):
 if a.get_class().get_name() in ('BP_RaceDirector_C','BP_RaceRival_C','BP_DreamCompletion_C'):actors.destroy_actor(a)
 if isinstance(a,unreal.TextRenderActor):actors.destroy_actor(a)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',A.load_blueprint_class(ROOT+'/BP_LastRaceMode'))
materials={}
def recolor(m):
 if not m:return m
 name=m.get_name()
 if name in materials:return materials[name]
 special={'M_DistantSunset':night,'M_LivingWaterSurface':None,'M_QuietWindowGlass':window,'M_DeepWaterVeil':water,'M_LanternCore':lamp,'M_SunsetHaze':shafts}
 if name in special and special[name]:materials[name]=special[name];return special[name]
 path=ROOT+'/Materials/'+name+'_LastDream';copy=A.load_asset(path) if A.does_asset_exist(path) else A.duplicate_asset(m.get_path_name(),path)
 # The character is not touched; this tint applies only to placed scenery.
 for prop in (unreal.MaterialProperty.MP_BASE_COLOR,unreal.MaterialProperty.MP_EMISSIVE_COLOR):
  node=E.get_material_property_input_node(copy,prop)
  if node:
   output=E.get_material_property_input_node_output_name(copy,prop);t=E.create_material_expression(copy,unreal.MaterialExpressionConstant3Vector,-250,-350);t.set_editor_property('constant',unreal.LinearColor(.25,.40,.63,1));mul=E.create_material_expression(copy,unreal.MaterialExpressionMultiply,0,0);E.connect_material_expressions(node,output,mul,'A');E.connect_material_expressions(t,'',mul,'B');E.connect_material_property(mul,'',prop)
 E.recompile_material(copy);assert A.save_loaded_asset(copy,False);materials[name]=copy;return copy
light_refs={};lamps=[];return_actor=None
for a in actors.get_all_level_actors():
 label=a.get_actor_label()
 for c in a.get_components_by_class(unreal.StaticMeshComponent):
  original=c.get_material(0)
  if original:c.set_material(0,recolor(original))
  if isinstance(c,unreal.InstancedStaticMeshComponent) and original and original.get_name() in ('M_TileGrout','M_DeepSlate','M_LaneIvory'):
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,True)
    if t.translation.z<-200:
     t.translation=unreal.Vector(t.translation.x,t.translation.y,t.translation.z-1000);c.update_instance_transform(i,t,True,True,True)
 if label in ('Solid tiled pool bed','Dark pool foundation'):
  pos=a.get_actor_location();a.set_actor_location(unreal.Vector(pos.x,pos.y,pos.z-1000),False,False)
 if label in ('Water depth','Rear pool wall','Wall below pool water'):
  pos=a.get_actor_location();a.set_actor_location(unreal.Vector(pos.x,pos.y,-720),False,False);s=a.get_actor_scale3d();a.set_actor_scale3d(unreal.Vector(s.x,s.y,14.6))
 if label=='Low remembered sun':a.set_actor_hidden_in_game(True)
 if isinstance(a,unreal.DirectionalLight):
  c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_light_color(unreal.LinearColor(.30,.48,.78))
  key='Sun' if label=='Low cinematic sunset' else ('Fill' if label=='Soft blue water fill' else 'Warm')
  if key not in light_refs:light_refs[key]=c;c.set_intensity({'Sun':.25,'Fill':.28,'Warm':.05}[key])
  else:c.set_intensity(0)
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_intensity(.18);light_refs['Sky']=c
 if isinstance(a,unreal.PointLight):
  c=a.get_component_by_class(unreal.PointLightComponent);c.set_intensity(65);c.set_light_color(unreal.LinearColor(.40,.60,.85));lamps.append((a.get_actor_location().x,c))
 if isinstance(a,unreal.PostProcessVolume):
  s=a.get_editor_property('settings');s.set_editor_property('auto_exposure_bias',-.50);s.set_editor_property('vignette_intensity',.3);s.set_editor_property('motion_blur_amount',.12);a.set_editor_property('settings',s)
 if a.get_class().get_name()=='BP_ReturnToMemoryHub_C':return_actor=a
assert set(light_refs)=={'Sun','Fill','Warm','Sky'},light_refs
assert len(lamps)==7,len(lamps)
def spawn(cls,name,xyz):
 a=actors.spawn_actor_from_class(cls,unreal.Vector(*xyz));a.set_actor_label(name);a.set_folder_path(unreal.Name('The Last Race'));return a
wall=spawn(unreal.StaticMeshActor,'The sudden wall',(11005,0,-450));c=wall.static_mesh_component;c.set_static_mesh(A.load_asset('/Engine/BasicShapes/Cube'));c.set_material(0,recolor(A.load_asset(BASE+'/Cinematic/Materials/M_GlazedPoolTile')));c.set_collision_profile_name('BlockAll');wall.set_actor_scale3d(unreal.Vector(.8,3.2,27));wall.set_actor_hidden_in_game(True)
completion=spawn(A.load_blueprint_class(HUB+'/BP_DreamCompletion'),'Final memory completes after blackout',(10880,0,0));completion.set_editor_property('SaveSlot','DreamSeeker.Memory.05')
director=spawn(A.load_blueprint_class(ROOT+'/BP_LastRaceDirector'),'Final race and descent director',(350,0,150));director.set_editor_property('Wall',wall);director.set_editor_property('Completion',completion);director.set_editor_property('ReturnActor',return_actor)
for name,c in light_refs.items():director.set_editor_property(name,c)
for i,(_,c) in enumerate(sorted(lamps,key=lambda item:item[0]),1):director.set_editor_property('Lamp'+str(i),c)
for i in (1,2,3):
 r=spawn(A.load_blueprint_class(ROOT+'/BP_LastRaceRival'),'Final dream rival '+str(i),(350,-300*i,-45));director.set_editor_property('Rival'+str(i),r)
assert unreal.EditorLoadingAndSavingUtils.save_map(world,ROOT+'/LV_TheLastRace')
# Restore the fifth cloud's real entry and saved completion beacon.
assert levels.load_level('/Game/Dreamhub_MemoryCauseway')
for a in actors.get_all_level_actors():
 label=a.get_actor_label()
 if label=='Memory 5 entrance':a.set_editor_property('Destination',A.load_asset(ROOT+'/LV_TheLastRace'));a.set_editor_property('DreamAvailable',True)
 if label=='Dream 5 coming soon':actors.destroy_actor(a)
 if a.get_class().get_name()=='BP_CloudCompletion_C' and a.get_editor_property('SaveSlot')=='DreamSeeker.Memory.05':a.set_actor_hidden_in_game(False)
 if isinstance(a,unreal.TextRenderActor):
  value=str(a.text_render.get_editor_property('text'))
  if 'TWO DREAMS TO EXPLORE' in value:a.text_render.set_text('MORE MEMORIES WAIT BEYOND THE CLOUDS.')
assert levels.save_current_level()
# The existing playable-build acknowledgement must also require the new final dream.
banner=A.load_asset(HUB+'/BP_MVPCompletion');g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(banner));G=Graph(g,6000)
reads=[n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='DoesSaveGameExist'];last=reads[-1];old=last.find_then_pin().list_connected_pins()[0];last.find_then_pin().break_pin_links();third=G.do(last.find_then_pin(),'GameplayStatics.DoesSaveGameExist',SlotName='DreamSeeker.Memory.05');G.link(third.find_then_pin(),old)
for n in g.list_all_nodes():
 if str(n.get_node_title()).replace(' ','')=='SetVisibility':
  p=n.find_input_pin('bNewVisibility');links=p.list_connected_pins()
  if links:
   prev=links[0];p.break_pin_links();G.put(p,G.math('BooleanAND',A=prev,B=third.find_output_pin('ReturnValue')))
compile_save(banner)
unreal.log('LAST_RACE_SCENE_READY full_hub_connection=true latest_ink_character=true')
