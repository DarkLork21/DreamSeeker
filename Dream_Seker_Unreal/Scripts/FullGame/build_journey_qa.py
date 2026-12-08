"""An isolated menu-to-ending journey using actual swimming, collisions and gates."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
import runpy,json
ROOT='/Game/__FullGameQA';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway';PREFIX='DreamSeeker.QA.FullGame.20261208.'
CH=HUB+'/BP_ChooseMemory.BP_ChooseMemory_C';DO='/Game/DreamSeeker/FullGame/BP_FinalDoor.BP_FinalDoor_C';WP='/Game/UI/MainMenu/W_MainMenu.W_MainMenu_C'
paths={1:'/Game/DreamSeeker/Swimming/BP_RhythmSwimmer',2:'/Game/DreamSeeker/Levels/AgainstTheTide/BP_RaceSwimmer',3:'/Game/DreamSeeker/Levels/Fishing/BP_FishingLure',4:'/Game/DreamSeeker/Levels/Maze/BP_MazeSwimmer',5:'/Game/DreamSeeker/Levels/LastRace/BP_LastRaceSwimmer'}
source_maps={-1:'/Game/UI/MainMenu/Menu_Lv',0:'/Game/Dreamhub_MemoryCauseway',1:'/Game/DreamSeeker/Levels/FirstRipple/LV_FirstRipple',2:'/Game/DreamSeeker/Levels/AgainstTheTide/LV_AgainstTheTide',3:'/Game/Level_3_Fishing',4:'/Game/Level_4_Maze',5:'/Game/DreamSeeker/Levels/LastRace/LV_TheLastRace',6:'/Game/DreamSeeker/FullGame/LV_Awakening'}
qa_maps={i:ROOT+('/Menu' if i==-1 else '/Hub' if i==0 else '/Ending' if i==6 else '/Dream'+str(i)) for i in source_maps}
layout=runpy.run_path(str(Path(__file__).parents[1]/'Maze/fish_maze_layout.py'));reef=[(x,0,z) for x,z in (layout['project'](*p) for p in layout['ROUTE'])]
bp=blueprint('BP_FullJourney');QC=ROOT+'/BP_FullJourney.BP_FullJourney_C'
for name,kind,value in (('Stage','int',0),('Waypoint','int',0),('NextKick','real',.5),('LeftNext','bool',True),('Ready','bool',False),('NextReport','real',0)):
 variable(bp,name,kind,value,name=='Stage')
for name,cls in tuple(('Entrance'+str(i),A.load_blueprint_class(HUB+'/BP_ChooseMemory')) for i in range(1,6))+(('Door',A.load_blueprint_class('/Game/DreamSeeker/FullGame/BP_FinalDoor')),):
 L.add_member_variable(bp,name,L.get_object_reference_type(cls));L.set_blueprint_variable_instance_editable(bp,name,True)
L.compile_blueprint(bp);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));g.remove_nodes(g.list_all_nodes());events={name:g.add_custom_event_node(name) for name in ('Control1','Control2','Control3','Control4','Control5','Pulse1','Pulse2','Pulse4','Pulse5')};L.compile_blueprint(bp)
def log(B,e,text):return B.do(e,'KismetSystemLibrary.PrintString',InString=text,bPrintToScreen='false',bPrintToLog='true').find_then_pin()
def delay(B,e,seconds):return B.do(e,'KismetSystemLibrary.Delay',Duration=str(seconds)).find_then_pin()
def teleport(B,e,target):
 n=B.do(e,'Actor.K2_SetActorLocation',NewLocation=target,bSweep='false');B.link(B.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),n.find_self_pin());return n.find_then_pin()
def enter(B,e,i):
 ref=B.read('Entrance'+str(i));loc=B.call('Actor.K2_GetActorLocation');B.link(ref,loc.find_self_pin());e=teleport(B,e,loc.find_output_pin('ReturnValue'));n=B.do(e,CH+':TryEnter');B.link(ref,n.find_self_pin());return n.find_then_pin()
def open_door(B,e):
 ref=B.read('Door');loc=B.call('Actor.K2_GetActorLocation');B.link(ref,loc.find_self_pin());e=teleport(B,e,loc.find_output_pin('ReturnValue'));n=B.do(e,DO+':TryOpen');B.link(ref,n.find_self_pin());return n.find_then_pin()
G=Graph(g,0);begin=L.add_event_override(bp,'ReceiveBeginPlay',unreal.IntPoint());stage_str=G.call('KismetStringLibrary.Conv_IntToString',InInt=G.read('Stage')).find_output_pin('ReturnValue');label=G.call('KismetStringLibrary.Concat_StrStr',A='FULL_GAME_QA_BEGIN STAGE ',B=stage_str).find_output_pin('ReturnValue');e=log(G,begin.find_then_pin(),label);e=delay(G,e,.2);pending=e;starts={}
for stage in (-1,0,1,2,3,4,5,6):
 b=G.branch(pending,G.math('EqualEqual_IntInt',A=G.read('Stage'),B=str(stage)));starts[stage]=b.find_then_pin();pending=b.find_else_pin()
# Exercise the production menu's actual public start action after the intro has had time to play.
e=delay(G,starts[-1],10);n=G.do(e,'/Script/UMG.WidgetBlueprintLibrary.GetAllWidgetsOfClass',WidgetClass=WP,TopLevelOnly='true');item=G.call('KismetArrayLibrary.Array_Get',TargetArray=n.find_output_pin('FoundWidgets'),Index='0').find_output_pin('Item');menu=A.load_asset('/Game/UI/MainMenu/W_MainMenu');castnode=G.pos(g.create_node_from_name('Utilities|Casting|CastToUserWidget',unreal.Vector2D(),[]));assert g.retarget_node_class(castnode,unreal.UserWidget.static_class(),menu.generated_class());G.link(n.find_then_pin(),castnode.find_execute_pin());G.link(item,castnode.find_input_pin('Object'));widget=next(p for p in castnode.list_output_pins() if str(p.get_pin_name()).startswith('As'));e=G.set(castnode.find_then_pin(),'Level To Open',qa_maps[0]+'.Hub',WP,widget);e=log(G,e,'FULL_GAME_QA_MENU_START');n=G.do(e,WP+':StartGame');G.link(widget,n.find_self_pin())
# Every hub visit checks the actual cloud availability and replay flags, not a parallel model.
e,saves=all_saves(G,starts[0],PREFIX);previous='true';checks='true';any_done='false'
for i,done in enumerate(saves,1):
 ref=G.read('Entrance'+str(i));expected=G.math('BooleanOR',A=done,B=previous);checks=G.math('BooleanAND',A=checks,B=G.math('EqualEqual_BoolBool',A=G.read('DreamAvailable',CH,ref),B=expected));checks=G.math('BooleanAND',A=checks,B=G.math('EqualEqual_BoolBool',A=G.read('IsComplete',CH,ref),B=done));previous=G.math('BooleanAND',A=previous,B=done);any_done=G.math('BooleanOR',A=any_done,B=done)
checks=G.math('BooleanAND',A=checks,B=G.math('EqualEqual_BoolBool',A=G.read('AllComplete',DO,G.read('Door')),B=previous));valid=G.branch(e,checks);log(G,valid.find_else_pin(),'FULL_GAME_QA_FAIL HUB_GATES');e=log(G,valid.find_then_pin(),'FULL_GAME_QA_HUB_GATES_PASS');fresh=G.branch(e,G.math('Not_PreBool',A=any_done))
e=enter(G,fresh.find_then_pin(),5);e=delay(G,e,.3);e=log(G,e,'FULL_GAME_QA_FUTURE_CLOUD_BLOCKED');e=open_door(G,e);e=delay(G,e,.3);blocked=G.branch(e,G.math('Not_PreBool',A=G.read('Entering',DO,G.read('Door'))));log(G,blocked.find_else_pin(),'FULL_GAME_QA_FAIL EARLY_DOOR');e=log(G,blocked.find_then_pin(),'FULL_GAME_QA_EARLY_DOOR_BLOCKED');enter(G,e,1)
pending=fresh.find_else_pin()
for i,done in enumerate(saves,1):
 needed=G.branch(pending,G.math('Not_PreBool',A=done));enter(G,needed.find_then_pin(),i);pending=needed.find_else_pin()
e=log(G,pending,'FULL_GAME_QA_ALL_FIVE_COMPLETE');open_door(G,e)
for i in (1,2,3,5):G.set(starts[i],'Ready','true')
# Attempting the maze exit before collection must not save; then traverse the real maze normally.
e=teleport(G,starts[4],','.join(str(v) for v in reef[-1]));e=delay(G,e,.3);n=G.do(e,'GameplayStatics.DoesSaveGameExist',SlotName=PREFIX+'04');safe=G.branch(n.find_then_pin(),G.math('Not_PreBool',A=n.find_output_pin('ReturnValue')));log(G,safe.find_else_pin(),'FULL_GAME_QA_FAIL MAZE_EARLY_EXIT');e=log(G,safe.find_then_pin(),'FULL_GAME_QA_MAZE_EARLY_EXIT_BLOCKED');e=teleport(G,e,','.join(str(v) for v in reef[0]));G.set(e,'Ready','true')
e=delay(G,starts[6],10);e=log(G,e,'FULL_GAME_QA_COMPLETE');G.do(e,'KismetSystemLibrary.ExecuteConsoleCommand',Command='ke * InpActEvt_E_K2Node_InputKeyEvent_0 E')
# Native controls: no forced completion, invulnerability or altered player speed.
T=Graph(g,15000);tick=L.add_event_override(bp,'ReceiveTick',unreal.IntPoint(0,14500));active=T.branch(tick.find_then_pin(),T.read('Ready'));pending=active.find_then_pin()
for i in (1,2,3,4,5):
 branch=T.branch(pending,T.math('EqualEqual_IntInt',A=T.read('Stage'),B=str(i)));T.do(branch.find_then_pin(),QC+':Control'+str(i));pending=branch.find_else_pin()
for i in (1,2,4,5):
 PC=paths[i]+'.'+paths[i].rsplit('/',1)[1]+'_C';pawn=A.load_asset(paths[i]);B=Graph(g,22000+i*6500);c,p=cast(B,events['Pulse'+str(i)].find_then_pin(),B.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),pawn);e=c.find_then_pin()
 if i in (2,5):e=B.branch(e,B.math('Not_PreBool',A=B.read('RaceLocked',PC,p))).find_then_pin()
 now=B.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue');ready=B.branch(e,B.math('GreaterEqual_DoubleDouble',A=now,B=B.read('NextKick')));e=B.set(ready.find_then_pin(),'NextKick',B.math('Add_DoubleDouble',A=now,B='.45'));side=B.branch(e,B.read('LeftNext'))
 for left in (True,False):
  n=B.do(side.find_then_pin() if left else side.find_else_pin(),PC+(':KickLeft' if left else ':KickRight'));B.link(p,n.find_self_pin());B.set(n.find_then_pin(),'LeftNext',str(not left).lower())
for i in (1,2,3,4,5):
 PC=paths[i]+'.'+paths[i].rsplit('/',1)[1]+'_C';pawn=A.load_asset(paths[i]);B=Graph(g,60000+i*7000);c,p=cast(B,events['Control'+str(i)].find_then_pin(),B.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),pawn);e=c.find_then_pin();loc=B.call('Actor.K2_GetActorLocation');B.link(p,loc.find_self_pin());xyz=B.call('KismetMathLibrary.BreakVector',InVec=loc.find_output_pin('ReturnValue'))
 if i==3:
  target=B.math('SelectFloat',A='-3800',B='-2260',bPickA=B.math('Greater_DoubleDouble',A=xyz.find_output_pin('Z'),B='2300'));diff=B.math('Subtract_DoubleDouble',A=target,B=xyz.find_output_pin('X'));e=B.set(e,'MoveLeft',B.math('Greater_DoubleDouble',A=diff,B='40'),PC,p);B.set(e,'MoveRight',B.math('Less_DoubleDouble',A=diff,B='-40'),PC,p);continue
 e=B.set(e,'UseMouseSteering','false',PC,p)
 if i in (1,4):
  points=[(250,0,-45),(3800,0,-45),(4800,0,-280),(6200,0,-280),(6800,0,-45),(10500,0,-45)] if i==1 else reef
  target=','.join(str(v) for v in points[-1])
  for index,point in reversed(list(enumerate(points[:-1]))):target=B.math('SelectVector',A=','.join(str(v) for v in point),B=target,bPickA=B.math('EqualEqual_IntInt',A=B.read('Waypoint'),B=str(index)))
  direction=B.math('GetDirectionUnitVector',From=loc.find_output_pin('ReturnValue'),To=target);e=B.set(e,'AimDirection',direction,PC,p)
  if i==1:e=B.set(e,'Sprinting',B.math('InRange_FloatFloat',Value=xyz.find_output_pin('X'),Min='7300',Max='8750',InclusiveMin='true',InclusiveMax='true'),PC,p)
  e=B.do(e,QC+':Pulse'+str(i)).find_then_pin();near=B.branch(e,B.math('BooleanAND',A=B.math('Less_DoubleDouble',A=B.math('Vector_Distance',V1=loc.find_output_pin('ReturnValue'),V2=target),B='85'),B=B.math('Less_IntInt',A=B.read('Waypoint'),B=str(len(points)-1))));B.set(near.find_then_pin(),'Waypoint',B.math('Add_IntInt',A=B.read('Waypoint'),B='1'))
 else:
  e=B.set(e,'AimDirection','1,0,0',PC,p)
  sprint='true' if i==5 else B.math('Greater_DoubleDouble',A=B.math('Sin',A=B.math('Multiply_DoubleDouble',A=B.math('Subtract_DoubleDouble',A=B.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue'),B='4'),B='.5711986643')),B='.05')
  e=B.set(e,'Sprinting',sprint,PC,p);B.do(e,QC+':Pulse'+str(i))
compile_save(bp)
# Clone complete worlds so production maps/saves are never used for completion tests.
for stage,source_map in source_maps.items():
 assert levels.load_level(source_map)
 assert unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),qa_maps[stage])
for stage in (1,2,3,4,5,6,-1,0):
 assert levels.load_level(qa_maps[stage]);items=actors.get_all_level_actors()
 for a in items:
  if a.get_class().get_name()=='BP_DreamCompletion_C':a.set_editor_property('SaveSlot',PREFIX+f'{stage:02d}');a.set_editor_property('ReturnWorld',A.load_asset(qa_maps[0]))
  if stage==0:
   if a.get_class().get_name()=='BP_ChooseMemory_C':
    index=a.get_editor_property('DreamIndex');a.set_editor_property('SavePrefix',PREFIX);a.set_editor_property('Destination',A.load_asset(qa_maps[index]))
   if a.get_class().get_name()=='BP_FinalDoor_C':a.set_editor_property('SavePrefix',PREFIX);a.set_editor_property('EndingWorld',A.load_asset(qa_maps[6]))
   if a.get_class().get_name() in ('BP_CloudCompletion_C','BP_DreamLockLight_C'):
    slot=a.get_editor_property('SaveSlot');a.set_editor_property('SaveSlot',PREFIX+slot[-2:])
 observer=actors.spawn_actor_from_class(bp.generated_class(),unreal.Vector());observer.set_actor_label('Isolated full-game journey');observer.set_editor_property('Stage',stage)
 if stage==0:
  for a in items:
   if a.get_class().get_name()=='BP_ChooseMemory_C':observer.set_editor_property('Entrance'+str(a.get_editor_property('DreamIndex')),a)
   if a.get_class().get_name()=='BP_FinalDoor_C':observer.set_editor_property('Door',a)
 assert unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),qa_maps[stage])
Path(unreal.Paths.project_saved_dir(),'FullGameQAManifest.json').write_text(json.dumps({'prefix':PREFIX,'maps':qa_maps},indent=2))
unreal.log('FULL_GAME_JOURNEY_QA_READY')
