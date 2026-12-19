# Cú Chulainn · Ríastrad

December 18, 2026 · [Play the full R32 roster](../Playtest/EXTRA29-20261218R32-CU-RIASTRAD-SRAM96.z64) · [Play the taunt with sound](../artifacts/cu-r32/review/Riastrad-R32.avi) · [Frame viewer](../artifacts/cu-r32/review/index.html) · [Hear Cú](../artifacts/cu-r32/review/challenge.wav)

**Scaoil an cú!** *Unleash the hound!* Pick **Cú 0x54** and taunt. He plants his feet and pulls in the shield. One shoulder swells first, then his face splits into a fanged grin. His arms fly apart and he throws his head back. As the cry peaks he turns his head across the screen. The mane folds down, the knees take his weight and he catches the spear in guard.

[Compare the old and new taunts at one scale](../artifacts/cu-r32/review/comparison.gif) · [See the poses side by side](../artifacts/cu-r32/review/comparison.png) · [Inspect the roar](../artifacts/cu-r32/review/roar.png) · [Original design](cu-riastrad-plan.md)

## What to try

- Pick Cú on both ports. Taunt on opposite sides of Dream Land and listen over the music. Does the burst read as joy? Can you see the teeth at a two-player camera distance?
- Have one Cú hit or grab the other during the shout. Check that the interrupted fighter returns to his ordinary shape and falls silent. Then try the chariot and a charged spear. Watch through a stock change, a tag and a second match.
- On EverDrive-64 PRO select **SRAM96** and **Start Game / STD**. R31 and R32 have the same save layout identifier. Keep the [previous build](../Playtest/EXTRA29-20261218R31-CU-GAEILGE-SRAM96.z64) for comparison.

## Motion and voice

| Ticks | What changes |
| --- | --- |
| 0–9 | Cú folds forward and freezes for two ticks. The call starts at 9. |
| 10–19 | The back, neck and spear shoulder swell. The second arm follows with a smaller crest and bared teeth. |
| 20–45 | The jaw opens and the crest rises. He rocks back, dips once and turns into the sustained *cú* around tick 32. |
| 46–60 | The jaw closes. He catches his weight, turns back and settles into guard. The sample ends at 58½. The action releases at 60. |

The big form is cosmetic. Cú keeps his usual collision definitions, vulnerability and control timing. The display routine saves each joint’s original drawing on that player’s stack, uses the temporary geometry for one draw and restores every pointer. Missing nodes or files fall back to the native draw. The spear and shield remain in his hands. The new displays share the loaded spear file. It grows from 1,536 to 81,680 bytes. The original projectile, attributes and damage are intact.

I used the [R31 voice setup](cu-gaeilge-r31.md) for an original Irish call. A second, lower layer roughens the last vowel and the consonants stay clear of that layer. It is a synthetic phonetic approximation. [Decoded sample](../artifacts/cu-r32/review/challenge.wav) · [Clean take](../artifacts/cu-r32/studio/3.wav) · [Credits and audio settings](../artifacts/cu-r32/workspace/extra_characters/CuChulainn/audio_sources.json). The design notes link the Irish dictionary entries and the account of the transformation.

## Offline review

I reviewed the exported R32 taunt from guard through recovery on the [spear side](../artifacts/cu-r32/review/frames-0.png), [shield side](../artifacts/cu-r32/review/frames-1.png) and [three-quarter angle](../artifacts/cu-r32/review/frames-2.png) against the [R31 challenge](../artifacts/cu-r32/review/frames-3.png). The first pass hid the face behind the weapon. Pulling the spear farther behind him leaves the jaw exposed on the first beat. The turn on the second beat brings it into view from the shield side. The grin reads best from the spear side. The mane and chest are the strongest cues at distance. The growth happens in deliberately sharp steps.

The [geometry measurements](../artifacts/cu-r32/review/sizes.json) put the crown at tick 24 about 24% higher than in guard, excluding the weapon. The replacement torso is 40% wider across its local mesh. The [comparison GIF](../artifacts/cu-r32/review/comparison.gif) holds the endpoints and samples every other tick. The [interactive viewer](../artifacts/cu-r32/review/index.html) contains all 61 poses including the end frame. The local browser blocked opening the file. Its syntax, four image sheets and embedded audio checked out. Timing and readability in a real match still need review. I did not reassess the acting of unchanged actions in this pass.

- [Saved scene replay](../artifacts/cu-r32/replay.json) reproduces the exported taunt and marker frames. [Full build](../artifacts/cu-r32/candidate/build.json) and [single-fighter build](../artifacts/cu-r32/scoped/build.json) use the same package.
- [Native file load](../artifacts/cu-r32/candidate/residency.json) resolved all 117 internal pointers and reused the same loaded file on a second port with supplied DMA and decompression. [Drawing test](../artifacts/cu-r32/candidate/riastrad.json) ran 336 calls per build, including every tick in opposite phases on two actors, missing parts, a reused actor, interruption and reset. The harness checks the model pointers at the native draw call and immediately afterwards. It supplies the actor state and stops at the graphics routine.
- [Voice test](../artifacts/cu-r32/candidate/taunt-audio.json) follows the compiled action and sound cleanup. Hit, grab, fall and side KO each ran at ticks 8, 9, 31 and 51, spanning all four ports. The test supplies the interruption outcomes and mixer handles. It also checks expired and reused handles, failed allocation, a separate voice and the native preserve flag.
- [Roster checks](../artifacts/cu-r32/candidate/qualification.json) matched 47 unchanged Cú animations, the original character model, 1,796 bytes of ground and special move commands, the aerial commands and 2,723 other animation bindings. The [charged tip](../artifacts/cu-r32/candidate/launch.json) still projects a side crossing for Mario at 75% from center under the existing test conditions. The [184 contact cases](../artifacts/cu-r32/candidate/contact.json), [specials](../artifacts/cu-r32/candidate/specials.json) and [all ten voice routes](../artifacts/cu-r32/candidate/voices.json) passed. The [full regression run](../artifacts/cu-r32/candidate/regressions.log) passed all 81 tests.

**Still open** — Jack’s emulator and N64 results, real match memory and sound levels with multiple fighters, Irish-speaker feedback, and checking that a tag or new match clears the effect. The previews use exported meshes at a fixed scale and the decoded game sound. They are offline renders.

## Checkpoint

[Matched R32 package](../artifacts/cu-r32/release/extra_characters/CuChulainn/) · [Authoring and tests](../artifacts/cu-r32/workspace/scripts/cu_chulainn/r32/) · [Source record](../artifacts/cu-r32/checkpoint.json)

Keep `codex/cu-chulainn-r32` with this release. R31 is the parent. The full ROM SHA-256 is `308e4ce02a66119135365b249541027f0f5752c07415ad917bc383923105574d`.

The [source inventory](../artifacts/cu-r32/release/source.json) records one post-build documentation fix. I removed an inherited instruction to knock the shield from the package README and refreshed its checksum. Every game input matches the [unmodified build capture](../artifacts/cu-r32/workspace/extra_characters/CuChulainn/).

To reproduce in a fresh checkout of the R32 branch with the matched R31 artifacts and locked dependencies, run the branch’s `scripts/cu_chulainn/r32/stage.py`. Then run `build.py scoped candidate` and `verify.py` from the staged R32 scripts with the checkout as working directory. Use one shared heavy-resource lease per job. The exported voice is included. The optional authoring scripts use the local R31 studio.
