"""Align the paper silhouette's head with the wall as seen by the fixed camera."""
import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace'
bp=A.load_asset(ROOT+'/BP_LastRaceDirector');unreal.get_default_object(bp.generated_class()).set_editor_property('ImpactX',10820)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp))
for n in g.list_all_nodes():
 for p in n.list_input_pins():
  if not p.list_connected_pins():
   if p.get_pin_value() in ('10850','10850.0','10850.000000'):p.set_pin_value('10815')
   if p.get_pin_value() in ('10505','10505.0','10505.000000'):p.set_pin_value('10470')
compile_save(bp)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert levels.load_level(ROOT+'/LV_TheLastRace')
for a in actors.get_all_level_actors():
 if a.get_class().get_name()=='BP_LastRaceDirector_C':a.set_editor_property('ImpactX',10820)
assert levels.save_current_level()
unreal.log('LAST_RACE_CONTACT_ALIGNED')
