import unreal,wave,struct,math,random
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace';folder=Path(__file__).parent/'AudioSource';folder.mkdir(exist_ok=True);random.seed(51)
for name,seconds in (('SW_LastPoolAmbience',8),('SW_LastWallImpact',.6)):
 rate=22050;data=[];low=0
 for i in range(int(rate*seconds)):
  t=i/rate;low=low*.92+random.uniform(-1,1)*.08
  if seconds>1:
   value=(.045*math.sin(math.tau*55*t)+.025*math.sin(math.tau*82.5*t)+low*.15)*(min(1,t*4,(seconds-t)*4))
  else:value=(math.sin(math.tau*(72-35*t)*t)*.45+low*.7)*math.exp(-t*10)*min(1,t*100)
  data.append(struct.pack('<h',int(max(-1,min(1,value))*22000)))
 file=folder/(name+'.wav')
 with wave.open(str(file),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(b''.join(data))
 task=unreal.AssetImportTask()
 for k,v in {'filename':str(file),'destination_path':ROOT+'/Audio','destination_name':name,'automated':True,'save':True,'replace_existing':True}.items():task.set_editor_property(k,v)
 tools.import_asset_tasks([task]);sound=A.load_asset(ROOT+'/Audio/'+name);assert sound
 sound.set_editor_property('looping',seconds>1);A.save_loaded_asset(sound,False)
bp=A.load_asset(ROOT+'/BP_LastRaceDirector');L.add_member_variable(bp,'AmbientAudio',L.get_object_reference_type(unreal.AudioComponent.static_class()));L.compile_blueprint(bp)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));G=Graph(g,42000)
start=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetManualCameraFade' and n.find_input_pin('InFadeAmount').get_pin_value() in ('0','0.0','0.000000'))
n=G.do(start.find_then_pin(),'GameplayStatics.SpawnSound2D',Sound=ROOT+'/Audio/SW_LastPoolAmbience.SW_LastPoolAmbience',VolumeMultiplier='.4',bAutoDestroy='false');G.set(n.find_then_pin(),'AmbientAudio',n.find_output_pin('ReturnValue'))
impact=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetScalarParameterValue' and n.find_input_pin('ParameterName').get_pin_value()=='CellX')
n=G.do(impact.find_then_pin(),'GameplayStatics.PlaySound2D',Sound=ROOT+'/Audio/SW_LastWallImpact.SW_LastWallImpact',VolumeMultiplier='.55');fade=G.do(n.find_then_pin(),'AudioComponent.FadeOut',FadeOutDuration='6',FadeVolumeLevel='0');G.link(G.read('AmbientAudio'),fade.find_self_pin());compile_save(bp)
unreal.log('LAST_RACE_AUDIO_READY')
