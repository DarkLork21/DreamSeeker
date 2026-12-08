import unreal,json
from pathlib import Path
A=unreal.EditorAssetLibrary;L=unreal.BlueprintEditorLibrary
out={'blueprints':{},'maps':{}}
paths=['/Game/DreamSeeker/Levels/Maze/BP_MazeSwimmer','/Game/DreamSeeker/Levels/Maze/BP_MazeMode','/Game/DreamSeeker/DreamHub/MemoryCauseway/BP_ChooseMemory','/Game/DreamSeeker/DreamHub/MemoryCauseway/BP_DreamLockLight','/Game/DreamSeeker/DreamHub/MemoryCauseway/BP_DreamCompletion','/Game/DreamSeeker/DreamHub/MemoryCauseway/BP_MemoryDetails','/Game/Audio/BP_LevelMusic','/Game/UI/MainMenu/W_MainMenu']
for path in paths:
 bp=A.load_asset(path)
 if not bp:continue
 item={}
 for raw in L.list_graphs(bp):
  g=unreal.BlueprintGraphEditor.get_graph_editor(raw)
  item[raw.get_name()]=[{'title':str(n.get_node_title()),'name':n.get_name(),'pins':{str(p.get_pin_name()):str(p.get_pin_value()) for p in n.list_input_pins() if not p.list_connected_pins()},'connections':{str(p.get_pin_name()):[str(c.get_pin_name()) for c in p.list_connected_pins()] for p in n.list_input_pins() if p.list_connected_pins()}} for n in g.list_all_nodes()]
 out['blueprints'][path]=item
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for path in ('/Game/Level_4_Maze','/Game/Dreamhub_MemoryCauseway','/Game/__IntegrationSources/BackgroundSounds/Dreamhub_MemoryCauseway','/Game/__IntegrationSources/BackgroundSounds/Level_4_Maze','/Game/UI/MainMenu/Menu_Lv','/Game/Level_3_Fishing'):
 if not levels.load_level(path):continue
 items=[]
 for a in actors.get_all_level_actors():
  rec={'label':a.get_actor_label(),'class':a.get_class().get_name(),'location':str(a.get_actor_location())}
  if isinstance(a,unreal.TextRenderActor):rec['text']=str(a.text_render.get_editor_property('text'))
  if a.get_class().get_name() in ('BP_ChooseMemory_C','BP_DreamCompletion_C','BP_LevelMusic_C'):
   rec['properties']={}
   for name in ('Destination','DreamAvailable','SaveSlot','MediaSource','MusicSource','Music','Sound','Volume'):
    try:rec['properties'][name]=str(a.get_editor_property(name))
    except Exception:pass
  items.append(rec)
 out['maps'][path]=items
out['media']={}
for path in A.list_assets('/Game/Movies/MainMenu',True,False)+A.list_assets('/Game/Audio/Music',True,False):
 obj=A.load_asset(path)
 if isinstance(obj,unreal.FileMediaSource):out['media'][path]=obj.get_editor_property('file_path')
Path(unreal.Paths.project_saved_dir(),'FullGameAudit.json').write_text(json.dumps(out,indent=2))
unreal.log('FULL_GAME_AUDIT_READY')
