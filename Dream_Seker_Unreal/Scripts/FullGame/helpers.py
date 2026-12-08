import unreal
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'AgainstTheTide/build_race_gameplay.py').read_text(encoding='utf-8-sig');exec(source.split('racepath=')[0],globals())
def typed_math(self,name,**values):
 ordered={k:v for k,v in values.items() if hasattr(v,'try_create_connection')};ordered.update({k:v for k,v in values.items() if not hasattr(v,'try_create_connection')})
 return self.call('KismetMathLibrary.'+name,**ordered).find_output_pin('ReturnValue')
Graph.math=typed_math
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def comp(bp,kind,name):
 for h in sub.k2_gather_subobject_data_for_blueprint(bp):
  o=data.get_object_for_blueprint(data.get_data(h),bp)
  if o and o.get_name().removesuffix('_GEN_VARIABLE')==name:return o
 return component(bp,kind,name)
def public_function(bp,name):
 old=next((r for r in L.list_graphs(bp) if r.get_name()==name),None)
 if old:L.remove_function_graph(bp,old)
 g=unreal.BlueprintGraphEditor.create_and_edit_function_graph(bp,name);g.set_function_is_public();return g

def all_saves(B,e,prefix):
 saves=[]
 for i in range(1,6):
  slot=B.call('KismetStringLibrary.Concat_StrStr',A=prefix,B=f'{i:02d}').find_output_pin('ReturnValue');n=B.do(e,'GameplayStatics.DoesSaveGameExist',SlotName=slot);e=n.find_then_pin();saves.append(n.find_output_pin('ReturnValue'))
 return e,saves
