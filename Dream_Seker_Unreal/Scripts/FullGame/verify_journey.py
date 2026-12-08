"""Verify the recorded full journey and preservation of existing player progress."""
from pathlib import Path
import json,re,hashlib
project=Path(__file__).resolve().parents[2];saved=project/'Saved';text=(saved/'Logs/FullGameJourney.log').read_text(encoding='utf-8-sig',errors='replace')
stages=[int(x) for x in re.findall(r'FULL_GAME_QA_BEGIN STAGE (-?\d+)',text)];expected=[-1,0,1,0,2,0,3,0,4,0,5,0,6];assert stages==expected,stages
assert not any(x in text for x in ('FULL_GAME_QA_FAIL','Accessed None','Blueprint Runtime Error','LogScript: Error:'))
for marker in ('MENU_START','FUTURE_CLOUD_BLOCKED','EARLY_DOOR_BLOCKED','MAZE_EARLY_EXIT_BLOCKED','ALL_FIVE_COMPLETE','COMPLETE'):assert 'FULL_GAME_QA_'+marker in text,marker
assert text.count('FULL_GAME_QA_HUB_GATES_PASS')==6
assert 'Load map complete /Game/UI/MainMenu/Menu_Lv' in text
before=json.loads((saved/'PlayerSavesBeforeFullGameQA.json').read_text(encoding='utf-8-sig'));before=[before] if isinstance(before,dict) else before
for item in before:assert hashlib.sha256((saved/'SaveGames'/item['Name']).read_bytes()).hexdigest().upper()==item['Hash'],item['Name']
for i in range(1,6):assert (saved/'SaveGames'/f'DreamSeeker.QA.FullGame.20261208.{i:02d}.sav').exists()
report={'menu_to_all_five_to_ending_to_menu':True,'stage_order':stages,'hub_gate_checks':6,'future_cloud_blocked':True,'early_door_blocked':True,'maze_requires_all_lights':True,'existing_saves_preserved':len(before),'runtime_blueprint_errors':0}
(saved/'FullGameVerification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
