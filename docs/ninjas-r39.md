# R39 · Scorpion and Sub-Zero

[Play R39](../Playtest/EXTRA29-20261219R39-NINJAS-SRAM96.z64) · [Watch the comparison](../artifacts/n39/view/final/comparison.gif) · [Inspect all revised actions](../artifacts/n39/view/final/full.html) · [Repair plan](ninja-stance-walk-plan.md)

Choose **Scorpion 0x64** and **Sub-Zero 0x67**. On EverDrive-64 PRO select **SRAM96** and **Start Game / STD**. The save layout matches R38. Keep pre-R38 saves separate.

## First match

Stand together on the flat middle of Dream Land without touching either stick. Scorpion should lean into a longer lead hand. Sub-Zero should hold a shorter, higher guard with his weight between his feet. Walk toward each other, speed up, pass, turn and stop. Try both directions. Watch the supporting knee, the boot coming through and the first beat after stopping. Then dash, land, jab, use a high forward tilt and return to guard. Check the other side after a respawn.

## Why the old walk broke

The [original MK4 mesh](../artifacts/scorpion/mk4-fit/original/front.png) has a fighting stance. The [fitted profile](../artifacts/scorpion/mk4-fit/fitted-v2/side.png) has nearly straight legs. In the old Scorpion walk the direction of the resting thigh guided the knee. When the line toward the moving ankle passed that direction, the knee could swing inward and bend backward. The [R28 close-up](../artifacts/ninja-stance-r28/right-knee.png) shows the result. Both source sets carried through R38 unchanged.

The new [pose solver](../scripts/ninja_gait_pose.py) guides the knees forward and slightly out toward the toes. It uses the real thigh and shin lengths, lowers the pelvis before either leg locks and uses the boot vertices to place the soles. The hips shift toward the supporting leg as the opposite shoulder comes through. Scorpion checks forward between breaths. Sub-Zero stays taller, with both hands close to his chest. Both use the supplied rig, geometry, materials and textures.

## What changed on screen

| Action | R38 | R39 offline review |
| --- | --- | --- |
| Scorpion fast walk | Right knee behind the hip-to-ankle line for ticks 22–42 | Zero reversed ticks. Both knees also stayed forward at quarter ticks. |
| Scorpion slow and medium walks | The left foot never gave up the lead | Four changes of lead per clip, two full stride cycles at each speed. |
| Sub-Zero idle | Knees almost straight, boots lined up in profile | Bent knees, a staggered stance and clear space between boots. |
| Walking together | No sideways shift at the pelvis | Both shift 38 model units from side to side. The supporting sole stays within one model unit of the reference floor. |
| Acceleration and braking | Scorpion returned to a standing pose during his sprint | The dash joins the run, and the brake settles into guard. A sprint has a brief airborne phase. |

[Ground poses](../artifacts/n39/view/final/comparison.png) · [Reverse view](../artifacts/n39/view/final/reverse.png) · [Dash, run and brake](../artifacts/n39/view/final/dash-side.png) · [Kick recovery](../artifacts/n39/view/final/kicks.png) · [Measurements](../artifacts/n39/take4/measures.json)

## Review coverage

Scorpion has 31 revised clips out of 58. Sub-Zero has 32 out of 61. [The viewer](../artifacts/n39/view/final/full.html) reads the matching R38 and R39 exports and includes 5,968 whole-tick poses across both builds. Drag to rotate. Switch on **Leg guides** and pause the fast walk at tick 32 to see the difference. The timed reel samples every second tick at nominal speed. It omits game-driven travel, input, collision and transitions.

| Group | Verdict and limits |
| --- | --- |
| Guards, walks and running | Acceptable offline in the sampled side and reverse views. The legs briefly overlap during a passing step. At full stride the far hand can be hidden behind the nearer arm. The planted ankle moved less than two world units in each middle support interval at the representative stick speeds. Other stick positions and slopes need live play. |
| Dash, stop, turn, reversal, jump preparation, landing and entrance finish | Dash and brake samples look balanced. Checked the exported guard endpoints and knee paths. Live interruptions, the switch of facing, ledges and respawn remain unreviewed. |
| Ground attacks, specials, taunt, selection and two Scorpion aerial kicks | Reworked the joins and corrected additional inverted kicks. The high kicks now lift the knee into the strike. The neutral air tuck looks crowded from some angles. Other actions in this group have data checks and a viewer, with full artistic review still open. |
| Other 56 clips and inherited actions | Unreviewed for this pass. These include throws, jumps, falls, most aerials, airborne specials and results. Shield, crouch, hit reactions and the full select-to-match sequence still need live review. |

## Playable build and evidence

The [file table comparison](../artifacts/n39/candidate/comparison.json) found exactly 63 changed animation packets and 8,321 unchanged resources. The two individual builds and full roster carry identical revised clips. Reopening the two scenes and repeating the [export](../scripts/ninja_gait_export.py) reproduced the matched packages. The original actions remain in the scenes. Timing, damage, movement attributes, event tables, sounds and R26 body materials carry over.

The [release checks](../artifacts/n39/candidate/qualification.json) cover offline boot, 126 fighters, 81 roster regressions, 12 targeted tests, 23 Bomberman callbacks, translation and four Tag Team load cases. These include two of each ninja and a mixed queue with replacements. The [R38 Castle issue](cu-fall-r38.md) still needs a long hardware match.

[Scorpion’s spear](../artifacts/n39/contact/r39.json) connected on all 16 in-range samples for each of Kirby and Mario. [Sixteen longer hits](../artifacts/n39/contact/r39.travel.json) applied 5 damage once and pulled the target in. The matched checks step game routines with a fixed owner and neutral inputs. They stop before stage collision. Live Project64 and N64 acceptance remain open.

Source checkpoint `codex/ninjas-r39` follows `codex/cu-chulainn-r38`. ROM SHA-256 `9306491d30fb4b7b5df6f332e3ffa7164865cdc3970b87d13e8c89bf238164fd`.
