"""Keep the team's reef maze and add a readable three-memory objective."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
import runpy
ROOT='/Game/DreamSeeker/Levels/Maze';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway';PC=ROOT+'/BP_MazeSwimmer.BP_MazeSwimmer_C';DC=ROOT+'/BP_ReefMemoryDirector.BP_ReefMemoryDirector_C';LC='/Game/DreamSeeker/Blueprints/Components/BPC_Lucidity.BPC_Lucidity_C'
layout=runpy.run_path(str(Path(__file__).parents[1]/'Maze/fish_maze_layout.py'));route=[layout['project'](*p) for p in layout['ROUTE']]
# Readable shared shader, using the team's unmodified hand-drawn sheet.
matpath='/Game/DreamSeeker/PlayerArt/M_DreamInkReadable';ink=A.load_asset(matpath) if A.does_asset_exist(matpath) else A.duplicate_asset('/Game/DreamSeeker/Levels/LastRace/Materials/M_LastRaceInk',matpath);A.save_loaded_asset(ink,False)
pawn=A.load_asset(ROOT+'/BP_MazeSwimmer');director=blueprint('BP_ReefMemoryDirector')
for name,kind,value in (('MemoriesFound','int',0),('Memory1Found','bool',False),('Memory2Found','bool',False),('Memory3Found','bool',False),('LastFoundAt','real',-10),('Elapsed','real',0)):
 variable(director,name,kind,value)
for name,cls in (('Player',pawn.generated_class()),('Memory1',unreal.StaticMeshActor.static_class()),('Memory2',unreal.StaticMeshActor.static_class()),('Memory3',unreal.StaticMeshActor.static_class()),('ExitLight',unreal.PointLightComponent.static_class())):
 L.add_member_variable(director,name,L.get_object_reference_type(cls));L.set_blueprint_variable_instance_editable(director,name,name!='Player')
L.compile_blueprint(director)
L.add_member_variable(pawn,'MazeInkMID',L.get_object_reference_type(unreal.MaterialInstanceDynamic.static_class()));L.compile_blueprint(pawn)
plane=comp(pawn,unreal.StaticMeshComponent,'ReefInkPlane');plane.set_static_mesh(A.load_asset('/Engine/BasicShapes/Plane'));plane.set_material(0,ink);plane.set_collision_profile_name('NoCollision');plane.set_editor_property('relative_rotation',unreal.Rotator(-90,0,0));plane.set_editor_property('relative_scale3d',unreal.Vector(1.8,1.8,1))
for h in sub.k2_gather_subobject_data_for_blueprint(pawn):
 o=data.get_object_for_blueprint(data.get_data(h),pawn)
 if isinstance(o,unreal.BillboardComponent) or (isinstance(o,unreal.StaticMeshComponent) and not o.get_name().startswith('ReefInkPlane')):o.set_editor_property('visible',False);o.set_editor_property('hidden_in_game',True)
 if isinstance(o,unreal.WidgetComponent):o.set_material(0,A.load_asset('/Game/DreamSeeker/Levels/LastRace/Materials/M_LastRaceWorldWidget'))
 if isinstance(o,unreal.CameraComponent):o.set_editor_property('relative_location',unreal.Vector(0,3250,205));o.set_editor_property('relative_rotation',unreal.Rotator(0,-3.6,-90));o.set_editor_property('field_of_view',54)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(pawn));G=Graph(g,62000)
begin=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventBeginPlay');old=begin.find_then_pin().list_connected_pins();begin.find_then_pin().break_pin_links();n=G.do(begin.find_then_pin(),'PrimitiveComponent.CreateDynamicMaterialInstance',ElementIndex='0');G.link(G.read('ReefInkPlane'),n.find_self_pin());e=G.set(n.find_then_pin(),'MazeInkMID',n.find_output_pin('ReturnValue'))
for pin in old:G.link(e,pin)
anim=g.add_custom_event_node('AnimateReefCharacter');L.compile_blueprint(pawn);e=anim.find_then_pin();direction=G.call('KismetMathLibrary.BreakVector',InVec=G.read('AimDirection'));left=G.math('Less_DoubleDouble',A=direction.find_output_pin('X'),B='0');row=G.math('SelectFloat',A='1728',B='768',bPickA=left);frame=G.math('Multiply_IntInt',A=G.math('Clamp',Value=G.math('FTrunc',A=G.math('Multiply_DoubleDouble',A=G.math('Subtract_DoubleDouble',A=G.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue'),B=G.read('LastKickTime')),B='8')),Min='0',Max='3'),B='192')
for name,value in (('CellX',frame),('CellY',row)):
 n=G.do(e,'MaterialInstanceDynamic.SetScalarParameterValue',ParameterName=name,Value=value);G.link(G.read('MazeInkMID'),n.find_self_pin());e=n.find_then_pin()
rot=G.call('KismetMathLibrary.MakeRotFromX',X=G.read('AimDirection')).find_output_pin('ReturnValue');pitch=G.call('KismetMathLibrary.BreakRotator',InRot=rot).find_output_pin('Pitch');pitch=G.math('Multiply_DoubleDouble',A=pitch,B=G.math('SelectFloat',A='-1',B='1',bPickA=left));n=G.do(e,'SceneComponent.K2_SetRelativeRotation',NewRotation=G.call('KismetMathLibrary.MakeRotator',Roll='-90',Pitch=pitch,Yaw='0').find_output_pin('ReturnValue'));G.link(G.read('ReefInkPlane'),n.find_self_pin());L.compile_blueprint(pawn)
tick=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventTick');old=tick.find_then_pin().list_connected_pins();tick.find_then_pin().break_pin_links();n=G.do(tick.find_then_pin(),PC+':AnimateReefCharacter')
for pin in old:G.link(n.find_then_pin(),pin)
# The exit cannot save the dream until all three lights are collected.
completed=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetCompletedCrossing' and n.find_input_pin('CompletedCrossing').get_pin_value()=='true');pin=completed.find_execute_pin();old=pin.list_connected_pins()[0];pin.break_pin_links();get=G.do(old,'GameplayStatics.GetActorOfClass',ActorClass=DC);c,d=cast(G,get.find_then_pin(),get.find_output_pin('ReturnValue'),director);gate=G.branch(c.find_then_pin(),G.math('GreaterEqual_IntInt',A=G.read('MemoriesFound',DC,d),B='3'));G.link(gate.find_then_pin(),pin);compile_save(pawn)
# Collection uses proximity and one-shot flags; ordinary navigation and collision remain the team's.
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(director));g.remove_nodes(g.list_all_nodes());G=Graph(g,0);b=L.add_event_override(director,'ReceiveBeginPlay',unreal.IntPoint());c,p=cast(G,b.find_then_pin(),G.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),pawn);G.set(c.find_then_pin(),'Player',p)
t=L.add_event_override(director,'ReceiveTick',unreal.IntPoint(0,1500));T=Graph(g,1800);e=T.set(t.find_then_pin(),'Elapsed',T.math('Add_DoubleDouble',A=T.read('Elapsed'),B=t.find_output_pin('DeltaSeconds')));p=T.read('Player');loc=T.call('Actor.K2_GetActorLocation');T.link(p,loc.find_self_pin())
for i in (1,2,3):
 lamp=T.read('Memory'+str(i));pos=T.call('Actor.K2_GetActorLocation');T.link(lamp,pos.find_self_pin());distance=T.math('Vector_Distance',V1=loc.find_output_pin('ReturnValue'),V2=pos.find_output_pin('ReturnValue'));near=T.branch(e,T.math('BooleanAND',A=T.math('Not_PreBool',A=T.read('Memory'+str(i)+'Found')),B=T.math('Less_DoubleDouble',A=distance,B='165')))
 found=T.set(near.find_then_pin(),'Memory'+str(i)+'Found','true');found=T.set(found,'MemoriesFound',T.math('Add_IntInt',A=T.read('MemoriesFound'),B='1'));found=T.set(found,'LastFoundAt',T.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue'));n=T.do(found,'Actor.SetActorHiddenInGame',bNewHidden='true');T.link(lamp,n.find_self_pin());n=T.do(n.find_then_pin(),LC+':RestoreLucidity',Amount='30');T.link(T.read('Lucidity',PC,p),n.find_self_pin())
 e=near.find_else_pin()
# This light updates each frame regardless of which collection branch fired last frame.
n=T.do(e,'LightComponent.SetIntensity',NewIntensity=T.math('SelectFloat',A='400',B='18',bPickA=T.math('GreaterEqual_IntInt',A=T.read('MemoriesFound'),B='3')));T.link(T.read('ExitLight'),n.find_self_pin());compile_save(director)
# Concise native HUD replaces the old level-one tutorial inherited by the maze.
hud=blueprint('BP_ReefMemoryHUD',unreal.HUD);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(hud));g.remove_nodes(g.list_all_nodes());H=Graph(g,0);d=L.add_event_override(hud,'ReceiveDrawHUD',unreal.IntPoint());n=H.do(d.find_then_pin(),'GameplayStatics.GetActorOfClass',ActorClass=DC);c,m=cast(H,n.find_then_pin(),n.find_output_pin('ReturnValue'),director);e=H.do(c.find_then_pin(),'HUD.DrawRect',RectColor='(R=.005,G=.025,B=.045,A=.8)',ScreenX='28',ScreenY='28',ScreenW='480',ScreenH='122').find_then_pin()
def text(e,s,y,scale='1.3',color='(R=.88,G=.91,B=.86,A=1)'):return H.do(e,'HUD.DrawText',Text=s,ScreenX='46',ScreenY=y,Scale=scale,TextColor=color).find_then_pin()
e=text(e,'WHAT WE LOST','43','1.7');count=H.call('KismetStringLibrary.Conv_IntToString',InInt=H.read('MemoriesFound',DC,m)).find_output_pin('ReturnValue');label=H.call('KismetStringLibrary.Concat_StrStr',A=H.call('KismetStringLibrary.Concat_StrStr',A='MEMORY LIGHTS  ',B=count).find_output_pin('ReturnValue'),B=' / 3').find_output_pin('ReturnValue');e=text(e,label,'82','1.4');ready=H.math('GreaterEqual_IntInt',A=H.read('MemoriesFound',DC,m),B='3');e=text(e,H.math('SelectString',A='The way out is open. Return to the mouth of the reef.',B='Find the three golden lights, then return to the exit.',bPickA=ready),'115','1.0')
tip=H.branch(e,H.math('Less_DoubleDouble',A=H.read('Elapsed',DC,m),B='12'));H.do(tip.find_then_pin(),'HUD.DrawText',Text='Mouse aims. Alternate A / D. Steady rhythm restores lucidity; SHIFT spends it.',ScreenX='46',ScreenY=H.math('Subtract_DoubleDouble',A=d.find_output_pin('SizeY'),B='62'),Scale='1.2',TextColor='(R=.75,G=.88,B=.86,A=1)')
# Failure remains clear while the inherited zero-lucidity restart counts down.
p=H.read('Player',DC,m);fail=H.branch(tip.find_else_pin(),H.read('DreamFailed',PC,p));e=H.do(fail.find_then_pin(),'HUD.DrawRect',RectColor='(R=.005,G=.01,B=.025,A=.9)',ScreenX='0',ScreenY='0',ScreenW=d.find_output_pin('SizeX'),ScreenH=d.find_output_pin('SizeY')).find_then_pin();text(e,'LUCIDITY EMPTY  -  THE MEMORY RESTARTS','340','2');compile_save(hud)
mode=A.load_asset(ROOT+'/BP_MazeMode');unreal.get_default_object(mode.generated_class()).set_editor_property('hud_class',hud.generated_class());compile_save(mode)
assert levels.load_level('/Game/Level_4_Maze');items=actors.get_all_level_actors()
for a in list(items):
 if a.get_actor_label().startswith('Reef objective /'):actors.destroy_actor(a)
 if isinstance(a,unreal.TextRenderActor) and 'ALTERNATE A + D TO SWIM' in str(a.text_render.get_editor_property('text')):a.set_actor_hidden_in_game(True)
 if a.get_class().get_name()=='BP_DreamCompletion_C':a.set_editor_property('SaveSlot','DreamSeeker.Memory.04')
for i,index in enumerate((9,24,38),1):
 x,z=route[index];a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,0,z));a.set_actor_label('Reef objective / memory '+str(i));a.static_mesh_component.set_static_mesh(A.load_asset('/Engine/BasicShapes/Sphere'));a.static_mesh_component.set_material(0,A.load_asset(HUB+'/Materials/M_LanternFlame'));a.static_mesh_component.set_collision_profile_name('NoCollision');a.set_actor_scale3d(unreal.Vector(.65,.65,.65))
 light=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(x,100,z));light.set_actor_label('Reef objective / memory glow '+str(i));light.light_component.set_intensity(140);light.light_component.set_light_color(unreal.LinearColor(1,.7,.25));light.get_component_by_class(unreal.PointLightComponent).set_attenuation_radius(650);light.light_component.set_cast_shadows(False)
exitx,exitz=route[-1];light=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(exitx,140,exitz));light.set_actor_label('Reef objective / exit light');light.light_component.set_light_color(unreal.LinearColor(1,.8,.35));light.get_component_by_class(unreal.PointLightComponent).set_attenuation_radius(850)
d=actors.spawn_actor_from_class(director.generated_class(),unreal.Vector());d.set_actor_label('Reef objective / memory director');d.set_editor_property('ExitLight',light.get_component_by_class(unreal.PointLightComponent))
for i in (1,2,3):d.set_editor_property('Memory'+str(i),next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Reef objective / memory '+str(i)))
assert levels.save_current_level()
# Use the same readable paper shader on the current team's other ink planes.
for path in ('/Game/DreamSeeker/Swimming/BP_RhythmSwimmer','/Game/DreamSeeker/Levels/AgainstTheTide/BP_RaceSwimmer',HUB+'/BP_MemoryWisp','/Game/DreamSeeker/Levels/LastRace/BP_LastRaceSwimmer'):
 bp=A.load_asset(path)
 for h in sub.k2_gather_subobject_data_for_blueprint(bp):
  o=data.get_object_for_blueprint(data.get_data(h),bp)
  if isinstance(o,unreal.StaticMeshComponent) and o.get_name().startswith('InkQuad'):o.set_material(0,ink)
 for raw in L.list_graphs(bp):
  g=unreal.BlueprintGraphEditor.get_graph_editor(raw)
  for n in g.list_all_nodes():
   if str(n.get_node_title()).replace(' ','')=='SetMaterial':
    p=n.find_input_pin('Material')
    if p.is_valid() and any(x in p.get_pin_value() for x in ('M_NaiaInk','M_LastRaceInk')):p.set_pin_value(matpath+'.M_DreamInkReadable')
 compile_save(bp)
unreal.log('FULL_GAME_MAZE_POLISHED three_memories=true exit_gated=true readable_ink=true original_reef_preserved=true')
