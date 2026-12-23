# Achilles A09 · Actor cues

December 23, 2026 · [Scoped ROM](../artifacts/achilles/redesign/voice/A09/ssb64asm_extra.z64) · [Rehearse the four poses](../artifacts/achilles/redesign/voice/A09/index.html) · [A08 announcer](achilles-polish.md)

**The fighter still needs recordings.** Sound’s content policy prevented saving the voice. No Greek fighter speech, exertion sounds or victory roar are in A09. The separate announcer still calls Αχιλλέας on selection and results. The rehearsal plays that call on the solo winner clock and can audition a local audio file against the exported motion. It keeps the take in the tab.

## Performance

Start with the first win. At tick 13 he coils over the shield. Release the roar as the spear rises at tick 24. Aim for a single raw, rising vowel that reaches full force at the crest on 42. Let the last bit of air escape by 84. The stance should read as a challenge to anyone still standing.

| Gesture | Planned recording | Direction |
| --- | --- | --- |
| Spear raised | `roar.wav` | Wordless. Start at 0.40 s. About one second from attack to final breath. |
| Pointing the spear | `challenge.wav` · Ποιος άλλος; | “Who else?” at tick 29. Throw the question in the next opponent’s face. |
| Shield salute | `myrmidons.wav` · Μυρμιδόνες! | “Myrmidons!” at tick 25. Plant the shaft, call the ranks and accent the shield lift. |
| Shield drum | `come.wav` · Έλα! | “Come on!” at tick 51, after the third clang at 40. |
| Full spear release | `finish.wav` · Τέλος! | “It’s over!” on release. Keep the windup clear. |
| Successful counter | `back.wav` · Πίσω! | “Back!” when the shield answers a hit. |
| Back throw | `now.wav` · Τώρα! | “Now!” at tick 4 as he commits to the lift. |

The [cue sheet](../scripts/achilles/voice/score.py) keeps both jabs and the fast pokes free of speech. Short attack efforts use `cut`, `thrust`, `effort` and `rise`. The remaining reactions use `jump`, `hurt`, `lift`, `defeat` and `fall`. Reserve a single descending **Όχι!** (“No!”) for the star KO. The two regular KO slots trigger together, so the second stays silent. No repeated speech during stun or sleep.

The preview assumes the ordinary solo results sequence. The pose starts at screen tick 120 and the name request comes at 210. The orange band ends at pose tick 86 to allow a four-tick gap. Team results and the overlap with the opening winner announcement still need a live listen. Winner poses hold the last sample in the preview. It omits game music and effects.

## What changed in the ROM

A08 muted the usual fighter voice attributes. Ten common action routes bypassed those attributes. A09 replaces those event streams for Achilles alone, leaving the action files and flags alone. Both aerial jumps, three tech routes, both ledge attacks, shield break, stun and sleep now skip the inherited voice. There is no change to the shared fighter resources. All 76 motion files, model, rig, scene, art and announcer remain byte-identical.

The [event report](../artifacts/achilles/redesign/voice/A09/voice.json) compares the compiled commands against A08, resolves the backward tech alias and checks all three loop targets. The native command interpreter ran each affected action. The jump sound 0x54 and tech sounds 0x11 and 0x0B still fire. Quick ledge attack has three hitboxes on 4–7, slow has two on 9–14. Graphics, sound allocation, model updates and rumble are service boundaries. A separate in-memory dry run used the proposed waits and commands for 22 cues and checked seven attribute aliases. It tests timing without loading audio into the game.

[Announcer tables and decoded sample](../artifacts/achilles/redesign/voice/A09/audio.json), [boot checks](../artifacts/achilles/redesign/voice/A09/boot.json), [heap](../artifacts/achilles/redesign/voice/A09/heap.json), [movement routes](../artifacts/achilles/redesign/voice/A09/routes.json), [ground](../artifacts/achilles/redesign/voice/A09/ground.json) and [air](../artifacts/achilles/redesign/voice/A09/air.json) passed offline. All three win rows were checked through the first update. The rehearsal ran through all three wins and taunt and was inspected at the cue frames. The open chest at 24 and extended point at 29 read clearly. The salute should build from the low plant into the raised shield. This pass did not reassess the acting on other motions, retest specials or throws, or verify a new vocal performance.

## Playtest

Pick Achilles **0x4D** in the separate **32 KB SRAM** test. Keep the R43 full roster and its 96 KB save separate. With two players, double-jump both ways, tech in place and roll, and attack off the ledge at low and high damage. Listen for the movement and impact sounds without another fighter’s shout. Break his shield, let him recover, then try another round from results. Project64 and hardware checks are open.

## Checkpoint and rebuild

[A09 build](../artifacts/achilles/redesign/voice/A09/build.json) · SHA-256 `725da07dae72cd4686b557bb76b5ae89ac0d2d8c6d285977e7ddfa57a7c1235a`. The 127 matched package inputs are on `codex/achilles-a09` from `codex/achilles-a08`. Keep new takes out of this frozen build.

Use the locked environment, the frozen R43 checkout and the matched A08 package and ROM. Run each job separately under the shared heavy-resource lease. Paths below are relative to `scripts/achilles`.

1. Stage a clean copy with `ground/stage.py stage --voice`. A09 used no actor inputs. For a future voiced pass the installer accepts individual trimmed, 16-bit PCM 16 kHz WAVs in `artifacts/achilles/redesign/voice/final`. It rejects clipped or overlong victory takes. Use a new result folder and preserve the previous matched package.
2. Run `voice/install.py`, `ground/stage.py A09 --voice` and `voice/verify.py A09 full`. Only available takes get native IDs and commands.
3. For this quiet build copy the A08 reference name WAV into the voice workspace’s parent. Run `polish/verify.py A09 audio 1 2 3 --voice`, `ground/verify.py A09 --voice` and `air/verify_air.py A09 --voice`. These A08 regression tests expect silent actor slots. Check any future actor recordings separately in the compiled sound bank and at actual playback.
4. Run `voice/preview.py A09` and then `node --v8-pool-size=1 scripts/achilles/voice/playback.cjs` from the checkout root with the local Playwright module available.
