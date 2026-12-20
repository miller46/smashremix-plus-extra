# Cú Chulainn · Rising spear

December 19, 2026 · [R37 full roster](../Playtest/EXTRA29-20261219R37-CU-RISING-SPEAR-SRAM96.z64) · [Compare R36 and R37](../artifacts/cu-r37/review/index.html)

Pick **Cú 0x54**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. This build preserves the R36 roster, save layout, Hero Light taunt, Irish voice and neutral-B strength.

## Playing it

1. Start with three quick neutral A taps. Once Cú starts alternating stabs, tap comfortably for ten seconds. Try it in empty space, against Sonic and into a shield. Vary the rhythm, stop, turn and try a single jab. Check that holding A alone does not sustain it.
2. Tilt up gently and press A on the ground. Watch Cú dip behind the shield and jab overhead. Catch a falling opponent slightly in front, directly above and just behind him. Check both directions.

## Why the flurry stopped

Jack saw short bursts during continuous tapping. In R36 each five-frame stab required a fresh press or release to land inside that stroke’s input window. The native start routine cleared the latch each time Cú went back to the low stab. A fast, evenly spaced test could run for ten seconds while an ordinary rhythm dropped out.

In the [R36 replay](../artifacts/cu-r37/previous.json), tapping every ten frames with the button down for two brought Cú back to idle at frame 38. The last input was frame 120. The issue reproduced with gaps of 6, 8, 9, 10, 11 and 12 frames. This is separate from the earlier crash.

The first two jabs keep their entry rules. Once the rapid action begins, each new A press refreshes a 16-frame window on that fighter. The remaining time carries over between low and high stabs. Successive stabs are still five frames apart. There is no repeat counter or time limit. When tapping stops, the current stroke finishes after the window expires and Cú takes eight frames to return to guard.

[Rapid A loop](../artifacts/cu-r37/review/rapid-a.gif) · [Both facings](../artifacts/cu-r37/review/rapid-a.png) · [Compiled input traces](../artifacts/cu-r37/candidate/chain.json)

## Grounded Up + A

The old action started upright with both feet lined up. His hips stayed fixed and the point held exactly the same position through all six active frames. The new Blender action starts in his current guard. His knees flex, his gaze leads the strike and the shield opens as the point crosses overhead. He absorbs the return through the legs. Up smash and up air are unchanged.

The 40-frame duration, frames 12–17 of contact, four hitbox commands and 12% tip / 8% shaft damage stay the same. The hitboxes follow the moving hand, so the area covered changes. Check the new arc against real jumps.

[Up tilt loop](../artifacts/cu-r37/review/up-tilt.gif) · [Both facings](../artifacts/cu-r37/review/up-tilt.png) · [Contact data](../artifacts/cu-r37/candidate/up_tilt.json) · [Blender replay](../artifacts/cu-r37/replay.json)

## Offline review

| Actions | R37 verdict | Evidence and remaining questions |
| --- | --- | --- |
| Grounded up tilt, including guard at both ends | Acceptable offline | Both side views show the knee dip and shoulder drive. The earlier draft pulled the rear boot up and snapped the elbow on the return. The revision keeps boot travel under one native unit and reduces the largest frame-to-frame joint turn from 70 to 43 degrees. The hand briefly passes the face from the spear side. |
| Jab 1, jab 2, both rapid strokes and exit | Acceptable offline | The two guard jabs feed an uninterrupted alternation through the low and level poses. Stopping produces one recovery. Review covers both facings at matched scale and the first return to guard. Later taps that might start another combo are outside this replay. |
| Other 42 clips | Unreviewed this pass | No new artistic verdict on other combat actions, movement, taunt, menus or results. |

Both builds passed 40 rapid-A input sequences and 36 up-tilt contact or miss probes. The uneven sequence lasted over ten seconds and produced 123 rapid strokes per facing. A sustained press without new taps did not lock the fighter in the flurry. All six rhythms that stopped early in R36 stayed active through the last tap on both sides. The [rapid physics check](../artifacts/cu-r37/physics-candidate.json) passed 40 trials without the earlier exception.

The full roster passed offline boot, 81 regressions, motion checks for 126 fighters and 184 neutral-B contact cases. Launch projections match R36. The up tilt is the only changed clip among Cú’s 48, and all 2,723 other motion entries match R36. The taunt and its Irish call passed the two-player checks.

The replays use the installed action routines and staged input, contact and motion conditions. They do not reproduce a live controller, hitlag, pushback or the game camera. Project64 and N64 feedback remains open.

[Full qualification](../artifacts/cu-r37/candidate/qualification.json) · [Roster tests](../artifacts/cu-r37/candidate/regressions.log) · [Matched fighter](../artifacts/cu-r37/workspace/extra_characters/CuChulainn/) · [Source and checks](../artifacts/cu-r37/workspace/scripts/cu_chulainn/r37/) · [Checkpoint](../artifacts/cu-r37/checkpoint.json)

Branch **codex/cu-chulainn-r37** over **codex/cu-chulainn-r36**. With the matched earlier artifacts available and a fresh R37 output directory, run the branch’s `scripts/cu_chulainn/r37/stage.py`. Use the staged scripts from the checkout root under the existing heavy resource wrapper and locked interpreter. Run `make.py baseline bake package build,scoped,candidate verify` for the comparison, export, builds and offline checks.

Full ROM SHA-256 is `fef4bb9cfe08996531093dfa28e9386163cf9e5a5854518ac3edf472a8781c07`.
