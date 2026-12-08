"""Check native playthrough evidence without writing player progress."""
from pathlib import Path
import json,re
project=Path(__file__).resolve().parents[2];logs=project/'Saved/Logs';report={}
for name,fps in (('LastRaceRevision120',120),('LastRaceSteadyRevised',60),('LastRaceRevisionFinal',30)):
 text=(logs/(name+'.log')).read_text(encoding='utf-8-sig',errors='replace')
 assert not any(s in text for s in ('Accessed None','Blueprint Runtime Error','LogScript: Error:')),name
 phases=[int(x) for x in re.findall(r'\.Phase = (\d+)',text)];assert phases==[0,1,6,2,3,4,5],(name,phases)
 jump=max(map(float,re.findall(r'MaxCrashFrameJump = ([\d.]+)',text)));assert jump<600/fps+1,(name,jump)
 assert 'Load map complete /Game/Dreamhub_MemoryCauseway' in text,name
 report[name]={'fps':fps,'phases':phases,'max_horizontal_step_cm':jump,'returned_to_hub':True}
steady=(logs/'LastRaceSteadyRevised.log').read_text(errors='replace');health=[float(x) for x in re.findall(r'/Game/__LastRaceQA/Steady[^\n]+CurrentLucidity = ([\d.]+)',steady)];assert health==[25,25,25,25,25,0,0],health
idle=(logs/'LastRaceIdleRevised.log').read_text(errors='replace');assert [int(x) for x in re.findall(r'\.Phase = (\d+)',idle)]==[0,1];assert not (project/'Saved/SaveGames/DreamSeeker.QA.LastRace.Idle.sav').exists()
assert 'Load map complete /Game/Dreamhub_MemoryCauseway' in (logs/'LastRaceEarlyExit.log').read_text(errors='replace')
assert 'Load map complete /Game/DreamSeeker/Levels/LastRace/LV_TheLastRace' in (logs/'LastRaceRevisedHubEntry.log').read_text(errors='replace')
assert 'Success - 0 error(s), 0 warning(s)' in (logs/'LastRaceRevisedCook.log').read_text(errors='replace')
report.update(steady_lucidity_values=health,idle_does_not_award=True,early_exit_returns_to_hub=True,fifth_cloud_enters_revised_race=True,windows_cook='passed')
(project/'Saved/LastRaceRevisionReport.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
