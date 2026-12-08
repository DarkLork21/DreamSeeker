# The Last Race

Map: `/Game/DreamSeeker/Levels/LastRace/LV_TheLastRace`. Enter through the fifth cloud in `Dreamhub_MemoryCauseway`. The original team map `Level_5_Swimming` is preserved.

Level 5 recalls the real pool-race accident: the head injury caused the coma and the dream space. This sequence recovers that memory; it does not represent a new injury, a race victory, or waking from the coma. The existing five-seal ending-door progression is preserved.

The race uses the current team hand-drawn DreamInk character, world lucidity widget, alternating A/D strokes, Shift sprint, and inherited pause/restart controls. Only this race fixes swimming forward in the surface lane; free mouse aiming would allow bypassing the pool wall. Other levels and original character assets are unchanged. The HUD shows the start countdown, lane, live position, elapsed time and final-length progress, with audible ready/start signals.

Three rivals vary their pace and stop at the permanent end wall. They remain present through the accident. The player races freely until X=10580. A cubic Hermite handoff captures the actual position and velocity and takes the final stroke into contact at X=10820. A brief compression, eased recoil and one-second stunned reaction lead continuously into a ten-second descent with gradual rotation, sequential light falloff, ambience fade and camera blackout. The ink animation cannot override the choreography. Pause/restart remains available while swimming and hub-exit actions are blocked after contact.

The black screen quietly reveals “This is where the dreaming began.” After 4.8 seconds, the existing completion system saves `DreamSeeker.Memory.05` and returns to the hub. The fifth cloud says `MEMORY RECOVERED`, and hub acknowledgement describes the race/impact memory rather than celebrating a win. Leaving early does not award completion.

Lucidity cannot recover in this final memory. Spending keeps a one-point reserve until the injury so the shared zero-lucidity restart cannot interrupt the story. Lucidity reaches zero during blackout. The earlier dreams retain their existing recovery/failure rules.

Validation: `validate_last_race.py` compiles the Level 5 Blueprints and checks the lane rule, three rivals, visible wall, actor references, fifth cloud and memory beacon. `test_last_race.py` creates excluded QA maps for sprint, steady swimming, idle and rendered playthroughs, using separate `DreamSeeker.QA.LastRace.*` save slots. `verify_race_logs.py` checks phase order, frame-to-frame displacement, no premature idle completion, no rhythm recharge, hub routes and Windows cooking. Reports, logs and captures are under Saved. QA maps are excluded from packaged content.

Verified native playthroughs at 30, 60 and 120 FPS: countdown → race → continuous approach → contact/recoil → sinking → blackout → saved hub return. The steady-swimming test retains 25 lucidity until blackout. Idle never awards a seal; early hub return leaves the player's completion save untouched. Final Windows cook: zero errors and zero warnings.

The original one-time authoring scripts remain available: build_last_race.py, build_last_race_scene.py, refine_last_race_character.py, restore_last_race_ink_color.py, fix_last_race_exposure.py, fix_last_race_atlas_mips.py, add_last_race_audio.py, fix_last_race_cutscene.py. The current revision rebuilds the director/HUD with revise_last_race.py, followed by add_race_start_signal.py. align_race_contact.py and preserve_cinematic_pause.py retain the incremental refinements, already incorporated in revise_last_race.py. These scripts are not runtime dependencies; do not rerun one-time graph patches over already patched assets. Run validation separately.

The full-game integration removed the unused GameFeatureData scan and disabled GameFeatures after confirming no game-feature assets exist. This keeps the Blueprint project compatible with Unreal's prebuilt Windows runtime.
