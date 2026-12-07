"""Build the fish-shaped reef maze using the fishing level's water and palette."""
from functools import lru_cache
from math import atan2, cos, degrees, hypot, sin
from pathlib import Path
import runpy
import unreal

scripts = Path(__file__).resolve().parents[1]
helpers = scripts / 'FirstRipple/build_first_ripple_gameplay.py'
exec(helpers.read_text(encoding='utf-8').split("path=ROOT+'/BP_RhythmSwimmer'")[0])
layout = runpy.run_path(str(Path(__file__).with_name('fish_maze_layout.py')))
route, walls, project, trace = (layout[key] for key in ('ROUTE','WALLS','project','trace'))
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
maze = '/Game/Level_4_Maze'
if not editor.get_editor_world().get_path_name().startswith(maze+'.'):
    check(levels.load_level(maze),'load maze')
# Level 3 Fishing's Cube actor uses this existing surface mesh and material.
water_mesh=check(A.load_asset('/Engine/BasicShapes/Cube'),'Fishing water mesh')
water_mat=check(A.load_asset('/Game/StylizedUnderwater/Materials/Water/M_WaterSurface'),'Fishing water material')
water_scale=unreal.Vector(308.140625,308.140625,1)
water_rot=unreal.Rotator()
world = editor.get_editor_world()

folder = '/Game/DreamSeeker/Levels/Maze'
pack = '/Game/StylizedUnderwater/Meshes'
rockpack = '/Game/RockEnv_Pack/Meshes/Rocks'
@lru_cache(maxsize=None)
def asset(path):
    return check(A.load_asset(path),path)

def point(x,y,depth=0):
    screen_x, height = project(x,y)
    return unreal.Vector(screen_x,depth,height)

bp = asset(folder+'/BP_MazeSwimmer')
g = unreal.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp))
nodes = {(p.get_node_pos().x,p.get_node_pos().y):p for p in g.list_all_nodes()}
threshold = nodes[290,10800]
exit_z = point(*route[-1]).z
G = Graph(g,10800)
G.put(threshold.find_input_pin('Min'),str(exit_z-140))
G.put(threshold.find_input_pin('Max'),str(exit_z+140))
for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
    c = data.get_object_for_blueprint(data.get_data(handle),bp)
    if isinstance(c,unreal.CameraComponent):
        c.set_editor_property('relative_location',unreal.Vector(0,3250,205))
        c.set_editor_property('relative_rotation',unreal.Rotator(0,-3.6,-90))
        c.set_editor_property('field_of_view',54)
compile_save(bp)

for a in actors.get_all_level_actors():
    label = a.get_actor_label()
    if label.startswith(('Maze / ','Reef / ')):
        actors.destroy_actor(a)
    elif isinstance(a,unreal.PlayerStart):
        a.set_actor_location(point(*route[0]),False,False)
    elif isinstance(a,(unreal.DirectionalLight,unreal.ExponentialHeightFog,unreal.VolumetricCloud)):
        a.set_actor_hidden_in_game(True)
        for c in a.get_components_by_class(unreal.SceneComponent):
            c.set_visibility(False,True)

def spawn(kind,label,loc,rot=unreal.Rotator(),group='Depth'):
    a = check(actors.spawn_actor_from_class(kind,loc,rot),label)
    a.set_actor_label('Reef / '+label)
    a.set_folder_path('Underwater Maze/'+group)
    return a

def static(label,mesh,loc,scale=(1,1,1),rot=unreal.Rotator(),material=None,block=False,group='Depth'):
    a = spawn(unreal.StaticMeshActor,label,loc,rot,group)
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    if group in ('Reef ridges','Landmarks'):
        c.set_editor_property('lighting_channels',unreal.LightingChannels(channel0=True,channel1=True))
    c.set_collision_profile_name('BlockAll' if block else 'NoCollision')
    a.set_actor_scale3d(unreal.Vector(*scale))
    if material:
        c.set_material(0,material)
    return a

cube=asset('/Engine/BasicShapes/Cube')
static('Fishing water surface',water_mesh,unreal.Vector(6250,0,17750),
       (water_scale.x,water_scale.y,water_scale.z),water_rot,water_mat,group='Water and light')
fog = spawn(unreal.ExponentialHeightFog,'Fishing blue depth fog',unreal.Vector(0,0,15400),group='Water and light')
for key,value in {'fog_density':.10,'fog_height_falloff':.12,'fog_max_opacity':.64,
                  'fog_inscattering_luminance':unreal.LinearColor(.006,.107,.315,1),
                  'sky_atmosphere_ambient_contribution_color_scale':unreal.LinearColor(.13,.21,.38,1),
                  'start_distance':2800.0}.items():
    fog.component.set_editor_property(key,value)
pp = spawn(unreal.PostProcessVolume,'Fishing colour grade',unreal.Vector(),group='Water and light')
pp.set_editor_property('unbound',True)
settings=pp.get_editor_property('settings')
settings.set_editor_property('override_bloom_intensity',True)
settings.set_editor_property('bloom_intensity',.29)
settings.set_editor_property('override_color_saturation',True)
settings.set_editor_property('color_saturation',unreal.Vector4(1,1,1,.89))
pp.set_editor_property('settings',settings)
sun = spawn(unreal.DirectionalLight,'Cool top light',unreal.Vector(4400,5000,17700),
            unreal.Rotator(0,-57,-120),group='Water and light')
light=sun.light_component
light.set_intensity(3.1)
light.set_light_color(unreal.LinearColor(.38,.72,1,1))
light.set_editor_property('atmosphere_sun_light',True)
light.set_editor_property('forward_shading_priority',1)
fill=spawn(unreal.DirectionalLight,'Soft frontal reef fill',unreal.Vector(5000,6800,15100),
           unreal.Rotator(0,-19,-90),group='Water and light').light_component
fill.set_intensity(.95)
fill.set_light_color(unreal.LinearColor(.24,.58,.60,1))
fill.set_editor_property('lighting_channels',unreal.LightingChannels(channel0=False,channel1=True))
fill.set_editor_property('cast_shadows',False)

# Keep the openings in the distant cliffs within one water palette.
gradient_path=folder+'/M_ReefWaterDepth'
gradient=A.load_asset(gradient_path) if A.does_asset_exist(gradient_path) else check(
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        'M_ReefWaterDepth',folder,unreal.Material,unreal.MaterialFactoryNew()),gradient_path)
materials=unreal.MaterialEditingLibrary
materials.delete_all_material_expressions(gradient)
ink=materials.create_material_expression(gradient,unreal.MaterialExpressionConstant3Vector,-220,0)
ink.set_editor_property('constant',unreal.LinearColor(.002,.025,.075,1))
gradient.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
materials.connect_material_property(ink,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
materials.recompile_material(gradient)
check(A.save_loaded_asset(gradient,False),gradient_path)
static('Far open-water colour',cube,unreal.Vector(7000,-12300,11800),(620,1,350),
       material=gradient,group='Water and light')

def mesh(path):
    return asset((rockpack+'/' if path.startswith('SM_') else pack+'/')+path)

# Fit the natural bounding box to the requested screen-space face and depth.
# The decorative meshes share the wall centreline but contribute no collision.
def fitted(label, model, center, size, angle=0, group='Depth', material=None):
    box=model.get_bounding_box()
    dims=box.max-box.min
    scale=(size[0]/max(1,dims.x),size[1]/max(1,dims.y),size[2]/max(1,dims.z))
    local=(box.max+box.min)*.5
    dx,dy,dz=local.x*scale[0],local.y*scale[1],local.z*scale[2]
    shift=unreal.Vector(dx*cos(angle)-dz*sin(angle),dy,dx*sin(angle)+dz*cos(angle))
    return static(label,model,center-shift,scale,unreal.Rotator(0,degrees(angle),0),material,group=group)

reef_types=[mesh('Rocks/BigRock1'),mesh('Rocks/MediumRock2'),mesh('Rocks/ShapeRock')]
ridge_mat=asset('/Game/RockEnv_Pack/Instancials/Rock/MI_Rock_2')
ridge_faces=[mesh('SM_Rock_22'),mesh('SM_Rock_8'),reef_types[0],reef_types[2]]
for wall_index,line in enumerate(walls):
    collision_trace=trace(line,42)
    for i,((x,z),(tx,tz)) in enumerate(zip(collision_trace,collision_trace[1:])):
        length=hypot(tx-x,tz-z)
        angle=atan2(tz-z,tx-x)
        center = unreal.Vector((x+tx)*.5,-110,(z+tz)*.5)
        a=static(f'Wall seam {wall_index+1}.{i+1}',cube,center,
                 ((length+102)/100,5.1,1.42),unreal.Rotator(0,degrees(angle),0),
                 block=True,group='Collision')
        a.set_actor_hidden_in_game(True)
        a.static_mesh_component.set_editor_property('visible',False)
    art_trace=trace(line,19)
    range_profile=(265,240,315,246)
    for cap,(x,z) in enumerate((art_trace[0],art_trace[-1])):
        fitted(f'Reef seam cap {wall_index+1}.{cap+1}',ridge_faces[(wall_index+cap)%4],
               unreal.Vector(x,-340,z),(340,480,305),.32,'Reef ridges',ridge_mat)
    for joint,(x,z) in enumerate(trace(line,10000)[1:-1]):
        fitted(f'Rock buttress {wall_index+1}.{joint+1}',ridge_faces[(wall_index+joint)%4],
               unreal.Vector(x,-330,z),(440,540,400),.24,'Reef ridges',ridge_mat)
    for i,((x,z),(tx,tz)) in enumerate(zip(art_trace,art_trace[1:])):
        length=hypot(tx-x,tz-z)
        angle=atan2(tz-z,tx-x)
        phase=wall_index*.63+i*.72
        depth=(650 if wall_index in (0,1,2) else 510)+sin(phase)*105
        rock=ridge_faces[(wall_index+3*i)%len(ridge_faces)]
        thickness=range_profile[i%len(range_profile)]+cos(phase*.84)*42
        shape=(length+270,depth,thickness)
        center=unreal.Vector((x+tx)*.5,-depth*.5-95+(i%3-1)*32,(z+tz)*.5+sin(phase)*35)
        fitted(f'Reef ridge {wall_index+1}.{i+1}',rock,center,shape,
               angle+sin(phase)*.19,'Reef ridges',ridge_mat)
        if i%3==1:
            # Recess small fractures and plate edges into selected joints.
            knot=unreal.Vector(tx,-260+(wall_index%3)*19,tz+cos(phase)*46)
            fitted(f'Fracture shelf {wall_index+1}.{i+1}',
                   ridge_faces[(wall_index+i+1)%len(ridge_faces)],knot,
                   (260+55*sin(phase),260,185+32*cos(phase)),angle-.31,
                   'Reef ridges',ridge_mat)

# Large, specific landforms across three depth bands. The body reads as a
# left-facing reef fish with a dark eye, dorsal/ventral fins and a forked tail.
cliff=mesh('SM_Rock_35')
slab=mesh('SM_Rock_22')
basalt=mesh('Rocks/MediumRock3')
reef_dome=mesh('Rocks/ShapeRock2')
roundrock=reef_types[0]
forms = [
    ('Head and lower jaw',roundrock,114,365,-1810,3740,1460,5450,-5),
    ('Curved snout upper lip',roundrock,64,281,-850,2000,900,1260,29),
    ('Curved snout lower lip',roundrock,63,437,-905,1900,950,1130,-18),
    ('Head crown',reef_dome,169,232,-1450,2880,1360,1680,12),
    ('Head crown upper strata',basalt,219,201,-1740,2280,1220,1310,8),
    ('Gill rim',slab,245,386,-1050,920,800,4550,-13),
    ('Dorsal fin rising',cliff,371,73,-1270,3000,680,1520,39),
    ('Dorsal fin trailing',slab,455,80,-1250,2700,720,1340,-29),
    ('Ventral fin',slab,390,614,-1100,2950,770,1080,-28),
    ('Tail lobe upper',slab,751,169,-740,3100,900,1820,36),
    ('Tail lobe lower',slab,752,580,-790,3050,960,1890,-38),
    ('Fork top blade',slab,836,204,-820,4520,950,1700,46),
    ('Fork top tip',roundrock,901,139,-820,2260,980,1200,56),
    ('Fork bottom blade',slab,837,545,-820,4520,950,1700,-47),
    ('Fork bottom tip',roundrock,901,613,-820,2260,980,1200,-57),
    ('Fork shoulder',roundrock,794,376,-1200,1900,860,2240,22),
    ('Tail stalk',roundrock,641,392,-1180,2450,870,3020,-4),
    ('Lower shoulder shelf',reef_dome,238,563,-2040,4100,1800,1250,-5),
    ('Crown terraced shoulder',basalt,381,196,-2400,3700,1600,2850,4),
    ('Crown stepped bed',roundrock,477,221,-2900,2900,1500,2100,-3),
    ('Gill basin shelf',reef_dome,400,424,-3450,4900,2100,1850,-8),
    ('Tail basin shelf',basalt,681,432,-3930,4700,2200,2500,3),
    ('West basin root',roundrock,68,624,-6550,4600,2900,3500,8),
    ('Distant rounded west pillar',basalt,137,530,-7750,3700,2300,5400,5),
    ('Distant west foothill',reef_dome,224,593,-7330,3710,2600,2750,-8),
    ('Distant calm middle ridge',roundrock,394,628,-8950,7450,3450,2900,3),
    ('Distant east foothill',reef_dome,668,627,-8150,5800,2900,3000,4),
    ('Distant layered east pillar',basalt,796,560,-8650,3850,2400,6500,-7),
    ('Seabed west bank',reef_dome,256,679,-4600,7690,3800,2080,-4),
    ('Seabed east bank',roundrock,581,687,-5100,8530,3800,2490,5),
]
rear_mat=asset(folder+'/M_MazeDeepWater')
for label,m,x,y,depth,sx,sy,sz,angle in forms:
    fitted(label,m,point(x,y,depth),(sx,sy,sz),angle*.0174533,
           material=rear_mat if depth<=-2300 or label in ('Head and lower jaw','Head crown') else None)
fitted('Fish eye outer shelf',reef_types[1],point(159,247,-445),(1230,530,1070),.14,'Landmarks')
fitted('Fish eye dark centre',mesh('Rocks/ShapeRock'),point(159,247,-128),(645,240,585),.05,'Landmarks')
ring=spawn(unreal.PointLight,'Eye-grotto cyan pool',point(156,252,220),group='Water and light')
ring_light=ring.get_component_by_class(unreal.PointLightComponent)
ring_light.set_intensity(210)
ring_light.set_attenuation_radius(940)
ring_light.set_light_color(unreal.LinearColor(.28,.90,.80,1))

# Reef life grows from selected ledges. Clusters use a height hierarchy and
# open water between them, with specific species assigned to each habitat.
habitats = [
    ('Snout coral terrace',155,380,-180,'Coral/Coral1','Coral/FlowerCoral'),
    ('Upper crown gardens',286,172,-370,'Coral/plateCorals2','Seaweed/SeaweedTall'),
    ('Dorsal kelp ridge',418,132,-410,'Seaweed/SeaweedTall','Coral/PlateCorals1'),
    ('Middle gill thicket',487,361,-270,'Coral/TubeCoral','Seaweed/CoralBush'),
    ('Upper tail kelp',724,172,-330,'Seaweed/SeaweedTall2','Coral/Coral1'),
    ('Tail fan anemones',741,302,-360,'Coral/FlowerCoral','Coral/PlateCorals1'),
    ('Lower tail nursery',721,565,-380,'Coral/TubeCoral','Coral/Coral2'),
    ('Ventral coral terraces',421,564,-280,'Coral/Coral1','Seaweed/Seaweed1'),
    ('Lower gill garden',300,557,-290,'Coral/PlateCoral1','Coral/TubeCoral'),
    ('Exit orange fans',127,471,-380,'Coral/Coral1','Coral/FlowerCoral'),
    ('Entrance fan garden',129,281,-570,'Coral/Coral2','Coral/Coral1'),
    ('Crown plate terraces',343,220,-490,'Coral/PlateCorals1','Seaweed/Seaweed2'),
    ('Crown blue chimneys',469,245,-490,'Coral/TubeCoral','Coral/Coral3'),
    ('Gill starfish walk',530,308,-450,'Coral/FlowerCoral','Coral/PlateCoral1'),
    ('Upper tail nursery',680,250,-485,'Coral/Coral3','Seaweed/SeaweedTall'),
    ('Tail swaying fan garden',730,361,-550,'Coral/Coral1','Coral/plateCorals2'),
    ('Tail lip kelp ledge',756,509,-470,'Seaweed/SeaweedTall2','Coral/TubeCoral'),
    ('Blue fan lower ledge',620,525,-495,'Coral/PlateCoral1','Coral/FlowerCoral'),
    ('Deep return coral bank',492,546,-530,'Coral/Coral2','Seaweed/CoralBush'),
    ('Ventral stars shell bed',364,496,-475,'Coral/plateCorals2','Coral/Coral1'),
    ('Low kelp ravine',255,550,-580,'Seaweed/SeaweedTall','Seaweed/Seaweed2'),
    ('Exit reef shelf',157,444,-445,'Coral/Coral3','Coral/TubeCoral'),
]
for habitat_index,(label,x,y,depth,primary,secondary) in enumerate(habitats):
    a = point(x,y+13,depth-170)
    fitted(label+' footing',reef_dome,a,(970,710,320),.04,'Landmarks',ridge_mat)
    fitted(label+' second shelf',reef_dome,point(x+17,y+22,depth-390),
           (760,670,250),-.08,'Landmarks',ridge_mat)
    for i,(dx,dz,extent,dy) in enumerate([(-21,10,235,-230),(-14,3,385,-95),(-6,1,510,10),
                                          (2,-7,620,-85),(10,5,340,30),(20,11,260,-220),
                                          (23,6,395,-355)]):
        m=mesh(primary if i in (1,2,3) else secondary)
        plant=point(x+dx,y+dz,depth+dy)
        plant.z=a.z+86+extent*.46+dz*2
        fitted(f'{label} {i+1}',m,plant,
               (extent*.79,extent*.66,extent),(.095*(i-3)),'Landmarks')
    for i,(dx,dz,size) in enumerate([(-14,16,150),(8,17,185),(20,22,125)]):
        m=mesh(('Seaweed/Moss','Fish/StarfishOrange','Seaweed/BigMoss')[(habitat_index+i)%3])
        plant=point(x+dx,y+dz,depth-10)
        plant.z=a.z+110+dz*1.5
        fitted(f'{label} understory {i+1}',m,plant,
               (size,size*.85,size*.55),.16*(i-1),'Landmarks')
    if habitat_index%2==0:
        lamp=spawn(unreal.PointLight,label+' reflected light',point(x,y-12,535),group='Water and light')
        c=lamp.get_component_by_class(unreal.PointLightComponent)
        c.set_intensity(110 if habitat_index<10 else 88)
        c.set_attenuation_radius(1375)
        tint=(.75,.49,.25) if primary in ('Coral/Coral1','Coral/Coral2') else (.26,.57,.83)
        c.set_light_color(unreal.LinearColor(*tint,1))

# A few distant shoals give a size cue behind the traversable reef walls.
shoal = mesh('Fish/AngelFish')
for name,x,y,depth in [('Crown blue shoal',332,228,-2150),
                       ('Tail current shoal',763,402,-2950),
                       ('Seabed shoal',515,570,-2450)]:
    for i,(dx,dz,size) in enumerate([(-13,-7,120),(-4,7,105),(5,-4,130),(17,3,115),(20,-11,95)]):
        fitted(f'{name} {i+1}',shoal,point(x+dx,y+dz,depth-i*110),
               (size,size*.38,size*.56),.11,'Depth')

# Short vent plumes and long trails accent the gardens, with sparse marine
# snow and finer caustic shafts against the fish silhouette's outer edge.
def water_effect(name,template,x,y,depth,scale=(1,1,1)):
    actor=spawn(unreal.NiagaraActor,name,point(x,y,depth),group='Water and light')
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.get_component_by_class(unreal.NiagaraComponent).set_asset(
        asset('/Game/StylizedUnderwater/Niagara/'+template))

vents=[
    (139,348,-470,.56),(189,493,-640,.85),(270,365,-715,.68),(331,242,-1080,.71),
    (398,402,-1200,.94),(472,229,-1280,.8),(549,357,-950,.62),
    (596,531,-640,1.08),(666,296,-850,.7),(718,402,-550,.65),(751,491,-1430,1.08),
    (697,555,-1250,.87),(538,543,-955,.86),(422,594,-590,.75),(277,567,-1100,.89),
    (179,465,-700,.7),
]
for i,(x,y,depth,size) in enumerate(vents):
    water_effect(f'Reef bubble vent {i+1}','P_Bubbles',x,y,depth,(size,size,size))
for i,(x,y,depth) in enumerate([(160,350,-1550),(355,210,-1830),(539,348,-1600),
                                (755,260,-1700),(638,556,-1820),(350,545,-1750)]):
    water_effect(f'Drifting marine snow {i+1}','P_Particles',x,y,depth,(4.8,4.8,5.0))

rays=mesh('GodRays/godray')
shaft_layout=[
    (141,144,-1360,.56,2.3,43),(214,192,-690,.34,1.7,-29),
    (322,124,-1590,.61,2.55,8),(433,151,-1040,.5,2.2,74),
    (494,212,-1800,.45,2.0,35),(565,274,-1170,.33,1.6,-42),
    (641,175,-1200,.38,2.2,62),(735,148,-1150,.64,2.55,27),
    (777,260,-2400,.51,2.7,-31),(675,389,-2400,.52,2.36,58),
    (497,411,-2960,.33,1.8,-19),(275,386,-2570,.45,2.15,26),
]
for i,(x,y,depth,width,length,rotation) in enumerate(shaft_layout):
    static(f'Surface light shaft {i+1}',rays,point(x,y,depth),(width,width,length),
           unreal.Rotator(0,(-1 if i%3==1 else 1)*(4+i%5),rotation),group='Water and light')

for text,x,y,size in [('ALTERNATE A + D TO SWIM   |   AIM WITH MOUSE',137,344,33),('EXIT',113,409,52)]:
    label=spawn(unreal.TextRenderActor,text,point(x,y,175),unreal.Rotator(0,0,90),'Gameplay')
    c=label.text_render
    c.set_text(text)
    c.set_world_size(size)
    c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    c.set_text_material(asset(HUB+'/Materials/M_LegibleMemoryText'))

view=unreal.Vector(6350,15400,11800)
editor.set_level_viewport_camera_info(view,unreal.Rotator(0,0,-90))
check(levels.save_current_level(),'save fish-shaped Level 4')
unreal.log_warning('FISH_MAZE_SAVED')

