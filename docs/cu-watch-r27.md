# Cú Chulainn · R27

[Play R27](../Playtest/EXTRA29-20261217R27-CU-WATCH-SRAM96.z64) · [Game speed](../artifacts/cu-r27/review/R27-Watch.gif) · [Half speed](../artifacts/cu-r27/review/R27-Slow.gif) · [Compare with R26](../artifacts/cu-r27/review/R27-Comparison.png)

Pick **Cú Chulainn 0x54**. Keep a separate save for R27. Its SRAM layout tag changed from `35120a44a279a3cb` to `b91e9369c5d41a13`. On EverDrive-64 PRO, choose **SRAM96** and **Start Game / STD**.

## What to try

The first thing to watch is where Cú looks. He sees something before the rest of him reacts. Picking him brings out his pride. When he taunts, he wants the other fighter to come closer.

| Moment | Performance | Check in a match |
| --- | --- | --- |
| Idle and select hover | Two breaths over 3.6 seconds. He shifts his weight, sights the opponent, raises the spear and brings the shield up as the point comes down. | Let two cycles run, then turn, jab or raise the shield in the middle of a breath. Check the footing on a slope. |
| Confirm selection | He sinks behind the shield, opens his chest and raises the spear in salute. He looks back down as it settles. The last pose holds after frame 56. | Confirm at different moments during hover. Check the spear against the preview window and the transition into the salute. |
| Taunt | He knocks the shaft against the rim at frames 10 and 20, draws his shoulder back, then points at his rival and dips his chin. His guard is back by frame 58. | Face both directions. Listen for the light and heavy knocks. Check how the point reads next to a real opponent and try guarding as the taunt ends. |

## Motion review

The first side view hid a gap between the shaft and the shield. Bringing the shield across the chest closed it. Lowering the left wrist as the point extends also stopped a sudden shield flip. The two knocks read more clearly from the weapon side. From the other side, the shield hides part of the hand and the recoil carries the rhythm. The salute leaves his face clear and keeps the spear outside the line of the head.

The previews reconstruct the model and animations from the ROM. They use fixed cameras without the stage, menu crop, audio, particles or a second actor. The comparison uses the same scale for both revisions. Inherited R26 poses show body motion without hand swaps. This pass covers idle, hover, confirmation and taunt. Walking, running, jumps, grabs, throws, entrances, results, reactions and attack choreography remain outside this artistic review. Live timing, sound balance, selection framing and the transition from an arbitrary hover frame still need a controller check.

## Offline evidence

- [Scene replay](../artifacts/cu-r27/replay.json) reopened the saved Blender file and reproduced all three new animations byte for byte. All start in the original guard. The idle loops exactly. The left forearm returns through an equivalent rotation at the end of the taunt. Rounding shifts the surface by at most 0.076 pixels at preview scale. The largest boot displacement across the three moves was 1.27 model units.
- [Animation and event checks](../artifacts/cu-r27/candidate/watch.json) ran the compiled player on 25 body nodes through a full hover loop, the selection hold and the taunt. The menu stayed silent. Taunt requested two sounds, created no attack and requested idle at frame 60. Guard and grab eligibility opened at the original frame. The fixture supplies file lookup, status construction and audio output.
- [Full roster](../artifacts/cu-r27/candidate/qualification.json) passed the boot audit, allocation checks for 126 fighters, 81 regressions and 23 Bomberman callback tests. All 38 existing Cú clips outside idle, ground and aerial attack commands, both R26 ninja models and 2723 named animations for other fighters matched R26.
- [Aerials](../artifacts/cu-r27/candidate/aerial.json) passed 250 contact or miss cases and 25 landing cases. [Specials](../artifacts/cu-r27/candidate/specials.json) passed 14 checks and [Neutral B](../artifacts/cu-r27/candidate/contact.json) passed 184 contact cases. A separate table check confirmed charge frames 8, 7 and 7 after moving the taunt events into their own include.

## Source

The release branch `codex/cu-chulainn-r27` extends R26 `abb7f600`. The scene, model and bindings are under `extra_characters/CuChulainn`. The animation sources live in `scripts/cu_chulainn/ulster_watch.py` and `ulster_watch_data.py`. The recipes in `scripts/cu_chulainn/r27` use the local R26 workspace and the R23 and R25 reference captures. Use the shared heavy resource wrapper from the repository root with a fresh R27 artifact directory. Run `stage.py`, `build.py scoped candidate`, then `verify.py`. For new choreography, run `bake.py` and `package.py` between staging and assembly.

ROM SHA-256 `e4e292df1665c1e81ab413f25fcbaa1066f3cd796d89c8d49ac3598495b38911`
