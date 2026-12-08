import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
ROOT='/Game/DreamSeeker/Levels/LastRace'
# Compile every new gameplay Blueprint and check hub destinations without changing progress.
for path in A.list_assets(ROOT,True,False):
 asset=A.load_asset(path)
 if isinstance(asset,unreal.Blueprint):compile_save(asset)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level('/Game/Dreamhub_MemoryCauseway')
entry=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Memory 5 entrance')
assert entry.get_editor_property('DreamAvailable')
assert 'LV_TheLastRace' in str(entry.get_editor_property('Destination'))
beacon=next(a for a in actors.get_all_level_actors() if a.get_class().get_name()=='BP_CloudCompletion_C' and a.get_editor_property('SaveSlot')=='DreamSeeker.Memory.05')
assert not beacon.get_editor_property('hidden')
assert A.does_asset_exist('/Game/Level_5_Swimming')
unreal.log('LAST_RACE_VALIDATED fifth_cloud=true saved_beacon=true original_level_preserved=true')
