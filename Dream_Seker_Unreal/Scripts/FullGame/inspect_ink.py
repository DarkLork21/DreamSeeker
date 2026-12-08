exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
import json
out={}
for path in ('/Game/DreamSeeker/DreamHub/MemoryCauseway/BP_MemoryWisp','/Game/DreamSeeker/Swimming/BP_RhythmSwimmer'):
 bp=A.load_asset(path);records=[];seen=set()
 for h in sub.k2_gather_subobject_data_for_blueprint(bp):
  o=data.get_object_for_blueprint(data.get_data(h),bp)
  if o and o.get_path_name() not in seen and isinstance(o,(unreal.StaticMeshComponent,unreal.BillboardComponent)):
   seen.add(o.get_path_name());rec={'name':o.get_name(),'visible':o.get_editor_property('visible'),'hidden':o.get_editor_property('hidden_in_game')}
   if isinstance(o,unreal.StaticMeshComponent):rec['material']=str(o.get_material(0))
   records.append(rec)
 nodes=[]
 for raw in L.list_graphs(bp):
  g=unreal.BlueprintGraphEditor.get_graph_editor(raw)
  for n in g.list_all_nodes():
   if 'ScalarParameter' in str(n.get_node_title()).replace(' ','') or 'SetMaterial' in str(n.get_node_title()).replace(' ',''):nodes.append({'title':str(n.get_node_title()),'pins':{str(p.get_pin_name()):str(p.get_pin_value()) for p in n.list_input_pins() if not p.list_connected_pins()}})
 out[path]={'components':records,'nodes':nodes}
Path(unreal.Paths.project_saved_dir(),'FullGameInkAudit.json').write_text(json.dumps(out,indent=2))
unreal.log('FULL_GAME_INK_AUDIT_READY')
