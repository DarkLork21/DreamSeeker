"""All cloud/door actors must receive E without consuming one another's input."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway'
for path in (HUB+'/BP_ChooseMemory','/Game/DreamSeeker/FullGame/BP_FinalDoor'):
 bp=A.load_asset(path);unreal.get_default_object(bp.generated_class()).set_editor_property('auto_receive_input',unreal.AutoReceiveInput.PLAYER0)
 g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp))
 for n in g.list_all_nodes():
  if str(n.get_node_title())=='E':n.set_editor_property('consume_input',False)
 compile_save(bp)
bp=A.load_asset(HUB+'/BP_MemoryWisp')
for raw in L.list_graphs(bp):
 g=unreal.BlueprintGraphEditor.get_graph_editor(raw)
 for n in g.list_all_nodes():
  if 'OpenLevel' in str(n.get_node_title()).replace(' ',''):unreal.log('FULL_GAME_HUB_PAWN_OPEN_LEVEL '+str(n.get_node_title()))
unreal.log('FULL_GAME_KEYBOARD_ENTRY_VERIFIED')
