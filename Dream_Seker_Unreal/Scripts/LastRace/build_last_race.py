"""The final swimming dream: race, impact, descent, blackout, saved hub return."""
import unreal,ast
from pathlib import Path
helper=Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py'
source=helper.read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace';BASE='/Game/DreamSeeker/Levels/AgainstTheTide';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway'
PC=ROOT+'/BP_LastRaceSwimmer.BP_LastRaceSwimmer_C';DC=ROOT+'/BP_LastRaceDirector.BP_LastRaceDirector_C';RC=ROOT+'/BP_LastRaceRival.BP_LastRaceRival_C';LC='/Game/DreamSeeker/Blueprints/Components/BPC_Lucidity.BPC_Lucidity_C'
path=ROOT+'/BP_LastRaceSwimmer';pawn=A.load_asset(path) if A.does_asset_exist(path) else A.duplicate_asset(BASE+'/BP_RaceSwimmer',path)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(pawn));G=Graph(g,60000)
for n in g.list_all_nodes():
 if str(n.get_node_title()).replace(' ','')=='ConsumeLucidity':
  pin=n.find_input_pin('Amount');links=pin.list_connected_pins()
  if links:
   old=links[0];pin.break_pin_links();available=G.math('FMax',A=G.math('Subtract_DoubleDouble',A=G.read('CurrentLucidity',LC,G.read('Lucidity')),B='1'),B='0');G.put(pin,G.math('FMin',A=old,B=available))
L.compile_blueprint(pawn);cdo=unreal.get_default_object(pawn.generated_class());cdo.set_editor_property('AllowRhythmRecovery',False);cdo.set_editor_property('RaceLocked',True)
compile_save(pawn)
# Opponents reuse the new hand-drawn sheet, with independent stroke animation.
rival=blueprint('BP_LastRaceRival');L.add_member_variable(rival,'InkMID',L.get_object_reference_type(unreal.MaterialInstanceDynamic.static_class()));L.compile_blueprint(rival)
rig=component(rival,unreal.SceneComponent,'InkRig');quad=component(rival,unreal.StaticMeshComponent,'InkQuad');quad.set_static_mesh(A.load_asset('/Engine/BasicShapes/Plane'));quad.set_material(0,A.load_asset('/Game/DreamSeeker/PlayerArt/M_NaiaInk'));quad.set_collision_profile_name('NoCollision');quad.set_editor_property('relative_rotation',unreal.Rotator(-90,0,0));quad.set_editor_property('relative_scale3d',unreal.Vector(2.1,2.1,1))
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(rival));g.remove_nodes(g.list_all_nodes());G=Graph(g,0)
b=L.add_event_override(rival,'ReceiveBeginPlay',unreal.IntPoint());n=G.do(b.find_then_pin(),'PrimitiveComponent.CreateDynamicMaterialInstance',ElementIndex='0');G.link(G.read('InkQuad'),n.find_self_pin());e=G.set(n.find_then_pin(),'InkMID',n.find_output_pin('ReturnValue'));n=G.do(e,'MaterialInstanceDynamic.SetScalarParameterValue',ParameterName='CellY',Value='768');G.link(G.read('InkMID'),n.find_self_pin())
tick=L.add_event_override(rival,'ReceiveTick',unreal.IntPoint(0,1500));T=Graph(g,1800)
frame=T.math('Multiply_IntInt',A=T.math('Percent_IntInt',A=T.math('FTrunc',A=T.math('Multiply_DoubleDouble',A=T.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue'),B='7')),B='4'),B='192')
n=T.do(tick.find_then_pin(),'MaterialInstanceDynamic.SetScalarParameterValue',ParameterName='CellX',Value=frame);T.link(T.read('InkMID'),n.find_self_pin());compile_save(rival)
director=blueprint('BP_LastRaceDirector')
for name,kind,default in (('Phase','int',0),('PhaseTime','real',0.0),('RaceTime','real',0.0),('ImpactX','real',10880.0),('Completed','bool',False),('ImpactTriggered','bool',False),('Rival1X','real',350.0),('Rival2X','real',350.0),('Rival3X','real',350.0)):
 variable(director,name,kind,default,name=='ImpactX')
refs={'Player':pawn.generated_class(),'Rival1':rival.generated_class(),'Rival2':rival.generated_class(),'Rival3':rival.generated_class(),'Wall':unreal.StaticMeshActor.static_class(),'Completion':A.load_blueprint_class(HUB+'/BP_DreamCompletion'),'ReturnActor':unreal.Actor.static_class(),'Sun':unreal.LightComponent.static_class(),'Fill':unreal.LightComponent.static_class(),'Warm':unreal.LightComponent.static_class(),'Sky':unreal.SkyLightComponent.static_class()}
refs.update({'Lamp'+str(i):unreal.LightComponent.static_class() for i in range(1,8)})
for name,kind in refs.items():
 L.add_member_variable(director,name,L.get_object_reference_type(kind));L.set_blueprint_variable_instance_editable(director,name,name!='Player')
L.compile_blueprint(director)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(director));g.remove_nodes(g.list_all_nodes());impact=g.add_custom_event_node('BeginImpact');L.compile_blueprint(director);G=Graph(g,0)
b=L.add_event_override(director,'ReceiveBeginPlay',unreal.IntPoint());c,p=cast(G,b.find_then_pin(),G.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),pawn);e=G.set(c.find_then_pin(),'Player',p);e=G.set(e,'AllowRhythmRecovery','false',PC,p);e=G.set(e,'RaceLocked','true',PC,p)
manager=G.call('GameplayStatics.GetPlayerCameraManager').find_output_pin('ReturnValue');n=G.do(e,'PlayerCameraManager.SetManualCameraFade',InFadeAmount='0',Color='(R=0,G=0,B=0,A=1)',bInFadeAudio='false');G.link(manager,n.find_self_pin())
# Controlled impact is the only failure outcome; it cannot award an early victory.
F=Graph(g,9000);once=F.branch(impact.find_then_pin(),F.math('EqualEqual_IntInt',A=F.read('Phase'),B='1'));e=F.set(once.find_then_pin(),'ImpactTriggered','true');e=F.set(e,'Phase','2');e=F.set(e,'PhaseTime','0');p=F.read('Player');e=F.set(e,'RaceLocked','true',PC,p);e=F.set(e,'StrokePower','0',PC,p);e=F.set(e,'Sprinting','false',PC,p)
n=F.do(e,'MovementComponent.StopMovementImmediately');F.link(F.read('CharacterMovement',PC,p),n.find_self_pin());e=n.find_then_pin()
n=F.do(e,'CharacterMovementComponent.DisableMovement');F.link(F.read('CharacterMovement',PC,p),n.find_self_pin());e=n.find_then_pin()
pc=F.call('GameplayStatics.GetPlayerController').find_output_pin('ReturnValue')
for ref in (p,F.read('ReturnActor')):
 n=F.do(e,'Actor.DisableInput',PlayerController=pc);F.link(ref,n.find_self_pin());e=n.find_then_pin()
loc=F.call('KismetMathLibrary.MakeVector',X=F.read('ImpactX'),Y='0',Z='-45').find_output_pin('ReturnValue');n=F.do(e,'Actor.K2_SetActorLocation',NewLocation=loc,bSweep='false');F.link(p,n.find_self_pin());e=n.find_then_pin()
n=F.do(e,'Actor.SetActorHiddenInGame',bNewHidden='false');F.link(F.read('Wall'),n.find_self_pin());e=n.find_then_pin()
for ref in ('LucidityWidget','KickRhythmCue'):
 n=F.do(e,'SceneComponent.SetVisibility',bNewVisibility='false',bPropagateToChildren='true');F.link(F.read(ref,PC,p),n.find_self_pin());e=n.find_then_pin()
n=F.do(e,'MaterialInstanceDynamic.SetScalarParameterValue',ParameterName='CellX',Value='576');F.link(F.read('Ink MID',PC,p),n.find_self_pin())
tick=L.add_event_override(director,'ReceiveTick',unreal.IntPoint(0,17000));T=Graph(g,17500);dt=tick.find_output_pin('DeltaSeconds');p=T.read('Player')
e=T.set(tick.find_then_pin(),'PhaseTime',T.math('Add_DoubleDouble',A=T.read('PhaseTime'),B=dt))
branches={};pending=e
for phase in range(5):
 br=T.branch(pending,T.math('EqualEqual_IntInt',A=T.read('Phase'),B=str(phase)));branches[phase]=br.find_then_pin();pending=br.find_else_pin()
go=T.branch(branches[0],T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='4'));e=T.set(go.find_then_pin(),'Phase','1');e=T.set(e,'PhaseTime','0');T.set(e,'RaceLocked','false',PC,p)
e=T.set(branches[1],'RaceTime',T.math('Add_DoubleDouble',A=T.read('RaceTime'),B=dt))
for i,speed in ((1,430),(2,390),(3,410)):
 e=T.set(e,'Rival'+str(i)+'X',T.math('Add_DoubleDouble',A=T.read('Rival'+str(i)+'X'),B=T.math('Multiply_DoubleDouble',A=dt,B=str(speed))))
 xyz=T.call('KismetMathLibrary.MakeVector',X=T.read('Rival'+str(i)+'X'),Y=str(-300*i),Z='-45').find_output_pin('ReturnValue');n=T.do(e,'Actor.K2_SetActorLocation',NewLocation=xyz);T.link(T.read('Rival'+str(i)),n.find_self_pin());e=n.find_then_pin()
loc=T.call('Actor.K2_GetActorLocation');T.link(p,loc.find_self_pin());x=T.call('KismetMathLibrary.BreakVector',InVec=loc.find_output_pin('ReturnValue')).find_output_pin('X');hit=T.branch(e,T.math('GreaterEqual_DoubleDouble',A=x,B=T.read('ImpactX')));T.do(hit.find_then_pin(),DC+':BeginImpact')
settled=T.branch(branches[2],T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='1.1'));e=T.set(settled.find_then_pin(),'Phase','3');e=T.set(e,'PhaseTime','0')
for i in (1,2,3):
 n=T.do(e,'Actor.SetActorHiddenInGame',bNewHidden='true');T.link(T.read('Rival'+str(i)),n.find_self_pin());e=n.find_then_pin()
# Smooth sinking and a staged light falloff precede the final black screen.
u=T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.read('PhaseTime'),B='8'),Min='0',Max='1');smooth=T.math('Multiply_DoubleDouble',A=T.math('Multiply_DoubleDouble',A=u,B=u),B=T.math('Subtract_DoubleDouble',B=T.math('Multiply_DoubleDouble',A=u,B='2'),A='3'))
xyz=T.call('KismetMathLibrary.MakeVector',X=T.math('Subtract_DoubleDouble',A=T.read('ImpactX'),B=T.math('Multiply_DoubleDouble',A=smooth,B='80')),Y='0',Z=T.math('Subtract_DoubleDouble',B=T.math('Multiply_DoubleDouble',A=smooth,B='1020'),A='-45')).find_output_pin('ReturnValue');n=T.do(branches[3],'Actor.K2_SetActorLocation',NewLocation=xyz,bSweep='false');T.link(p,n.find_self_pin());e=n.find_then_pin()
rot=T.call('KismetMathLibrary.MakeRotator',Pitch=T.math('Multiply_DoubleDouble',A=smooth,B='62')).find_output_pin('ReturnValue');n=T.do(e,'SceneComponent.K2_SetRelativeRotation',NewRotation=rot);T.link(T.read('InkRig',PC,p),n.find_self_pin());e=n.find_then_pin()
fade=T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.math('Subtract_DoubleDouble',A=T.read('PhaseTime'),B='1'),B='7'),Min='0',Max='1')
remaining=T.math('Subtract_DoubleDouble',B=fade,A='1')
for name,base in (('Sun',.25),('Fill',.28),('Warm',.05)):
 n=T.do(e,'LightComponent.SetIntensity',NewIntensity=T.math('Multiply_DoubleDouble',A=remaining,B=str(base)));T.link(T.read(name),n.find_self_pin());e=n.find_then_pin()
n=T.do(e,'SkyLightComponent.SetIntensity',NewIntensity=T.math('Multiply_DoubleDouble',A=remaining,B='.18'));T.link(T.read('Sky'),n.find_self_pin());e=n.find_then_pin()
for i in range(1,8):
 lampfade=T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.math('Subtract_DoubleDouble',A=T.read('PhaseTime'),B=str((7-i)*.45)),B='1.8'),Min='0',Max='1')
 intensity=T.math('Multiply_DoubleDouble',A=T.math('Subtract_DoubleDouble',B=lampfade,A='1'),B='65');n=T.do(e,'LightComponent.SetIntensity',NewIntensity=intensity);T.link(T.read('Lamp'+str(i)),n.find_self_pin());e=n.find_then_pin()
n=T.do(e,'PlayerCameraManager.SetManualCameraFade',InFadeAmount=fade,Color='(R=0,G=0,B=0,A=1)',bInFadeAudio='false');T.link(T.call('GameplayStatics.GetPlayerCameraManager').find_output_pin('ReturnValue'),n.find_self_pin());e=n.find_then_pin()
done=T.branch(e,T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='8'));e=T.set(done.find_then_pin(),'Phase','4');e=T.set(e,'PhaseTime','0');T.set(e,'CurrentLucidity','0',LC,T.read('Lucidity',PC,p))
finish=T.branch(branches[4],T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='1.2'));e=T.set(finish.find_then_pin(),'Phase','5');e=T.set(e,'Completed','true');n=T.do(e,HUB+'/BP_DreamCompletion.BP_DreamCompletion_C:CompleteDream');T.link(T.read('Completion'),n.find_self_pin())
compile_save(director)
# No outcome prompt or HUD interrupts the impact and descent.
hud=blueprint('BP_LastRaceHUD',unreal.HUD);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(hud));g.remove_nodes(g.list_all_nodes());H=Graph(g,0)
d=L.add_event_override(hud,'ReceiveDrawHUD',unreal.IntPoint());n=H.do(d.find_then_pin(),'GameplayStatics.GetActorOfClass',ActorClass=DC);c,m=cast(H,n.find_then_pin(),n.find_output_pin('ReturnValue'),director)
visible=H.branch(c.find_then_pin(),H.math('Less_IntInt',A=H.read('Phase',DC,m),B='2'));phase=H.read('Phase',DC,m);age=H.read('RaceTime',DC,m)
title=H.math('SelectString',A='THE LAST RACE',B='',bPickA=H.math('Less_DoubleDouble',A=age,B='5'))
e=H.do(visible.find_then_pin(),'HUD.DrawText',Text=title,ScreenX='45',ScreenY='45',Scale='2.0',TextColor='(R=.62,G=.72,B=.85,A=1)').find_then_pin()
count=H.branch(e,H.math('EqualEqual_IntInt',A=phase,B='0'));n=H.do(count.find_then_pin(),'HUD.DrawText',Text='FIND YOUR RHYTHM',ScreenX='560',ScreenY='270',Scale='2',TextColor='(R=.75,G=.83,B=.94,A=1)');H.do(n.find_then_pin(),'HUD.DrawText',Text='A / D kick   MOUSE aim   SHIFT sprint',ScreenX='520',ScreenY='325',Scale='1.4',TextColor='(R=.75,G=.83,B=.94,A=1)')
tips=H.branch(count.find_else_pin(),H.math('Less_DoubleDouble',A=age,B='8'));H.do(tips.find_then_pin(),'HUD.DrawText',Text='Keep swimming. In this dream, lucidity does not return.',ScreenX='45',ScreenY='100',Scale='1.3',TextColor='(R=.64,G=.72,B=.84,A=1)');compile_save(hud)
mode=blueprint('BP_LastRaceMode',unreal.GameModeBase);L.compile_blueprint(mode);cdo=unreal.get_default_object(mode.generated_class());cdo.set_editor_property('default_pawn_class',pawn.generated_class());cdo.set_editor_property('hud_class',hud.generated_class());assert A.save_loaded_asset(mode,False)
unreal.log('LAST_RACE_GAMEPLAY_READY')
