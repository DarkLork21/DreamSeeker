"""A quiet real-world bookend beyond the five-memory door."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
ROOT='/Game/DreamSeeker/FullGame';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway'
ending=blueprint('BP_AwakeningCamera',unreal.Pawn);PC=ROOT+'/BP_AwakeningCamera.BP_AwakeningCamera_C';variable(ending,'Age','real',0)
cam=comp(ending,unreal.CameraComponent,'AwakeningCamera');cam.set_editor_property('relative_location',unreal.Vector(0,1080,340));cam.set_editor_property('relative_rotation',unreal.Rotator(0,-8,-90));cam.set_editor_property('field_of_view',48)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(ending));g.remove_nodes(g.list_all_nodes());G=Graph(g,0);b=L.add_event_override(ending,'ReceiveBeginPlay',unreal.IntPoint());pc=G.call('GameplayStatics.GetPlayerController').find_output_pin('ReturnValue');e=G.set(b.find_then_pin(),'bShowMouseCursor','false','/Script/Engine.PlayerController',pc);n=G.do(e,'Controller.SetIgnoreMoveInput',bNewMoveInput='false');G.link(pc,n.find_self_pin());e=n.find_then_pin();n=G.do(e,'/Script/UMG.WidgetBlueprintLibrary.SetInputMode_GameOnly',PlayerController=pc)
t=L.add_event_override(ending,'ReceiveTick',unreal.IntPoint(0,1800));T=Graph(g,2100);e=T.set(t.find_then_pin(),'Age',T.math('Add_DoubleDouble',A=T.read('Age'),B=t.find_output_pin('DeltaSeconds')));fade=T.math('Subtract_DoubleDouble',B=T.math('FClamp',Value=T.math('Divide_DoubleDouble',A=T.read('Age'),B='3'),Min='0',Max='1'),A='1');n=T.do(e,'PlayerCameraManager.SetManualCameraFade',InFadeAmount=fade,Color='(R=.97,G=.94,B=.83,A=1)',bInFadeAudio='false');T.link(T.call('GameplayStatics.GetPlayerCameraManager').find_output_pin('ReturnValue'),n.find_self_pin())
key=G.key('E',4500);ready=G.branch(key.find_output_pin('Pressed'),G.math('GreaterEqual_DoubleDouble',A=G.read('Age'),B='8'));G.do(ready.find_then_pin(),'GameplayStatics.OpenLevelBySoftObjectPtr',Level='/Game/UI/MainMenu/Menu_Lv.Menu_Lv');compile_save(ending)
hud=blueprint('BP_AwakeningHUD',unreal.HUD);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(hud));g.remove_nodes(g.list_all_nodes());H=Graph(g,0);d=L.add_event_override(hud,'ReceiveDrawHUD',unreal.IntPoint());c,p=cast(H,d.find_then_pin(),H.call('GameplayStatics.GetPlayerPawn').find_output_pin('ReturnValue'),ending);age=H.read('Age',PC,p);show=H.branch(c.find_then_pin(),H.math('GreaterEqual_DoubleDouble',A=age,B='4'));e=show.find_then_pin();x=H.math('Subtract_DoubleDouble',A=H.math('Divide_DoubleDouble',A=d.find_output_pin('SizeX'),B='2'),B='240');y=H.math('Subtract_DoubleDouble',A=d.find_output_pin('SizeY'),B='180')
for label,offset,scale in (('D R E A M   S E E K E R',0,'2.2'),('You found your way back.',48,'1.4')):
 e=H.do(e,'HUD.DrawText',Text=label,ScreenX=x,ScreenY=H.math('Add_DoubleDouble',A=y,B=str(offset)),Scale=scale,TextColor='(R=.15,G=.20,B=.21,A=1)').find_then_pin()
ready=H.branch(e,H.math('GreaterEqual_DoubleDouble',A=age,B='8'));H.do(ready.find_then_pin(),'HUD.DrawText',Text='THE END     |     E  RETURN TO MENU     |     CREDITS IN MAIN MENU',ScreenX=x,ScreenY=H.math('Add_DoubleDouble',A=y,B='94'),Scale='.95',TextColor='(R=.22,G=.27,B=.27,A=1)');compile_save(hud)
mode=blueprint('BP_AwakeningMode',unreal.GameModeBase);L.compile_blueprint(mode);cdo=unreal.get_default_object(mode.generated_class());cdo.set_editor_property('default_pawn_class',ending.generated_class());cdo.set_editor_property('hud_class',hud.generated_class());compile_save(mode)
# A small hospital-room vignette makes the return from the coma readable without another game level.
assert levels.new_level(ROOT+'/LV_Awakening');world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',mode.generated_class())
E=unreal.MaterialEditingLibrary

def material(name,rgb,unlit=False):
 p=ROOT+'/Materials/'+name;m=A.load_asset(p) if A.does_asset_exist(p) else tools.create_asset(name,ROOT+'/Materials',unreal.Material,unreal.MaterialFactoryNew());E.delete_all_material_expressions(m);m.set_editor_property('two_sided',True)
 n=E.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-200,0);n.set_editor_property('constant',unreal.LinearColor(*rgb,1));m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT if unlit else unreal.MaterialShadingModel.MSM_DEFAULT_LIT);E.connect_material_property(n,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR if unlit else unreal.MaterialProperty.MP_BASE_COLOR);rough=E.create_material_expression(m,unreal.MaterialExpressionConstant,-200,180);rough.set_editor_property('r',.65);E.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS);E.recompile_material(m);A.save_loaded_asset(m,False);return m
cream=material('M_MorningPlaster',(.72,.66,.52));linen=material('M_CleanLinen',(.82,.82,.71));teal=material('M_RecoveryBlanket',(.12,.28,.27));metal=material('M_BedFrame',(.35,.4,.39));wood=material('M_MorningWood',(.28,.18,.10));window=material('M_MorningLight',(1,.82,.5),True);green=material('M_LifeMonitor',(.06,.38,.20),True);dark=material('M_MonitorFrame',(.025,.04,.045))
def shape(label,xyz,scale,mat,mesh='Cube'):
 a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*xyz));a.set_actor_label(label);a.static_mesh_component.set_static_mesh(A.load_asset('/Engine/BasicShapes/'+mesh));a.static_mesh_component.set_material(0,mat);a.static_mesh_component.set_collision_profile_name('NoCollision');a.set_actor_scale3d(unreal.Vector(*scale));return a
shape('Morning floor',(0,0,-10),(11,10,.2),wood)
shape('Quiet room back wall',(-300,-320,300),(4, .2,6),cream);shape('Quiet room right wall',(390,-320,300),(2.2,.2,6),cream);shape('Below the morning window',(80,-320,95),(3.6,.2,1.9),cream);shape('Above the morning window',(80,-320,550),(3.6,.2,1),cream)
shape('Morning beyond the glass',(80,-340,345),(3.6,.08,3.1),window)
for x in (-105,80,265):shape('Window mullion',(x,-305,345),(.08,.13,3.2),linen)
shape('Window crossbar',(80,-305,345),(3.8,.13,.07),linen);shape('Window sill',(80,-285,188),(4.2,.7,.1),linen)
shape('Hospital bed base',(-20,0,65),(3.7,1.65,.18),metal);shape('Mattress',(-20,0,86),(3.6,1.6,.3),linen);shape('Folded teal blanket',(30,0,106),(2.35,1.58,.12),teal);shape('Pillow',(-145,0,113),(.7,1.05,.2),linen)
for x in (-200,160):
 shape('Bed end frame',(x,0,104),(.09,1.8,1.3),metal)
 for y in (-65,65):shape('Bed leg',(x,y,30),(.08,.08,.6),metal,'Cylinder')
for y in (-83,83):
 shape('Safety rail',(-20,y,133),(2.7,.045,.045),metal)
 for x in (-145,110):shape('Rail upright',(x,y,110),(.045,.045,.5),metal,'Cylinder')
shape('Bedside cabinet',(-310,-25,78),(.8,1.05,1.56),cream);shape('Cabinet top',(-310,-25,160),(.9,1.1,.07),wood)
shape('Monitor',(-305,-44,204),(.72,.16,.62),dark);shape('A quiet heartbeat',(-305,-32,204),(.55,.025,.025),green)
for x,z in ((-316,204),(-310,213),(-304,196),(-298,207)):shape('Monitor pulse',(x,-31,z),(.025,.025,.14),green)
shape('IV pole',(-255,-120,158),(.035,.035,3.16),metal,'Cylinder');shape('IV stand foot',(-255,-120,8),(.65,.45,.08),metal);shape('IV hanger',(-255,-120,310),(.7,.035,.035),metal);shape('IV bag',(-233,-120,273),(.18,.08,.5),linen)
# Soft sunlight and a warm fill, rather than a bright full-screen ending card.
sun=actors.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,600),unreal.Rotator(0,-45,-65));sun.light_component.set_intensity(2.7);sun.light_component.set_light_color(unreal.LinearColor(1,.83,.58))
fill=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(0,400,400));fill.light_component.set_intensity(850);fill.get_component_by_class(unreal.PointLightComponent).set_attenuation_radius(1800);fill.light_component.set_light_color(unreal.LinearColor(.84,.9,1))
sky=actors.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,500));sky.get_component_by_class(unreal.SkyLightComponent).set_intensity(.4)
actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,0))
pp=actors.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector());pp.set_editor_property('unbound',True);settings=pp.get_editor_property('settings');settings.set_editor_property('override_auto_exposure_bias',True);settings.set_editor_property('auto_exposure_bias',-.5);pp.set_editor_property('settings',settings)
assert levels.save_current_level()
# Link the actual hub door after the ending world exists.
door=A.load_asset(ROOT+'/BP_FinalDoor');unreal.get_default_object(door.generated_class()).set_editor_property('EndingWorld',A.load_asset(ROOT+'/LV_Awakening'));compile_save(door);assert levels.load_level('/Game/Dreamhub_MemoryCauseway')
for a in actors.get_all_level_actors():
 if a.get_class().get_name()=='BP_FinalDoor_C':a.set_editor_property('EndingWorld',A.load_asset(ROOT+'/LV_Awakening'))
assert levels.save_current_level()
unreal.log('FULL_GAME_ENDING_READY')
