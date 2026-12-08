"""Final legibility and art consistency; no progression or collision changes."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
ROOT='/Game/DreamSeeker/FullGame';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway'
menu=A.load_asset('/Game/UI/MainMenu/W_MainMenu');unreal.get_default_object(menu.generated_class()).set_editor_property('is_focusable',True);compile_save(menu)
# Replace the hub's atlas-as-billboard sampling with a cropped plane, retaining the same artwork.
bp=A.load_asset(HUB+'/BP_MemoryWisp');PC=HUB+'/BP_MemoryWisp.BP_MemoryWisp_C';L.add_member_variable(bp,'HubInkMID',L.get_object_reference_type(unreal.MaterialInstanceDynamic.static_class()));L.compile_blueprint(bp)
plane=comp(bp,unreal.StaticMeshComponent,'HubInkPlane');plane.set_static_mesh(A.load_asset('/Engine/BasicShapes/Plane'));plane.set_material(0,A.load_asset('/Game/DreamSeeker/PlayerArt/M_DreamInkReadable'));plane.set_collision_profile_name('NoCollision');plane.set_editor_property('relative_rotation',unreal.Rotator(-90,0,0));plane.set_editor_property('relative_scale3d',unreal.Vector(2.1,2.1,1))
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
 o=data.get_object_for_blueprint(data.get_data(h),bp)
 if isinstance(o,unreal.BillboardComponent):o.set_editor_property('visible',False);o.set_editor_property('hidden_in_game',True)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));G=Graph(g,70000);begin=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventBeginPlay');old=begin.find_then_pin().list_connected_pins();begin.find_then_pin().break_pin_links();n=G.do(begin.find_then_pin(),'PrimitiveComponent.CreateDynamicMaterialInstance',ElementIndex='0');G.link(G.read('HubInkPlane'),n.find_self_pin());e=G.set(n.find_then_pin(),'HubInkMID',n.find_output_pin('ReturnValue'))
for pin in old:G.link(e,pin)
animate=g.add_custom_event_node('AnimateHubInk');L.compile_blueprint(bp);velocity=G.call('Actor.GetVelocity').find_output_pin('ReturnValue');axes=G.call('KismetMathLibrary.BreakVector',InVec=velocity);moving=G.math('Greater_DoubleDouble',A=G.math('Abs',A=axes.find_output_pin('X')),B='12');left=G.math('Less_DoubleDouble',A=axes.find_output_pin('X'),B='0');jumping=G.math('Greater_DoubleDouble',A=G.math('Abs',A=axes.find_output_pin('Z')),B='45');time=G.call('GameplayStatics.GetTimeSeconds').find_output_pin('ReturnValue');frame=G.math('Percent_IntInt',A=G.math('FTrunc',A=G.math('Multiply_DoubleDouble',A=time,B='9')),B='9');x=G.math('SelectFloat',A=G.math('Multiply_IntInt',A=frame,B='192'),B='0',bPickA=moving);x=G.math('SelectFloat',A='384',B=x,bPickA=jumping);row=G.math('SelectFloat',A=G.math('SelectFloat',A='960',B='0',bPickA=left),B='384',bPickA=moving);row=G.math('SelectFloat',A='192',B=row,bPickA=jumping);e=animate.find_then_pin()
for name,value in (('CellX',x),('CellY',row)):
 n=G.do(e,'MaterialInstanceDynamic.SetScalarParameterValue',ParameterName=name,Value=value);G.link(G.read('HubInkMID'),n.find_self_pin());e=n.find_then_pin()
tick=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventTick' and n.find_then_pin().list_connected_pins());old=tick.find_then_pin().list_connected_pins();tick.find_then_pin().break_pin_links();n=G.do(tick.find_then_pin(),PC+':AnimateHubInk')
for pin in old:G.link(n.find_then_pin(),pin)
compile_save(bp)
assert levels.load_level('/Game/Dreamhub_MemoryCauseway')
for a in actors.get_all_level_actors():
 label=a.get_actor_label()
 if label=='Arrival instruction':a.set_actor_location(unreal.Vector(-2550,160,280),False,False);a.text_render.set_world_size(18);a.text_render.set_text('A / D MOVE   SPACE JUMP   E ENTER   ESC PAUSE\nREMEMBER THE CLOUDS IN ORDER. COMPLETED DREAMS CAN BE REPLAYED.')
 if label=='Ending inscription':pos=a.get_actor_location();a.set_actor_location(unreal.Vector(pos.x,225,855),False,False);a.text_render.set_world_size(23)
 if label=='The way home / door prompt':pos=a.get_actor_location();a.set_actor_location(unreal.Vector(pos.x,225,812),False,False)
assert levels.save_current_level()
# Close the backdrop edges and brighten the window so the awakening reads as morning.
assert levels.load_level(ROOT+'/LV_Awakening')
for a in actors.get_all_level_actors():
 label=a.get_actor_label()
 if label=='Quiet room back wall':a.set_actor_location(unreal.Vector(-500,-320,300),False,False);a.set_actor_scale3d(unreal.Vector(8,.2,6))
 if label=='Quiet room right wall':a.set_actor_location(unreal.Vector(590,-320,300),False,False);a.set_actor_scale3d(unreal.Vector(6.6,.2,6))
 if label=='Morning floor':a.set_actor_scale3d(unreal.Vector(20,18,.2))
 if isinstance(a,unreal.DirectionalLight):a.light_component.set_intensity(4);a.light_component.set_editor_property('light_source_angle',7)
material=A.load_asset(ROOT+'/Materials/M_MorningLight');E=unreal.MaterialEditingLibrary;n=E.get_material_property_input_node(material,unreal.MaterialProperty.MP_EMISSIVE_COLOR);n.set_editor_property('constant',unreal.LinearColor(5,4.2,2.8,1));E.recompile_material(material);A.save_loaded_asset(material,False);assert levels.save_current_level()
# High-contrast ending captions over a restrained bottom panel.
hud=A.load_asset(ROOT+'/BP_AwakeningHUD');g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(hud));G=Graph(g,14000);draw=next(n for n in g.list_all_nodes() if n.find_output_pin('SizeX').is_valid() and n.find_output_pin('SizeY').is_valid())
first=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='DrawText' and n.find_input_pin('Text').get_pin_value()=='D R E A M   S E E K E R');old=first.find_execute_pin().list_connected_pins()[0];first.find_execute_pin().break_pin_links();n=G.do(old,'HUD.DrawRect',RectColor='(R=.01,G=.025,B=.03,A=.78)',ScreenX='0',ScreenY=G.math('Subtract_DoubleDouble',A=draw.find_output_pin('SizeY'),B='210'),ScreenW=draw.find_output_pin('SizeX'),ScreenH='210');G.link(n.find_then_pin(),first.find_execute_pin())
for n in g.list_all_nodes():
 if str(n.get_node_title()).replace(' ','')=='DrawText':n.find_input_pin('TextColor').set_pin_value('(R=.94,G=.93,B=.86,A=1)')
compile_save(hud)
unreal.log('FULL_GAME_VISUAL_REFINEMENT_READY')
