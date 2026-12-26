# Zangief · Red Cyclone

[Play Z10b](../artifacts/zangief/cyclone/Z10b/ZANGIEF-Z10b-SRAM32.z64) · [Watch both fighters](../artifacts/zangief/cyclone/Z10b/Ringside.html) · [All 66 solo clips](../artifacts/zangief/cyclone/Z10b/Zangief.html) · [SNES references](zangief-plan.md)

**December 24 · Scoped fighter 0x4D · 8 MB RDRAM · fresh SRAM32.** Keep this ROM and save separate from the [daily roster](../Playtest/README.md).

## December 25 playtest changes

[Compare all five moves](../artifacts/zangief/cyclone/Z10b/Playtest.html) · [Slow motion](../artifacts/zangief/cyclone/Z10b/playtest.gif) · [Compare with Z09a](../artifacts/zangief/cyclone/Z10b/changes.png) · [Check the angles](../artifacts/zangief/cyclone/Z10b/deep.png)

Jack reported that Z09a's ground lariat felt stationary, the dropkick needed both legs together and an unsuccessful piledriver looked ambiguous. The second sweep and the neutral-air splash also needed a clearer silhouette.

| Input | What changed | Controller check |
| --- | --- | --- |
| Down B | During the grounded spin, the stick sets travel along the floor. Normal traction applies before and after. Air drift and the projectile window are unchanged. | Steer left and right while facing both ways. Try half stick, reverse, release and check the stop near an edge. |
| Forward air | His knees and boots come together during the side-on kick. | Look at both heels during the hit and the tuck afterward. |
| Neutral B | He opens his arms and scoops high and low. On a miss, he closes the grip, lifts empty hands and gives a short effort sound. An actual catch keeps its heave. | Compare a close grab, a miss just outside reach and an airborne attempt. Check the transition into a successful lift on both controllers. |
| Down smash | He pulls the first boot under him and turns his hips through the crouch before kicking to the other side. | Stand just behind his heel and check the second hit on ticks 24–27. |
| Neutral air | A two-arm flying clothesline opens from a tucked guard. The forearms and hands carry the hit on either side. He lands in a wide crouch. | Jump between players and check both sides. Confirm the 11% hit stays single. |

The [compiled steering check](../artifacts/zangief/cyclone/Z10b/steering.json) exercises both facing directions, a flat floor and a slope. At material index 0 in the flat-floor fixture, Z09a lost all half-stick velocity to traction and left just 2.8 units per tick at full stick. The new drive supplies 7.5 and 15 respectively. Full input covers 360 model units during the 24 active ticks. The preview adds the measured horizontal velocity to the pose. Stage contacts, pushback and live input still need a match.

The [packed measurements](../artifacts/zangief/cyclone/Z10b/playtest-checks.json) compare both sets of poses. The largest projected boot gap during ticks 9–20 is 1.12 model units. The upright clothesline keeps his face visible and the second low kick now follows his gaze. The side view still hides part of one palm when the empty grip closes. Review covered the six changed clips and the lariat drive. Other motion families retain the earlier review coverage.

## Watch the grip

In Ringside, pause on a frame and switch between Z10b and Z08b. Use the arrow keys to step or drag the camera around the pair. The side and three-quarter views make different problems visible. [Four-move loop](../artifacts/zangief/cyclone/Z10b/ringside.gif) · [Same-camera comparison](../artifacts/zangief/cyclone/Z10b/compare.png) · [Depth check](../artifacts/zangief/cyclone/Z10b/grip-angle.png) · [Recovery poses](../artifacts/zangief/cyclone/Z10b/release.png)

| Replay | What to watch |
| --- | --- |
| [Neutral B](../artifacts/zangief/cyclone/Z10b/SPD_HOLD.gif) | Z08b turned the opponent feet-first on the way down. Now he gathers them upright, turns them over during the jump and tucks them between his boots. The seated pose carries into recovery. |
| [Forward throw](../artifacts/zangief/cyclone/Z10b/THROW_F.gif) | The opponent loads horizontally over the shoulder before Zangief drives up and follows through. |
| [Back throw](../artifacts/zangief/cyclone/Z10b/THROW_B.gif) | The previous grip kept the partner upright through the bridge. Their boots now travel over the waist lock as their head comes down. He braces with his hands before springing back up. |
| [Forward air](../artifacts/zangief/cyclone/Z10b/FAIR.gif) | The whole body turns onto its side, both boots stay together and straighten to the right and the low hand reaches for the landing. [Four angles](../artifacts/zangief/cyclone/Z10b/kick.png) |

The teal training partner uses the local Base Human Tall mesh at scale 1.0 with CapturePulled and Thrown2 poses from the scoped image. The preview feeds the packed joints to the compiled victim physics callback. It advances one partner pose per owner tick and estimates the jump using the fighter’s gravity, fall speed and lift and drop impulses. It stops at release. The live victim clock, stage collision and flight after release remain open. Larger heads and costumes can overlap at contact.

## First two-player match

On Dream Land, walk up to Mario. Let the stick return to center, then tap **B**. Check the first instant the grip closes, the full turn and the seated impact. Expect 22% once, on landing. Both players should be able to jump, turn around and grab again. Repeat against shield, an early jump, just outside reach, then with the players facing the other way. Keep the earlier crash report open until the first capture and repeated release have been checked live.

Next, have Mario throw a fireball from each side. Press **Down B** and steer through it, then try a low kick, a grab and a second fireball as the arms come down. Test Forward Air on the way up and just before landing. Finally recover from below each ledge. Try a mirror match and swap costumes before restarting.

## How to play him

He walks low with his hands out. The short jab gives him time to step into a grip. The red boots cover the retreat. A player who jumps over a grab has to come back down past his forearm, high kick or headbutt.

| Input | What to look for |
| --- | --- |
| Neutral B | Spinning Piledriver. Close grounded catch on ticks 6–9. A late airborne input can start the ground catch if he lands within six ticks. |
| Down B | Double Lariat. Two turns on the ground, one in the air. A shared hit group deals 14% on the ground or 11% in the air. The projectile check applies on ticks 8–31 or 8–21 respectively. It leaves item collisions, low attacks and grabs alone. |
| Up B | Rising headbutt with both arms up, then special fall. This uses the strike option from the brief. It does not catch or carry a second player. |
| Grab, forward or back | A 10% high shoulder toss releases on tick 16. The 13% German suplex releases on tick 18 at the bridge. |
| A, A | Left check into a right straight. No infinite jab. |
| Tilts | Three heights of standing boot, rising forearm and the low right heel with the other arm arched back. |
| Smash attacks | Aimed heavy straight, high roundhouse and a two-sided sweep. Dash attack is a running clothesline. |
| Air attacks | Neutral flying clothesline, forward two-boot dropkick, back elbow, up headbutt and a knee drop with a brief spike. Each has its own landing. |
| Selection and results | Double biceps on confirmation, a chest slap and “Come on!” challenge, two wins and grudging applause after a loss. |

## What changed during review

| Checkpoint | What the review found |
| --- | --- |
| [Z01](../artifacts/zangief/cyclone/Z01/1.png) | The old upright idle barely suggested a wrestler. The refit widens the upper body and the new low stance puts open hands in front. The piledriver gathers the knees before the turn. |
| [Z03](../artifacts/zangief/cyclone/Z03/2.png) | The throw silhouettes separate clearly. A stick test exposed the ground spin reading the buttons byte. Z05 corrects that field. |
| [Z05](../artifacts/zangief/cyclone/Z05/5.png) | The standing kick reads well at match size. The down tilt hid his face and the rear sweep put a palm under the floor. |
| [Z07](../artifacts/zangief/cyclone/Z07/6.png) | The splash and dropkick are distinct. The dropkick needed a flatter boot line, and three landings needed less reach into the floor. |
| [Z08b](../artifacts/zangief/cyclone/Z08b/6.png) | The arched arm clears his face and the two boots drive forward together. His palms still look open on straight punches. Ordinary falls before and after the double jump look similar. Special fall has a much clearer exhausted pose. |
| [Z09a](../artifacts/zangief/cyclone/Z09a/pairs.png) | The two finishes read as a head-down slam and an arched suplex. The partner stays close through the turn. Both heels read separately in profile. The grip still obscures part of the face at the closest overlap. In the kick his chin tucks against his chest, so the side view mostly shows the mohawk. |

Z09a review focused on the carries, release poses, kick and landing. That earlier pass changed 24 clips and kept all move timings. The solver now eases abrupt changes in knee and elbow direction while preserving boot and hand targets. The low kick and sweep clear the earlier fingertip clipping. The [ground attacks](../artifacts/zangief/cyclone/Z09a/5.png), [aerials](../artifacts/zangief/cyclone/Z09a/6.png), [specials](../artifacts/zangief/cyclone/Z09a/3.png) and [presentation](../artifacts/zangief/cyclone/Z09a/7.png) have sampled pose boards. Continuous review of all 66 actions, inherited reactions and transitions in a match remains open.

## Evidence and limits

The final ROM is `a308b2aaac6ffdea88eba06330fc44be8966b648be65872c678d5fe6c6bc880a`. The offline checks passed for 78 action and menu bindings, 17 special-move tests and a 12,256-byte animation allocation. The hold keeps its required helper joint enabled. Only the two ordinary throws key rotation on the hidden carry joint. The piledriver follows the right hand.

- The [motion check](../artifacts/zangief/cyclone/Z10b/motion-review.json) covers 3,042 ticks across 66 clips. The grab pull joins both throws exactly. The piledriver’s hold-to-recovery gap dropped from 23.59 to 0.26 model units. Fast punches still have a sharp snap, particularly the upward forward smash.
- [Measurements](../artifacts/zangief/cyclone/Z10b/pair-checks.json) cover the full active dropkick from tick 9 through 20 and the sample partner’s floor clearance. The shoulder and hip axes stay within 0.03° and 0.22° of vertical. In the flat-floor preview a shoe brushes about 1.5 units below the floor during the back-throw dip. The head clears the floor at both releases.
- The compiled special tests cover the initial capture, single landed release, early contact, timeout, interruption, orphan cleanup, late Neutral B, stick direction and the weapon collision branch including the Franklin Badge path. They substitute certain engine services, including world matrices, stage contact and audiovisual output.
- [Four grab exits](../artifacts/zangief/cyclone/Z10b/hold.json) and [repeat grabs](../artifacts/zangief/cyclone/Z10b/releases.json) cover both directions. [24 attachment checks](../artifacts/zangief/cyclone/Z10b/attachments.json) cover pull, forward throw, back throw and piledriver on both sides at 0.70, 1.08 and 1.41 scale. The pull keeps its native floor rule. The other actions track the grip in three dimensions.
- Defense, damage, tumble, get-ups, ledges, items, KO and rebirth keep native behavior. [Inherited resource inventory](../artifacts/zangief/cyclone/Z10b/inherited.json). Costume slots are inherited. Distinct recolors, damage transitions, player overlap, slopes, ledges, Z-cancels, hit feel, the live select screen and results still need a controller check.
- Six original Sound cues cover effort, lift, roar, hurt, laugh and challenge. Sound blocked the requested spoken name. The selection call uses his laugh. No music was added.
- **Project64 and N64 results are pending.** No full-roster qualification is implied by this scoped pass.

## Continue from the matched package

[Source and exports](../extra_characters/_ZangiefCyclone/Zangief/) · [Package checksums](../extra_characters/_ZangiefCyclone/package.json) · [Authoring scripts](../scripts/zangief/cyclone/) · [Source lock](../scripts/zangief/source-lock.json)

This lane leaves the earlier 17-action package at `extra_characters/Zangief` untouched. The supplied CadNav 22670 OBJ and BMPs are the starting material. The original game and ripper remain unverified. The native fit uses 3,526 triangles. Compare the [source](../artifacts/zangief/cyclone/source.png) and [packed fit](../artifacts/zangief/cyclone/fit1.png). The private build stages exactly one Zangief and uses the canonical InputDelay source.

To compile the saved set again, use a fresh suffix each time in the locked checkout.

```powershell
.\.venv\Scripts\python.exe scripts/heavy_resource.py --timeout 1800 --task "Zangief scoped replay" -- .\.venv\Scripts\python.exe scripts/zangief/cyclone/replay.py Z10replay1
```

For a new motion pass, retain the matched scene and animation sources together. The authoring lane uses `bootstrap.py` for the original local inputs and `pass.py` for each version under the same lease. The sequence here was Z01, Z03, Z05, Z07, Z08, Z08b, Z09a and Z10b. Each combined build carried the intervening work groups. The next request is to compare the first catch and return of control on both controllers, then fix the first genuine mismatch before changing balance.
