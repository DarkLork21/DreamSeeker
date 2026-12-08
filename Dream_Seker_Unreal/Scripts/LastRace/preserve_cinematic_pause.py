import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
bp=A.load_asset('/Game/DreamSeeker/Levels/LastRace/BP_LastRaceDirector');g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp))
for n in list(g.list_all_nodes()):
 if str(n.get_node_title()).replace(' ','')=='DisableInput':
  links=n.find_self_pin().list_connected_pins()
  if links and str(links[0].get_pin_name())=='Player':bypass(g,n)
compile_save(bp)
unreal.log('LAST_RACE_PAUSE_PRESERVED gameplay_locked=true hub_exit_locked_after_impact=true')
