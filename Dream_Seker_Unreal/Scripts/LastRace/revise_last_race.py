"""Rebuild the final memory as a legible race with a continuous accident sequence."""
import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
# Resolve wildcard numeric pins from connected values before assigning literal constants.
def typed_math(self,name,**values):
 ordered={k:v for k,v in values.items() if hasattr(v,'try_create_connection')}
 ordered.update({k:v for k,v in values.items() if not hasattr(v,'try_create_connection')})
 return self.call('KismetMathLibrary.'+name,**ordered).find_output_pin('ReturnValue')
Graph.math=typed_math
ROOT='/Game/DreamSeeker/Levels/LastRace';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway'
PC=ROOT+'/BP_LastRaceSwimmer.BP_LastRaceSwimmer_C';DC=ROOT+'/BP_LastRaceDirector.BP_LastRaceDirector_C';LC='/Game/DreamSeeker/Blueprints/Components/BPC_Lucidity.BPC_Lucidity_C'
pawn=A.load_asset(ROOT+'/BP_LastRaceSwimmer');director=A.load_asset(ROOT+'/BP_LastRaceDirector')
# In a pool race the swimmer stays in her lane. The other swimming dreams retain mouse aiming.
cdo=unreal.get_default_object(pawn.generated_class());cdo.set_editor_property('UseMouseSteering',False);cdo.set_editor_property('AimDirection',unreal.Vector(1,0,0));cdo.set_editor_property('AllowRhythmRecovery',False)
compile_save(pawn)
for name,kind,value in (('RacePosition','int',1),('RaceProgress','real',0),('ApproachX','real',0),('ApproachZ','real',-45),('ApproachSpeed','real',0),('ApproachDuration','real',.5)):
 variable(director,name,kind,value)
unreal.get_default_object(director.generated_class()).set_editor_property('ImpactX',10820)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(director));g.remove_nodes(g.list_all_nodes())
approach=g.add_custom_event_node('BeginApproach');impact=g.add_custom_event_node('BeginImpact');L.compile_blueprint(director)

def curve(B,u):
 return B.math('Multiply_DoubleDouble',A=B.math('Multiply_DoubleDouble',A=u,B=u),B=B.math('Subtract_DoubleDouble',A='3',B=B.math('Multiply_DoubleDouble',A=u,B='2')))
def alpha(B,t,d):return B.math('FClamp',Value=B.math('Divide_DoubleDouble',A=t,B=str(d)),Min='0',Max='1')
def location(B,e,x,z):
 n=B.do(e,'Actor.K2_SetActorLocation',NewLocation=B.call('KismetMathLibrary.MakeVector',X=x,Y='0',Z=z).find_output_pin('ReturnValue'),bSweep='false');B.link(B.read('Player'),n.find_self_pin());return n.find_then_pin()
def rotate(B,e,pitch):
 n=B.do(e,'SceneComponent.K2_SetRelativeRotation',NewRotation=B.call('KismetMathLibrary.MakeRotator',Roll='-90',Pitch=pitch,Yaw='0').find_output_pin('ReturnValue'));B.link(B.read('InkQuad',PC,B.read('Player')),n.find_self_pin());return n.find_then_pin()
def camera_fade(B,e,amount):
 n=B.do(e,'PlayerCameraManager.SetManualCameraFade',InFadeAmount=amount,Color='(R=0,G=0,B=0,A=1)',bInFadeAudio='false');B.link(B.call('GameplayStatics.GetPlayerCameraManager').find_output_pin('ReturnValue'),n.find_self_pin());return n.find_then_pin()
G=Graph(g,0);b=L.add_event_override(director,'ReceiveBeginPlay',unreal.IntPoint());castnode,p=cast(G,b.find_then_pin(),G.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),pawn);e=G.set(castnode.find_then_pin(),'Player',p)
for name,value in (('RaceLocked','true'),('UseMouseSteering','false'),('AimDirection','1,0,0'),('AllowRhythmRecovery','false')):e=G.set(e,name,value,PC,p)
e=camera_fade(G,e,'0');n=G.do(e,'GameplayStatics.SpawnSound2D',Sound=ROOT+'/Audio/SW_LastPoolAmbience.SW_LastPoolAmbience',VolumeMultiplier='.4',bAutoDestroy='false');G.set(n.find_then_pin(),'AmbientAudio',n.find_output_pin('ReturnValue'))
# Capture the real position/velocity at the handoff; no snapping to a scripted start.
F=Graph(g,6000);once=F.branch(approach.find_then_pin(),F.math('EqualEqual_IntInt',A=F.read('Phase'),B='1'));e=F.set(once.find_then_pin(),'Phase','6');e=F.set(e,'PhaseTime','0');p=F.read('Player')
loc=F.call('Actor.K2_GetActorLocation');F.link(p,loc.find_self_pin());xyz=F.call('KismetMathLibrary.BreakVector',InVec=loc.find_output_pin('ReturnValue'))
e=F.set(e,'ApproachX',xyz.find_output_pin('X'));e=F.set(e,'ApproachZ',xyz.find_output_pin('Z'))
vel=F.call('Actor.GetVelocity');F.link(p,vel.find_self_pin());speed=F.call('KismetMathLibrary.BreakVector',InVec=vel.find_output_pin('ReturnValue')).find_output_pin('X');e=F.set(e,'ApproachSpeed',F.math('FMax',A=speed,B='180'))
distance=F.math('Subtract_DoubleDouble',A=F.read('ImpactX'),B=F.read('ApproachX'));duration=F.math('FClamp',Value=F.math('Divide_DoubleDouble',A=distance,B=F.read('ApproachSpeed')),Min='.32',Max='1.35');e=F.set(e,'ApproachDuration',duration)
e=F.set(e,'RaceLocked','true',PC,p);e=F.set(e,'Sprinting','false',PC,p)
for func in ('MovementComponent.StopMovementImmediately','CharacterMovementComponent.DisableMovement'):
 n=F.do(e,func);F.link(F.read('CharacterMovement',PC,p),n.find_self_pin());e=n.find_then_pin()
# Suspend pawn animation/rotation during choreography; the director now owns the ink plane.
n=F.do(e,'Actor.SetActorTickEnabled',bEnabled='false');F.link(p,n.find_self_pin());e=n.find_then_pin()
for ref in ('LucidityWidget','KickRhythmCue'):
 n=F.do(e,'SceneComponent.SetVisibility',bNewVisibility='false',bPropagateToChildren='true');F.link(F.read(ref,PC,p),n.find_self_pin());e=n.find_then_pin()
# Contact starts only after the continuous approach has actually reached the fixed end wall.
F=Graph(g,11000);once=F.branch(impact.find_then_pin(),F.math('EqualEqual_IntInt',A=F.read('Phase'),B='6'));e=F.set(once.find_then_pin(),'ImpactTriggered','true');e=F.set(e,'Phase','2');e=F.set(e,'PhaseTime','0');p=F.read('Player')
pc=F.call('GameplayStatics.GetPlayerController').find_output_pin('ReturnValue')
for ref in (F.read('ReturnActor'),):
 n=F.do(e,'Actor.DisableInput',PlayerController=pc);F.link(ref,n.find_self_pin());e=n.find_then_pin()
n=F.do(e,'MaterialInstanceDynamic.SetScalarParameterValue',ParameterName='CellX',Value='576');F.link(F.read('Ink MID',PC,p),n.find_self_pin());e=n.find_then_pin()
e=F.do(e,'GameplayStatics.PlaySound2D',Sound=ROOT+'/Audio/SW_LastWallImpact.SW_LastWallImpact',VolumeMultiplier='.65').find_then_pin()
valid=F.branch(e,F.call('KismetSystemLibrary.IsValid',Object=F.read('AmbientAudio')).find_output_pin('ReturnValue'));n=F.do(valid.find_then_pin(),'AudioComponent.FadeOut',FadeOutDuration='6',FadeVolumeLevel='0');F.link(F.read('AmbientAudio'),n.find_self_pin())
# All phases use elapsed game time, not frame counts. Pausing also pauses the race/cinematic.
tick=L.add_event_override(director,'ReceiveTick',unreal.IntPoint(0,15000));T=Graph(g,15500);dt=tick.find_output_pin('DeltaSeconds');p=T.read('Player');e=T.set(tick.find_then_pin(),'PhaseTime',T.math('Add_DoubleDouble',A=T.read('PhaseTime'),B=dt))
# Opponents remain in their lanes, reach the end wall, and stay visible during the accident.
active='false'
for phase in (1,6,2,3):active=T.math('BooleanOR',A=T.math('EqualEqual_IntInt',A=T.read('Phase'),B=str(phase)),B=active)
race=T.branch(e,active);r=T.set(race.find_then_pin(),'RaceTime',T.math('Add_DoubleDouble',A=T.read('RaceTime'),B=dt))
for i,base in ((1,410),(2,382),(3,397)):
 surge=T.math('Multiply_DoubleDouble',A=T.math('Sin',A=T.math('Add_DoubleDouble',A=T.math('Multiply_DoubleDouble',A=T.read('RaceTime'),B=str(.6+i*.1)),B=str(i))),B='18')
 speed=T.math('Add_DoubleDouble',A=surge,B=str(base));rx=T.math('FMin',A=T.math('Add_DoubleDouble',A=T.read('Rival'+str(i)+'X'),B=T.math('Multiply_DoubleDouble',A=dt,B=speed)),B='10815');r=T.set(r,'Rival'+str(i)+'X',rx)
 bob=T.math('Multiply_DoubleDouble',A=T.math('Sin',A=T.math('Multiply_DoubleDouble',A=T.read('RaceTime'),B=str(5+i))),B='3')
 n=T.do(r,'Actor.K2_SetActorLocation',NewLocation=T.call('KismetMathLibrary.MakeVector',X=T.read('Rival'+str(i)+'X'),Y=str(-300*i),Z=T.math('Add_DoubleDouble',A=bob,B='-45')).find_output_pin('ReturnValue'));T.link(T.read('Rival'+str(i)),n.find_self_pin());r=n.find_then_pin()
# A Sequence continues the state machine regardless of whether the race has started.
# Join both branches into a small custom event rather than running the state machine twice.
update=g.add_custom_event_node('AdvancePhase');L.compile_blueprint(director)
T.do(r,DC+':AdvancePhase');T.do(race.find_else_pin(),DC+':AdvancePhase')
T=Graph(g,25500);p=T.read('Player');dt=tick.find_output_pin('DeltaSeconds');pending=update.find_then_pin();branches={}
for phase in (0,1,6,2,3,4):
 br=T.branch(pending,T.math('EqualEqual_IntInt',A=T.read('Phase'),B=str(phase)));branches[phase]=br.find_then_pin();pending=br.find_else_pin()
go=T.branch(branches[0],T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='3.6'));e=T.set(go.find_then_pin(),'Phase','1');e=T.set(e,'PhaseTime','0');T.set(e,'RaceLocked','false',PC,p)
# Constrain only this race to the surface and forward swimming; no mouse-depth escape from the wall.
e=T.set(branches[1],'AimDirection','1,0,0',PC,p);e=T.set(e,'UseMouseSteering','false',PC,p)
loc=T.call('Actor.K2_GetActorLocation');T.link(p,loc.find_self_pin());px=T.call('KismetMathLibrary.BreakVector',InVec=loc.find_output_pin('ReturnValue')).find_output_pin('X');e=location(T,e,T.math('FMax',A=px,B='350'),'-45')
rank='1'
for i in (1,2,3):rank=T.math('Add_IntInt',A=T.math('SelectInt',A='1',B='0',bPickA=T.math('Greater_DoubleDouble',A=T.read('Rival'+str(i)+'X'),B=px)),B=rank)
e=T.set(e,'RacePosition',rank);e=T.set(e,'RaceProgress',T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.math('Subtract_DoubleDouble',A=px,B='350'),B='10470'),Min='0',Max='1'))
hit=T.branch(e,T.math('GreaterEqual_DoubleDouble',A=px,B='10580'));T.do(hit.find_then_pin(),DC+':BeginApproach')
# Cubic Hermite approach preserves incoming velocity and reaches contact with forward momentum.
u=T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.read('PhaseTime'),B=T.read('ApproachDuration')),Min='0',Max='1');u2=T.math('Multiply_DoubleDouble',A=u,B=u);u3=T.math('Multiply_DoubleDouble',A=u2,B=u)
h01=T.math('Subtract_DoubleDouble',A=T.math('Multiply_DoubleDouble',A=u2,B='3'),B=T.math('Multiply_DoubleDouble',A=u3,B='2'))
h10=T.math('Add_DoubleDouble',A=T.math('Subtract_DoubleDouble',A=u3,B=T.math('Multiply_DoubleDouble',A=u2,B='2')),B=u);h11=T.math('Subtract_DoubleDouble',A=u3,B=u2)
delta=T.math('Subtract_DoubleDouble',A=T.read('ImpactX'),B=T.read('ApproachX'));starttan=T.math('Multiply_DoubleDouble',A=T.read('ApproachSpeed'),B=T.read('ApproachDuration'));endtan=T.math('Multiply_DoubleDouble',A=T.read('ApproachDuration'),B='350')
x=T.math('Add_DoubleDouble',A=T.read('ApproachX'),B=T.math('Add_DoubleDouble',A=T.math('Multiply_DoubleDouble',A=delta,B=h01),B=T.math('Add_DoubleDouble',A=T.math('Multiply_DoubleDouble',A=starttan,B=h10),B=T.math('Multiply_DoubleDouble',A=endtan,B=h11))))
e=location(T,branches[6],x,'-45');e=T.set(e,'RaceProgress','1');done=T.branch(e,T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B=T.read('ApproachDuration')));T.do(done.find_then_pin(),DC+':BeginImpact')
# A short compression, eased recoil and stunned settle replace the old hard stop/teleport.
compression=alpha(T,T.read('PhaseTime'),.04);compression=T.math('Multiply_DoubleDouble',A=T.math('Subtract_DoubleDouble',A='1',B=T.math('Multiply_DoubleDouble',A=T.math('Subtract_DoubleDouble',A='1',B=compression),B=T.math('Subtract_DoubleDouble',A='1',B=compression))),B='7')
recoil=curve(T,alpha(T,T.math('Subtract_DoubleDouble',A=T.read('PhaseTime'),B='.04'),.72));x=T.math('Subtract_DoubleDouble',A=T.math('Add_DoubleDouble',A=T.read('ImpactX'),B=compression),B=T.math('Multiply_DoubleDouble',A=recoil,B='39'));z=T.math('Subtract_DoubleDouble',A='-45',B=T.math('Multiply_DoubleDouble',A=recoil,B='12'))
e=location(T,branches[2],x,z);e=rotate(T,e,T.math('Multiply_DoubleDouble',A=recoil,B='-12'))
flash=T.math('Multiply_DoubleDouble',A=T.math('Sin',A=T.math('Multiply_DoubleDouble',A=alpha(T,T.read('PhaseTime'),.24),B='3.14159265')),B='.08');e=camera_fade(T,e,flash)
fov=T.math('Subtract_DoubleDouble',A='52',B=T.math('Multiply_DoubleDouble',A=recoil,B='2'));n=T.do(e,'CameraComponent.SetFieldOfView',InFieldOfView=fov);T.link(T.read('Memory camera',PC,p),n.find_self_pin());e=n.find_then_pin()
settled=T.branch(e,T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='1.0'));e=T.set(settled.find_then_pin(),'Phase','3');T.set(e,'PhaseTime','0')
# From the exact recoil endpoint, drift down with no animation fighting the director.
s=curve(T,alpha(T,T.read('PhaseTime'),10));x=T.math('Subtract_DoubleDouble',A=T.math('Subtract_DoubleDouble',A=T.read('ImpactX'),B='32'),B=T.math('Multiply_DoubleDouble',A=s,B='110'));z=T.math('Subtract_DoubleDouble',A='-57',B=T.math('Multiply_DoubleDouble',A=s,B='1020'))
e=location(T,branches[3],x,z);e=rotate(T,e,T.math('Subtract_DoubleDouble',A='-12',B=T.math('Multiply_DoubleDouble',A=s,B='50')))
fade=curve(T,alpha(T,T.math('Subtract_DoubleDouble',A=T.read('PhaseTime'),B='1'),9));remaining=T.math('Subtract_DoubleDouble',A='1',B=fade)
for name,base in (('Sun',.25),('Fill',.28),('Warm',.05),('Sky',.18)):
 n=T.do(e,('SkyLightComponent' if name=='Sky' else 'LightComponent')+'.SetIntensity',NewIntensity=T.math('Multiply_DoubleDouble',A=remaining,B=str(base)));T.link(T.read(name),n.find_self_pin());e=n.find_then_pin()
for i in range(1,8):
 lampfade=curve(T,alpha(T,T.math('Subtract_DoubleDouble',A=T.read('PhaseTime'),B=str((7-i)*.45)),2.4));n=T.do(e,'LightComponent.SetIntensity',NewIntensity=T.math('Multiply_DoubleDouble',A=T.math('Subtract_DoubleDouble',A='1',B=lampfade),B='65'));T.link(T.read('Lamp'+str(i)),n.find_self_pin());e=n.find_then_pin()
e=camera_fade(T,e,fade);done=T.branch(e,T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='10'));e=T.set(done.find_then_pin(),'Phase','4');e=T.set(e,'PhaseTime','0');T.set(e,'CurrentLucidity','0',LC,T.read('Lucidity',PC,p))
# The seal means the accident has been remembered, not that she won or woke from her coma.
finish=T.branch(branches[4],T.math('GreaterEqual_DoubleDouble',A=T.read('PhaseTime'),B='4.8'));e=T.set(finish.find_then_pin(),'Phase','5');e=T.set(e,'Completed','true');n=T.do(e,HUB+'/BP_DreamCompletion.BP_DreamCompletion_C:CompleteDream');T.link(T.read('Completion'),n.find_self_pin());compile_save(director)
# Race broadcast HUD: starting signal, place, lane, clock and final-length progress.
hud=A.load_asset(ROOT+'/BP_LastRaceHUD');g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(hud));g.remove_nodes(g.list_all_nodes());H=Graph(g,0)
d=L.add_event_override(hud,'ReceiveDrawHUD',unreal.IntPoint());n=H.do(d.find_then_pin(),'GameplayStatics.GetActorOfClass',ActorClass=DC);c,m=cast(H,n.find_then_pin(),n.find_output_pin('ReturnValue'),director)
def text(e,s,x,y,scale='1.25',color='(R=.82,G=.89,B=.94,A=1)'):
 return H.do(e,'HUD.DrawText',Text=s,ScreenX=x,ScreenY=y,Scale=scale,TextColor=color).find_then_pin()
def string(pin):return H.call('KismetStringLibrary.Conv_IntToString',InInt=pin).find_output_pin('ReturnValue')
def cat(a,b):return H.call('KismetStringLibrary.Concat_StrStr',A=a,B=b).find_output_pin('ReturnValue')
phase=H.read('Phase',DC,m);active=H.math('BooleanOR',A=H.math('Less_IntInt',A=phase,B='2'),B=H.math('EqualEqual_IntInt',A=phase,B='6'));show=H.branch(c.find_then_pin(),active)
e=H.do(show.find_then_pin(),'HUD.DrawRect',RectColor='(R=.01,G=.025,B=.04,A=.78)',ScreenX='28',ScreenY='28',ScreenW='332',ScreenH='164').find_then_pin()
e=text(e,'FINAL HEAT  /  LANE 4','46','42','1.45');e=text(e,cat(cat('POSITION  ',string(H.read('RacePosition',DC,m))),' / 4'),'46','77','1.55')
seconds=H.math('FTrunc',A=H.read('RaceTime',DC,m));e=text(e,cat(cat('TIME  ',string(seconds)),' s'),'46','111')
e=text(e,'FINAL LENGTH','46','146','1.05');e=H.do(e,'HUD.DrawRect',RectColor='(R=.13,G=.21,B=.26,A=1)',ScreenX='170',ScreenY='151',ScreenW='168',ScreenH='7').find_then_pin();e=H.do(e,'HUD.DrawRect',RectColor='(R=.52,G=.77,B=.84,A=1)',ScreenX='170',ScreenY='151',ScreenW=H.math('Multiply_DoubleDouble',A=H.read('RaceProgress',DC,m),B='168'),ScreenH='7').find_then_pin()
count=H.branch(e,H.math('EqualEqual_IntInt',A=phase,B='0'));sx=H.math('Subtract_DoubleDouble',A=H.math('Divide_DoubleDouble',A=d.find_output_pin('SizeX'),B='2'),B='210')
remaining=H.math('FMax',A=H.math('Subtract_DoubleDouble',A='3.6',B=H.read('PhaseTime',DC,m)),B='1');countstr=string(H.math('FCeil',A=H.math('FMin',A=remaining,B='3')));e=text(count.find_then_pin(),'TAKE YOUR MARKS',sx,'260','2.3');e=text(e,countstr,sx,'310','4');text(e,'A / D alternate strokes     SHIFT push harder',sx,'380','1.25')
go=H.branch(count.find_else_pin(),H.math('BooleanAND',A=H.math('EqualEqual_IntInt',A=phase,B='1'),B=H.math('Less_DoubleDouble',A=H.read('RaceTime',DC,m),B='.9')));text(go.find_then_pin(),'GO',sx,'280','4')
lesson=H.branch(go.find_else_pin(),H.math('Less_DoubleDouble',A=H.read('RaceTime',DC,m),B='7'));text(lesson.find_then_pin(),'Stay in your lane. Alternate A / D. Hold SHIFT for a final push.','46',H.math('Subtract_DoubleDouble',A=d.find_output_pin('SizeY'),B='72'),'1.25')
late=H.branch(lesson.find_else_pin(),H.math('Less_DoubleDouble',A=H.read('RaceTime',DC,m),B='13'));text(late.find_then_pin(),'SHIFT spends lucidity. It cannot refill inside this memory.','46',H.math('Subtract_DoubleDouble',A=d.find_output_pin('SizeY'),B='72'),'1.25')
# Draw a quiet narrative line over the full-black camera, after the race UI is gone.
black=H.branch(show.find_else_pin(),H.math('EqualEqual_IntInt',A=phase,B='4'));t=H.read('PhaseTime',DC,m);opacity=H.math('FMin',A=alpha(H,H.math('Subtract_DoubleDouble',A=t,B='.7'),1.1),B=alpha(H,H.math('Subtract_DoubleDouble',A='4.5',B=t),.9));color=H.call('KismetMathLibrary.MakeColor',R='.72',G='.78',B='.82',A=opacity).find_output_pin('ReturnValue')
text(black.find_then_pin(),'This is where the dreaming began.',sx,H.math('Divide_DoubleDouble',A=d.find_output_pin('SizeY'),B='2'),'1.4',color);compile_save(hud)
# Make the end wall a permanent, visible part of the pool, not a conjured obstacle.
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level(ROOT+'/LV_TheLastRace')
for a in actors.get_all_level_actors():
 if a.get_class().get_name()=='BP_LastRaceDirector_C':a.set_editor_property('ImpactX',10820)
 if a.get_actor_label() in ('The sudden wall','Permanent race end wall'):
  a.set_actor_label('Permanent race end wall');a.set_actor_hidden_in_game(False);a.set_actor_location(unreal.Vector(11035,-450,-600),False,False);a.set_actor_scale3d(unreal.Vector(1.4,14,14));a.static_mesh_component.set_material(0,A.load_asset(ROOT+'/Materials/M_GlazedPoolTile_LastDream'))
 if a.get_class().get_name()=='BP_DreamCompletion_C':a.set_actor_label('Accident memory recovered after blackout')
assert levels.save_current_level()
assert levels.load_level('/Game/Dreamhub_MemoryCauseway')
for a in actors.get_all_level_actors():
 if a.get_class().get_name()=='BP_CloudCompletion_C' and a.get_editor_property('SaveSlot')=='DreamSeeker.Memory.05':
  for comp in a.get_components_by_class(unreal.TextRenderComponent):comp.set_text('MEMORY RECOVERED')
assert levels.save_current_level()
banner=A.load_asset(HUB+'/BP_MVPCompletion')
for h in sub.k2_gather_subobject_data_for_blueprint(banner):
 o=data.get_object_for_blueprint(data.get_data(h),banner)
 if isinstance(o,unreal.TextRenderComponent):
  if o.get_name().startswith('Title'):o.set_text('THE BEGINNING REMEMBERED')
  if o.get_name().startswith('Thanks'):o.set_text('The race. The impact. The silence.')
  if o.get_name().startswith('Future'):o.set_text('This is where the dreaming began.')
compile_save(banner)
unreal.log('LAST_RACE_REVISED continuous_crash=true race_hud=true fixed_wall=true accident_memory=true')
