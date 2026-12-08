# Full game integration

The main menu opens the Dream Hub. New progress follows dreams 1–5 in order. Completed dreams remain replayable; replaying never clears another seal. The five-light door only opens after all five real completion slots exist, then fades into the awakening ending. E returns from the ending to the menu. Existing player progress is preserved.

Production worlds:

1. `/Game/DreamSeeker/Levels/FirstRipple/LV_FirstRipple`
2. `/Game/DreamSeeker/Levels/AgainstTheTide/LV_AgainstTheTide`
3. `/Game/Level_3_Fishing`
4. `/Game/Level_4_Maze`
5. `/Game/DreamSeeker/Levels/LastRace/LV_TheLastRace`

Hub: `/Game/Dreamhub_MemoryCauseway`. Ending: `/Game/DreamSeeker/FullGame/LV_Awakening`. Menu: `/Game/UI/MainMenu/Menu_Lv`.

The team's fish-shaped reef and collision layout are retained. Dream 4 adds three golden memory lights spread along the reef route. Each restores 30 lucidity once; all three are required before the mouth exit can save completion. The HUD explains progress and controls. Mouse aiming, alternating A/D strokes, generous rhythm recovery and Shift sprint match the established swimming system. The shared paper shader uses the team's existing DreamInk sheet, with correct atlas orientation and readable brightness. The hub retains normal movement and jumping.

The integration includes the current main/credits, 2d-player-character maze and background_sounds branches. The two conflicting audio-branch map originals are preserved under `Art/IntegrationSources/BackgroundSounds`, with their music reapplied to the active gameplay maps. No branches or original team levels are deleted. All five soundtracks and intro media use project-relative movie paths, with the raw media staged for the Windows build. The final soundtrack fades with the accident memory. The existing menu intro and credits remain intact, with a usable-button fallback if video cannot open.

Progress is stored in `DreamSeeker.Memory.01` through `.05`; dream 5 means the accident memory is recovered, not a race victory. Clouds check their own completion and all preceding slots. The final door independently checks all five slots at interaction, rather than trusting the visible lights. The unused MVP acknowledgement is hidden. Saves are written only by real objective completion. `BP_DreamCompletion.ReturnWorld` defaults to the production hub and allows isolated tests to redirect their return without changing real saves.

Validation uses `build_journey_qa.py` and separate `DreamSeeker.QA.FullGame.20261208.*` slots. It starts through the production menu action, tests blocked future entry and an early door attempt, plays dreams 1/2/4/5 with actual strokes and collision, steers the fishing lure to its target, attempts the maze exit before collection, checks cloud/replay states on every hub return, opens the door after five completions, and returns from the ending to the menu. `verify_journey.py` checks the resulting log and hashes of existing player saves. QA worlds and merge-inspection worlds are excluded from cooking. Runtime test logs/captures/reports are under Saved.

The Windows Shipping package was built with the menu, hub, five dreams and ending. Container verification checks all eight maps and excludes QA content. The four level-media tracks and two intro videos are staged as loose movie files. The unused GameFeatureData scan/plugin setting was removed after confirming zero GameFeatureData assets; the project packages with Unreal's prebuilt Blueprint runtime, without a generated code target.

Authoring scripts are one-time integration steps, not runtime dependencies. Order: build_progression.py; fix_audio_and_menu.py; polish_maze.py; build_ending.py; expose_entry_actions.py; refine_visuals.py; fix_ink_orientation.py. Graph-patching steps should not be reapplied to already patched assets. Build/visual-check scripts are separate from production content.
