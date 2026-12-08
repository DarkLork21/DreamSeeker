"""Add a pool starting signal without changing shared audio or race controls."""
import unreal,math,wave,struct
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace';DC=ROOT+'/BP_LastRaceDirector.BP_LastRaceDirector_C'
folder=Path(__file__).parent/'AudioSource'
for name,duration,freq in (('SW_RaceReady',.1,880),('SW_RaceStart',.32,1174)):
 file=folder/(name+'.wav');rate=22050
 with wave.open(str(file),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
  w.writeframes(b''.join(struct.pack('<h',int(8500*math.sin(math.tau*freq*i/rate)*min(1,i/rate/.008,(duration-i/rate)/.025))) for i in range(int(rate*duration))))
 task=unreal.AssetImportTask()
 for k,v in {'filename':str(file),'destination_path':ROOT+'/Audio','destination_name':name,'automated':True,'save':True,'replace_existing':True}.items():task.set_editor_property(k,v)
 tools.import_asset_tasks([task])
bp=A.load_asset(ROOT+'/BP_LastRaceDirector');variable(bp,'StartCue','int',0);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));G=Graph(g,56000)
event=g.add_custom_event_node('PlayStartingSignals');L.compile_blueprint(bp)
tick=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventTick');old=tick.find_then_pin().list_connected_pins()[0];tick.find_then_pin().break_pin_links();n=G.do(tick.find_then_pin(),DC+':PlayStartingSignals');G.link(n.find_then_pin(),old)
active=G.branch(event.find_then_pin(),G.math('EqualEqual_IntInt',A=G.read('Phase'),B='0'));due=G.math('Clamp',Value=G.math('Add_IntInt',A=G.math('FFloor',A=G.math('Subtract_DoubleDouble',A=G.read('PhaseTime'),B='.6')),B='1'),Min='0',Max='3');ready=G.branch(active.find_then_pin(),G.math('Greater_IntInt',A=due,B=G.read('StartCue')));e=G.set(ready.find_then_pin(),'StartCue',due);G.do(e,'GameplayStatics.PlaySound2D',Sound=ROOT+'/Audio/SW_RaceReady.SW_RaceReady',VolumeMultiplier='.4')
go=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetRaceLocked' and n.find_input_pin('RaceLocked').get_pin_value()=='false');G.do(go.find_then_pin(),'GameplayStatics.PlaySound2D',Sound=ROOT+'/Audio/SW_RaceStart.SW_RaceStart',VolumeMultiplier='.5');compile_save(bp)
unreal.log('LAST_RACE_START_SIGNAL_READY')
