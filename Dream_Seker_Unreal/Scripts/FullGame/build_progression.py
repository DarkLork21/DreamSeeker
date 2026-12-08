"""Sequential clouds, replayable memories and the five-seal ending door."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
ROOT='/Game/DreamSeeker/FullGame';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway';HC=HUB+'/BP_ChooseMemory.BP_ChooseMemory_C'
choose=A.load_asset(HUB+'/BP_ChooseMemory')
variable(choose,'DreamIndex','int',1,True);variable(choose,'IsComplete','bool',False);variable(choose,'SavePrefix','string','DreamSeeker.Memory.',True)
L.add_member_variable(choose,'PromptText',L.get_object_reference_type(unreal.TextRenderComponent.static_class()));L.set_blueprint_variable_instance_editable(choose,'PromptText',True);L.compile_blueprint(choose)
fg=public_function(choose,'RefreshAvailability');G=Graph(fg,0);e,saves=all_saves(G,fg.find_graph_entry_pin(),G.read('SavePrefix'));previous='true';own='false'
for i,saved in enumerate(saves,1):
 own=G.math('BooleanOR',A=G.math('BooleanAND',A=G.math('EqualEqual_IntInt',A=G.read('DreamIndex'),B=str(i)),B=saved),B=own)
 if i<5:previous=G.math('BooleanAND',A=previous,B=G.math('BooleanOR',A=saved,B=G.math('LessEqual_IntInt',A=G.read('DreamIndex'),B=str(i))))
e=G.set(e,'IsComplete',own);e=G.set(e,'DreamAvailable',G.math('BooleanOR',A=own,B=previous))
last=G.call('KismetStringLibrary.Conv_IntToString',InInt=G.math('Subtract_IntInt',A=G.read('DreamIndex'),B='1')).find_output_pin('ReturnValue');locked=G.call('KismetStringLibrary.Concat_StrStr',A='LOCKED - FINISH DREAM ',B=last).find_output_pin('ReturnValue');available=G.math('SelectString',A='E  ENTER DREAM',B=locked,bPickA=G.read('DreamAvailable'));label=G.math('SelectString',A='E  REPLAY MEMORY',B=available,bPickA=G.read('IsComplete'))
valid=G.branch(e,G.call('KismetSystemLibrary.IsValid',Object=G.read('PromptText')).find_output_pin('ReturnValue'));n=G.do(valid.find_then_pin(),'TextRenderComponent.K2_SetText',Value=G.call('KismetTextLibrary.Conv_StringToText',InString=label).find_output_pin('ReturnValue'));G.link(G.read('PromptText'),n.find_self_pin())
L.compile_blueprint(choose)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(choose));begin=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventBeginPlay');old=begin.find_then_pin().list_connected_pins();begin.find_then_pin().break_pin_links();G=Graph(g,9000);n=G.do(begin.find_then_pin(),HC+':RefreshAvailability')
for pin in old:G.link(n.find_then_pin(),pin)
compile_save(choose)
# Completion destinations remain production defaults, and can be redirected by isolated QA worlds.
completion=A.load_asset(HUB+'/BP_DreamCompletion')
# Use the exact existing world pin type instead of an untyped soft-object variable.
raw=next(r for r in L.list_graphs(completion) if r.get_name()=='CompleteDream');g=unreal.BlueprintGraphEditor.get_graph_editor(raw);open_node=next(n for n in g.list_all_nodes() if 'OpenLevel' in str(n.get_node_title()).replace(' ',''));pin=open_node.find_input_pin('Level')
L.add_member_variable(completion,'ReturnWorld',pin.get_pin_type());L.set_blueprint_variable_instance_editable(completion,'ReturnWorld',True);L.compile_blueprint(completion);unreal.get_default_object(completion.generated_class()).set_editor_property('ReturnWorld',A.load_asset('/Game/Dreamhub_MemoryCauseway'));G=Graph(g,6000);pin.break_pin_links();G.put(pin,G.read('ReturnWorld'));compile_save(completion)
# Door readiness is refreshed on entry and checked again at interaction.
door=blueprint('BP_FinalDoor');DC=ROOT+'/BP_FinalDoor.BP_FinalDoor_C'
for name,kind,value in (('SavePrefix','string','DreamSeeker.Memory.'),('CompletedCount','int',0),('AllComplete','bool',False),('Entering','bool',False),('TransitionTime','real',0)):
 variable(door,name,kind,value,name=='SavePrefix')
for name,cls in (('PromptText',unreal.TextRenderComponent),('DoorLight',unreal.PointLightComponent)):
 L.add_member_variable(door,name,L.get_object_reference_type(cls.static_class()));L.set_blueprint_variable_instance_editable(door,name,True)
# Reuse the known world soft-reference type.
L.add_member_variable(door,'EndingWorld',pin.get_pin_type());L.set_blueprint_variable_instance_editable(door,'EndingWorld',True);L.compile_blueprint(door)
unreal.get_default_object(door.generated_class()).set_editor_property('auto_receive_input',unreal.AutoReceiveInput.PLAYER0)
fg=public_function(door,'RefreshDoor');G=Graph(fg,0);e,saves=all_saves(G,fg.find_graph_entry_pin(),G.read('SavePrefix'));count='0'
for saved in saves:count=G.math('Add_IntInt',A=G.math('SelectInt',A='1',B='0',bPickA=saved),B=count)
e=G.set(e,'CompletedCount',count);e=G.set(e,'AllComplete',G.math('EqualEqual_IntInt',A=G.read('CompletedCount'),B='5'));number=G.call('KismetStringLibrary.Conv_IntToString',InInt=G.read('CompletedCount')).find_output_pin('ReturnValue');locked=G.call('KismetStringLibrary.Concat_StrStr',A=number,B=' / 5 MEMORIES  -  THE DOOR IS STILL SEALED').find_output_pin('ReturnValue');label=G.math('SelectString',A='E  OPEN THE DOOR  -  RETURN TO THE WORLD',B=locked,bPickA=G.read('AllComplete'));n=G.do(e,'TextRenderComponent.K2_SetText',Value=G.call('KismetTextLibrary.Conv_StringToText',InString=label).find_output_pin('ReturnValue'));G.link(G.read('PromptText'),n.find_self_pin());e=n.find_then_pin();n=G.do(e,'LightComponent.SetIntensity',NewIntensity=G.math('SelectFloat',A='650',B='35',bPickA=G.read('AllComplete')));G.link(G.read('DoorLight'),n.find_self_pin())
L.compile_blueprint(door)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(door));g.remove_nodes(g.list_all_nodes());G=Graph(g,0);b=L.add_event_override(door,'ReceiveBeginPlay',unreal.IntPoint());G.do(b.find_then_pin(),DC+':RefreshDoor')
key=G.key('E',1500);key.set_editor_property('consume_input',False);p=G.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue');loc=G.call('Actor.K2_GetActorLocation');G.link(p,loc.find_self_pin());distance=G.math('Vector_Distance',V1=loc.find_output_pin('ReturnValue'),V2=G.call('Actor.K2_GetActorLocation').find_output_pin('ReturnValue'));near=G.branch(key.find_output_pin('Pressed'),G.math('BooleanAND',A=G.math('Less_DoubleDouble',A=distance,B='250'),B=G.math('Not_PreBool',A=G.read('Entering'))));e=G.do(near.find_then_pin(),DC+':RefreshDoor').find_then_pin();ready=G.branch(e,G.read('AllComplete'));e=G.set(ready.find_then_pin(),'Entering','true');n=G.do(e,'Actor.DisableInput',PlayerController=G.call('GameplayStatics.GetPlayerController').find_output_pin('ReturnValue'));G.link(p,n.find_self_pin())
t=L.add_event_override(door,'ReceiveTick',unreal.IntPoint(0,4000));T=Graph(g,4500);active=T.branch(t.find_then_pin(),T.read('Entering'));e=T.set(active.find_then_pin(),'TransitionTime',T.math('Add_DoubleDouble',A=T.read('TransitionTime'),B=t.find_output_pin('DeltaSeconds')));a=T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.read('TransitionTime'),B='1.8'),Min='0',Max='1');n=T.do(e,'PlayerCameraManager.SetManualCameraFade',InFadeAmount=a,Color='(R=.97,G=.94,B=.83,A=1)',bInFadeAudio='true');T.link(T.call('GameplayStatics.GetPlayerCameraManager').find_output_pin('ReturnValue'),n.find_self_pin());done=T.branch(n.find_then_pin(),T.math('GreaterEqual_DoubleDouble',A=T.read('TransitionTime'),B='1.8'));T.do(done.find_then_pin(),'GameplayStatics.OpenLevelBySoftObjectPtr',Level=T.read('EndingWorld'));compile_save(door)
# The old two-dream acknowledgement is superseded by the actual ending gate.
assert levels.load_level('/Game/Dreamhub_MemoryCauseway')
items=actors.get_all_level_actors();prompts={a.get_actor_label():a.text_render for a in items if isinstance(a,unreal.TextRenderActor)}
for a in list(items):
 label=a.get_actor_label()
 if a.get_class().get_name()=='BP_ChooseMemory_C':
  index=int(label.split()[1]);a.set_editor_property('DreamIndex',index);a.set_editor_property('SavePrefix','DreamSeeker.Memory.');a.set_editor_property('PromptText',prompts[f'Memory {index} prompt']);a.set_editor_property('DreamAvailable',index==1)
 if 'coming soon' in label.lower():a.set_actor_hidden_in_game(True)
 if a.get_class().get_name()=='BP_CloudCompletion_C':a.set_actor_hidden_in_game(False)
 if a.get_class().get_name()=='BP_MVPCompletion_C':a.set_actor_hidden_in_game(True)
 if label=='Memory 5 title':a.text_render.set_text('THE LAST RACE')
 if label=='Ending inscription':a.text_render.set_text('FIVE MEMORIES. ONE WAY HOME.');a.text_render.set_world_size(20)
 if label=='Arrival instruction':a.text_render.set_text('A / D MOVE   SPACE JUMP   E ENTER   ESC PAUSE   |   REMEMBER THE CLOUDS IN ORDER')
light=next((a for a in items if a.get_actor_label()=='The way home / door light'),None) or actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(2890,100,550));light.set_actor_label('The way home / door light');light.get_component_by_class(unreal.PointLightComponent).set_attenuation_radius(650);light.get_component_by_class(unreal.PointLightComponent).set_light_color(unreal.LinearColor(1,.78,.4));light.get_component_by_class(unreal.PointLightComponent).set_intensity(35)
prompt=next((a for a in items if a.get_actor_label()=='The way home / door prompt'),None) or actors.spawn_actor_from_class(unreal.TextRenderActor,unreal.Vector(2890,225,210),unreal.Rotator(0,0,90));prompt.set_actor_label('The way home / door prompt');prompt.text_render.set_world_size(18);prompt.text_render.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER);prompt.text_render.set_text_material(A.load_asset(HUB+'/Materials/M_LegibleMemoryText'))
a=next((a for a in items if a.get_class().get_name()=='BP_FinalDoor_C'),None) or actors.spawn_actor_from_class(door.generated_class(),unreal.Vector(2890,0,450));a.set_actor_label('The way home / five memory door');a.set_editor_property('PromptText',prompt.text_render);a.set_editor_property('DoorLight',light.get_component_by_class(unreal.PointLightComponent))
assert levels.save_current_level()
unreal.log('FULL_GAME_PROGRESSION_READY')
