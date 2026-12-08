# The Last Race

Map: `/Game/DreamSeeker/Levels/LastRace/LV_TheLastRace`.
Enter through the fifth cloud in `Dreamhub_MemoryCauseway`. The original team map `Level_5_Swimming` is preserved.

This dream uses the current race pawn, team hand-drawn DreamInk swimming sheet, world lucidity widget, mouse steering, alternating A/D kicks, Shift sprint, and inherited pause/restart controls. The separate character material keeps the atlas legible in the low light. Original character assets are unchanged.

The race has three opponents and no ordinary victory or defeat overlay. Crossing X=10880 reveals the wall and stops the swimmer. After a 1.1 second stunned pause, an eight second descent gradually extinguishes the pool lights, fades the ambience, and fades the camera to black. After 1.2 seconds of full black, the existing completion system saves `DreamSeeker.Memory.05` and returns to the hub. That cloud's existing gold completion beacon reads the same slot. The ending door continues using all five existing completion slots.

Lucidity does not recover in this final dream. Spending is clamped to a one-point reserve until the impact so the shared zero-lucidity restart cannot interrupt the scripted ending. Lucidity reaches zero during full blackout. Movement and return-to-hub input are disabled after impact. Leaving before impact does not award completion.

`GameFeatures` is enabled because the current team AssetManager configuration already scans GameFeatureData; otherwise startup reports missing class errors.

Validation: `validate_last_race.py` compiles the Level 5 Blueprints and checks the fifth cloud, completion beacon and preserved original map. `test_last_race.py` creates excluded QA maps for sprint, steady swimming, and frame captures. QA maps use separate `DreamSeeker.QA.LastRace.*` save slots, never the player's real completion slot. Generated captures and logs live under Saved. Test maps are excluded from cooking.

The build/refinement scripts are one-time authoring steps, not runtime dependencies. For recreation, run in order: build_last_race.py, build_last_race_scene.py, refine_last_race_character.py, restore_last_race_ink_color.py, fix_last_race_exposure.py, fix_last_race_atlas_mips.py, add_last_race_audio.py, fix_last_race_cutscene.py. Run validation separately. Do not rerun graph patches on already patched assets.
