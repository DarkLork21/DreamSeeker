"""Use the same public entry actions for keyboard interaction and journey tests."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway';ROOT='/Game/DreamSeeker/FullGame'
for path,name,refresh,flag,action in ((HUB+'/BP_ChooseMemory','TryEnter','RefreshAvailability','DreamAvailable','cloud'),(ROOT+'/BP_FinalDoor','TryOpen','RefreshDoor','AllComplete','door')):
 bp=A.load_asset(path);owner=path+'.'+bp.get_name()+'_C';fg=public_function(bp,name);G=Graph(fg,0);pawn=G.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue');p=G.call('Actor.K2_GetActorLocation');G.link(pawn,p.find_self_pin());distance=G.math('Vector_Distance',V1=p.find_output_pin('ReturnValue'),V2=G.call('Actor.K2_GetActorLocation').find_output_pin('ReturnValue'));near=G.branch(fg.find_graph_entry_pin(),G.math('Less_DoubleDouble',A=distance,B='115' if action=='cloud' else '250'));n=G.do(near.find_then_pin(),owner+':'+refresh);ready=G.branch(n.find_then_pin(),G.read(flag))
 if action=='cloud':G.do(ready.find_then_pin(),'GameplayStatics.OpenLevelBySoftObjectPtr',Level=G.read('Destination'))
 else:
  once=G.branch(ready.find_then_pin(),G.math('Not_PreBool',A=G.read('Entering')));e=G.set(once.find_then_pin(),'Entering','true');n=G.do(e,'Actor.DisableInput',PlayerController=G.call('GameplayStatics.GetPlayerController').find_output_pin('ReturnValue'));G.link(pawn,n.find_self_pin())
 L.compile_blueprint(bp);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));G=Graph(g,24000);key=next(n for n in g.list_all_nodes() if str(n.get_node_title())=='E');key.set_editor_property('consume_input',False);key.find_output_pin('Pressed').break_pin_links();G.do(key.find_output_pin('Pressed'),owner+':'+name);compile_save(bp)
unreal.log('FULL_GAME_ENTRY_ACTIONS_READY')
