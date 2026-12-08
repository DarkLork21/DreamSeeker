"""Isolated playthroughs use QA completion slots and never award player progress."""
import unreal,ast
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace';PC=ROOT+'/BP_LastRaceSwimmer.BP_LastRaceSwimmer_C';DC=ROOT+'/BP_LastRaceDirector.BP_LastRaceDirector_C'
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
pawn=A.load_asset(ROOT+'/BP_LastRaceSwimmer');director=A.load_asset(ROOT+'/BP_LastRaceDirector')
for case in ('Sprint','Steady','Render','Idle'):
 name='BP_LastRaceQA'+case;path='/Game/__LastRaceQA/'+name;f=unreal.BlueprintFactory();f.set_editor_property('parent_class',unreal.Actor)
 bp=A.load_asset(path) if A.does_asset_exist(path) else tools.create_asset(name,'/Game/__LastRaceQA',unreal.Blueprint,f)
 for n,k,v in (('NextKick','real',4.2),('LeftNext','bool',True),('ObservedPhase','int',-1),('ShotPhase','int',-1),('MaxCrashFrameJump','real',0),('LastObservedX','real',350)):variable(bp,n,k,v)
 g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));g.remove_nodes(g.list_all_nodes());G=Graph(g,0)
 begin=L.add_event_override(bp,'ReceiveBeginPlay',unreal.IntPoint());c,p=cast(G,begin.find_then_pin(),G.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),pawn);e=G.set(c.find_then_pin(),'UseMouseSteering','false',PC,p);e=G.set(e,'AimDirection','1,0,0',PC,p)
 if case=='Steady':G.set(e,'CurrentLucidity','25','/Game/DreamSeeker/Blueprints/Components/BPC_Lucidity.BPC_Lucidity_C',G.read('Lucidity',PC,p))
 tick=L.add_event_override(bp,'ReceiveTick',unreal.IntPoint(0,1500));T=Graph(g,1800);get=T.do(tick.find_then_pin(),'GameplayStatics.GetActorOfClass',ActorClass=DC);c,m=cast(T,get.find_then_pin(),get.find_output_pin('ReturnValue'),director);phase=T.read('Phase',DC,m)
 loc=T.call('Actor.K2_GetActorLocation');T.link(p,loc.find_self_pin());x=T.call('KismetMathLibrary.BreakVector',InVec=loc.find_output_pin('ReturnValue')).find_output_pin('X')
 critical=T.math('BooleanOR',A=T.math('EqualEqual_IntInt',A=phase,B='6'),B=T.math('BooleanOR',A=T.math('EqualEqual_IntInt',A=phase,B='2'),B=T.math('EqualEqual_IntInt',A=phase,B='3')))
 jump=T.math('SelectFloat',A=T.math('Abs',A=T.math('Subtract_DoubleDouble',A=x,B=T.read('LastObservedX'))),B='0',bPickA=critical)
 trace_e=T.set(c.find_then_pin(),'MaxCrashFrameJump',T.math('FMax',A=jump,B=T.read('MaxCrashFrameJump')));trace_e=T.set(trace_e,'LastObservedX',x)
 changed=T.branch(trace_e,T.math('NotEqual_IntInt',A=phase,B=T.read('ObservedPhase')));e=T.set(changed.find_then_pin(),'ObservedPhase',phase)
 for cmd in ('GetAll '+name+'_C MaxCrashFrameJump','GetAll BP_LastRaceDirector_C Rival1X','GetAll BP_LastRaceDirector_C RacePosition','GetAll BP_LastRaceDirector_C Phase','GetAll BP_LastRaceDirector_C PhaseTime','GetAll BP_LastRaceDirector_C ImpactTriggered','GetAll BP_LastRaceDirector_C Completed','GetAll BP_LastRaceSwimmer_C RaceLocked','GetAll BP_LastRaceSwimmer_C DreamFailed','GetAll BPC_Lucidity_C CurrentLucidity','GetAll CapsuleComponent RelativeLocation'):
  e=T.do(e,'KismetSystemLibrary.ExecuteConsoleCommand',Command=cmd).find_then_pin()
 if case=='Render':
  out=Path(unreal.Paths.project_saved_dir()).resolve()/'LastRaceCaptures';out.mkdir(exist_ok=True)
  # At the start of each phase, capture meaningful cinematic frames after a short delay.
  for observed,delay,name2 in ((0,2,'01-Race-Ready'),(1,10,'02-Dark-Race'),(6,.15,'03-Final-Approach'),(2,.4,'04-Recoil'),(3,4,'05-Sinking'),(4,2,'06-Origin-Memory')):
   hit=T.branch(e,T.math('EqualEqual_IntInt',A=phase,B=str(observed)));end=T.do(hit.find_then_pin(),'KismetSystemLibrary.Delay',Duration=str(delay)).find_then_pin();T.do(end,'KismetSystemLibrary.ExecuteConsoleCommand',Command='Shot showui -nosuffix filename="'+str(out/(name2+'.png')).replace('\\','/')+'"');e=hit.find_else_pin()
 active=T.branch(changed.find_else_pin(),T.math('EqualEqual_IntInt',A=phase,B='99' if case=='Idle' else '1'));now=T.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue');pulse=T.branch(active.find_then_pin(),T.math('GreaterEqual_DoubleDouble',A=now,B=T.read('NextKick')));e=T.set(pulse.find_then_pin(),'NextKick',T.math('Add_DoubleDouble',A=now,B='.5'))
 e=T.set(e,'Sprinting','false' if case=='Steady' else 'true',PC,p);side=T.branch(e,T.read('LeftNext'))
 for left in (True,False):
  n=T.do(side.find_then_pin() if left else side.find_else_pin(),PC+(':KickLeft' if left else ':KickRight'));T.link(p,n.find_self_pin());T.set(n.find_then_pin(),'LeftNext',str(not left).lower())
 compile_save(bp)
 assert levels.load_level(ROOT+'/LV_TheLastRace')
 for a in actors.get_all_level_actors():
  if a.get_class().get_name()=='BP_DreamCompletion_C':a.set_editor_property('SaveSlot','DreamSeeker.QA.LastRace.'+case)
 actors.spawn_actor_from_class(bp.generated_class(),unreal.Vector())
 assert unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),'/Game/__LastRaceQA/'+case)
unreal.log('LAST_RACE_QA_READY')
