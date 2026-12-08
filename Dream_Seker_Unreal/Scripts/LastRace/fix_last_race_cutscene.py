import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace'
bp=A.load_asset(ROOT+'/BP_LastRaceDirector');g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));G=Graph(g,48000)
fade=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='FadeOut')
e=fade.find_execute_pin();old=e.list_connected_pins()[0];e.break_pin_links();valid=G.call('KismetSystemLibrary.IsValid',Object=G.read('AmbientAudio')).find_output_pin('ReturnValue');guard=G.branch(old,valid);G.link(guard.find_then_pin(),e)
rotate=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetRelativeRotation')
pin=rotate.find_self_pin();pin.break_pin_links();G.link(G.read('InkQuad',ROOT+'/BP_LastRaceSwimmer.BP_LastRaceSwimmer_C',G.read('Player')),pin)
rot=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='MakeRotator');assert rot.find_input_pin('Roll').set_pin_value('-90')
compile_save(bp)

unreal.log('LAST_RACE_CUTSCENE_FIXED')
