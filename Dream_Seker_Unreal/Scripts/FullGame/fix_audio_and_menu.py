"""Retain team music/credits and make media paths portable for Windows builds."""
exec(compile((__import__('pathlib').Path(__file__).with_name('helpers.py')).read_text(encoding='utf-8-sig'),'helpers.py','exec'),globals())
import shutil
ROOT='/Game/DreamSeeker/FullGame';HUB='/Game/DreamSeeker/DreamHub/MemoryCauseway';project=Path(unreal.Paths.project_content_dir()).resolve()
for name,file in (('MS_IntroLoop','Intro animation loop .mov'),('MS_IntroPart1','Intro Animation part 1.mov')):
 media=A.load_asset('/Game/Movies/MainMenu/'+name);assert (project/'Movies/MainMenu'/file).exists();media.set_editor_property('file_path','./Movies/MainMenu/'+file);A.save_loaded_asset(media,False)
for name,file in (('MS_Level2','Level_2_Sound.m4a'),('MS_Level3_Fishing','Level3_Fishing_level_Sound.m4a'),('MS_Level4_Maze','Level4_Maze_level_Sound.m4a'),('MS_Level5_Final','Level5_Final_level_Sound.m4a')):
 source=project/'Audio/Music'/file;target=project/'Movies/LevelMusic'/file;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target);media=A.load_asset('/Game/Audio/Music/'+name);media.set_editor_property('file_path','./Movies/LevelMusic/'+file);assert A.save_loaded_asset(media,False)
music=A.load_asset('/Game/Audio/BP_LevelMusic');L.set_blueprint_variable_instance_editable(music,'Media Player',True)
for raw in L.list_graphs(music):
 g=unreal.BlueprintGraphEditor.get_graph_editor(raw)
 for n in g.list_all_nodes():
  if str(n.get_node_title()).replace(' ','')=='PrintString':n.find_input_pin('bPrintToScreen').set_pin_value('false')
compile_save(music)
for map_path,track,is_media in (('/Game/Dreamhub_MemoryCauseway','Mus_Hub',False),('/Game/DreamSeeker/Levels/FirstRipple/LV_FirstRipple','Mus_Level1',False),('/Game/DreamSeeker/Levels/AgainstTheTide/LV_AgainstTheTide','MS_Level2',True),('/Game/Level_3_Fishing','MS_Level3_Fishing',True),('/Game/Level_4_Maze','MS_Level4_Maze',True),('/Game/DreamSeeker/Levels/LastRace/LV_TheLastRace','MS_Level5_Final',True)):
 assert levels.load_level(map_path);existing=[a for a in actors.get_all_level_actors() if a.get_class().get_name()=='BP_LevelMusic_C'];a=existing[0] if existing else actors.spawn_actor_from_class(music.generated_class(),unreal.Vector());a.set_actor_label('Team music / '+track)
 for extra in existing[1:]:actors.destroy_actor(extra)
 a.set_editor_property('Music',None if is_media else A.load_asset('/Game/Audio/Music/'+track));a.set_editor_property('Media Track',A.load_asset('/Game/Audio/Music/'+track) if is_media else None);a.set_editor_property('Media Player',A.load_asset('/Game/Audio/MP_LevelMusic'));a.set_editor_property('Volume Multiplier',.32 if is_media else .4);assert levels.save_current_level()
# The last memory's soundtrack fades with the pool instead of continuing over black.
bp=A.load_asset('/Game/DreamSeeker/Levels/LastRace/BP_LastRaceDirector');L.add_member_variable(bp,'FinalMusic',L.get_object_reference_type(music.generated_class()));L.compile_blueprint(bp);g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp));G=Graph(g,65000)
setaudio=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetAmbientAudio');get=G.do(setaudio.find_then_pin(),'GameplayStatics.GetActorOfClass',ActorClass=music.generated_class().get_path_name());c,p=cast(G,get.find_then_pin(),get.find_output_pin('ReturnValue'),music);G.set(c.find_then_pin(),'FinalMusic',p)
fades=[n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetManualCameraFade' and n.find_input_pin('InFadeAmount').list_connected_pins()]
sinkfade=next(n for n in fades if n.find_input_pin('InFadeAmount').list_connected_pins()[0].get_pin_name()=='ReturnValue' and n.get_node_pos().y>25000)
# There are contact and sink fades; the final graph-position fade is the sink.
sinkfade=max(fades,key=lambda n:n.get_node_pos().y*10000+n.get_node_pos().x);pin=sinkfade.find_then_pin();old=pin.list_connected_pins();pin.break_pin_links();amount=sinkfade.find_input_pin('InFadeAmount').list_connected_pins()[0];volume=G.math('Multiply_DoubleDouble',A=G.math('Subtract_DoubleDouble',B=amount,A='1'),B='.32');n=G.do(pin,'/Script/AudioMixer.SynthComponent.SetVolumeMultiplier',VolumeMultiplier=volume);G.link(G.read('Media Sound','/Game/Audio/BP_LevelMusic.BP_LevelMusic_C',G.read('FinalMusic')),n.find_self_pin())
for link in old:G.link(n.find_then_pin(),link)
compile_save(bp)
# Keep the team's menu, intro and credits; expose the actual start action for end-to-end QA.
menu=A.load_asset('/Game/UI/MainMenu/W_MainMenu');WP='/Game/UI/MainMenu/W_MainMenu.W_MainMenu_C';fg=public_function(menu,'StartGame');G=Graph(fg,0);G.do(fg.find_graph_entry_pin(),'GameplayStatics.OpenLevelBySoftObjectPtr',Level=G.read('Level To Open'));L.compile_blueprint(menu)
g=unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(menu));G=Graph(g,16000);opening=next(n for n in g.list_all_nodes() if 'OpenLevel' in str(n.get_node_title()).replace(' ',''));previous=opening.find_execute_pin().list_connected_pins()[0];opening.find_execute_pin().break_pin_links();G.do(previous,WP+':StartGame');g.remove_nodes([opening])
# A missing video codec must not trap the player behind invisible menu buttons.
fallback=g.add_custom_event_node('CheckMenuFallback');L.compile_blueprint(menu);n=G.do(fallback.find_then_pin(),'KismetSystemLibrary.Delay',Duration='8');ready=G.call('/Script/MediaAssets.MediaPlayer.IsReady');G.link(G.read('MenuVideoPlayer'),ready.find_self_pin());failed=G.branch(n.find_then_pin(),G.math('Not_PreBool',A=ready.find_output_pin('ReturnValue')));e=failed.find_then_pin()
for name in ('Button_Start','Button_Credits','Button_Exit'):
 n=G.do(e,'/Script/UMG.Widget.SetVisibility',InVisibility='Visible');G.link(G.read(name),n.find_self_pin());e=n.find_then_pin()
construct=next(n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='EventConstruct');old=construct.find_then_pin().list_connected_pins();construct.find_then_pin().break_pin_links();n=G.do(construct.find_then_pin(),WP+':CheckMenuFallback')
for pin in old:G.link(n.find_then_pin(),pin)
compile_save(menu)
unreal.log('FULL_GAME_AUDIO_AND_MENU_READY')
