from pathlib import Path
import subprocess,re,shutil
repo=Path.cwd();common=Path(subprocess.check_output(['git','rev-parse','--git-common-dir'],text=True).strip()).resolve()
for name in ('Dreamhub_MemoryCauseway','Level_4_Maze'):
 path='Dream_Seker_Unreal/Content/'+name+'.umap'
 pointer=subprocess.check_output(['git','show',':3:'+path]);oid=re.search(rb'oid sha256:([a-f0-9]+)',pointer).group(1).decode();obj=common/'lfs/objects'/oid[:2]/oid[2:4]/oid
 assert obj.exists(),obj
 archive=repo/'Art/IntegrationSources/BackgroundSounds'/(name+'.umap');archive.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(obj,archive)
 temp=repo/'Dream_Seker_Unreal/Content/__IntegrationSources/BackgroundSounds'/(name+'.umap');temp.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(obj,temp)
 print('Preserved audio branch map:',name)
