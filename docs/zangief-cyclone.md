# Zangief · Red Cyclone

[Play Z08b](../artifacts/zangief/cyclone/Z08b/ZANGIEF-Z08b-SRAM32.z64) · [Watch the reel](../artifacts/zangief/cyclone/Z08b/gallery.gif) · [Scrub all 66 clips](../artifacts/zangief/cyclone/Z08b/Zangief.html) · [Original brief and SNES references](zangief-plan.md)

**December 24 · Scoped fighter 0x4D · 8 MB RDRAM · fresh SRAM32.** Keep this ROM and save separate from the [daily roster](../Playtest/README.md). The preview plays the packed body alone. Its version selector compares the old and new guard and piledriver at the same scale.

## First two-player match

On Dream Land, walk up to Mario. Let the stick return to center, then tap **B**. Check the first instant the grip closes, the full turn and the seated impact. Expect 22% once, on landing. Both players should be able to jump, turn around and grab again. Repeat against shield, an early jump, just outside reach, then with the players facing the other way. The earlier report of a crash makes this the first live check.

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
| Air attacks | Neutral splash, forward two-boot dropkick, back elbow, up headbutt and a knee drop with a brief spike. Each has its own landing. |
| Selection and results | Double biceps on confirmation, a chest slap and “Come on!” challenge, two wins and grudging applause after a loss. |

## What changed during review

| Checkpoint | What the review found |
| --- | --- |
| [Z01](../artifacts/zangief/cyclone/Z01/1.png) | The old upright idle barely suggested a wrestler. The refit widens the upper body and the new low stance puts open hands in front. The piledriver gathers the knees before the turn. |
| [Z03](../artifacts/zangief/cyclone/Z03/2.png) | The throw silhouettes separate clearly. A stick test exposed the ground spin reading the buttons byte. Z05 corrects that field. |
| [Z05](../artifacts/zangief/cyclone/Z05/5.png) | The standing kick reads well at match size. The down tilt hid his face and the rear sweep put a palm under the floor. |
| [Z07](../artifacts/zangief/cyclone/Z07/6.png) | The splash and dropkick are distinct. The dropkick needed a flatter boot line, and three landings needed less reach into the floor. |
| [Z08b](../artifacts/zangief/cyclone/Z08b/6.png) | The arched arm clears his face and the two boots drive forward together. His palms still look open on straight punches. Ordinary falls before and after the double jump look similar. Special fall has a much clearer exhausted pose. |

The fitted fingertips cross the nominal floor by up to eight model units on Down Tilt and five on Down Smash. Check the planted hand against the floor at match scale. Compare [Z05](../artifacts/zangief/cyclone/Z05/5.png) and [Z08b](../artifacts/zangief/cyclone/Z08b/5.png) from the same side.

The frame review covered [movement](../artifacts/zangief/cyclone/Z08b/0.png), [piledriver](../artifacts/zangief/cyclone/Z08b/1.png), [throws](../artifacts/zangief/cyclone/Z08b/2.png), [specials](../artifacts/zangief/cyclone/Z08b/3.png), [jumps and falls](../artifacts/zangief/cyclone/Z08b/4.png), [ground contact](../artifacts/zangief/cyclone/Z08b/5.png), [aerials](../artifacts/zangief/cyclone/Z08b/6.png) and [presentation](../artifacts/zangief/cyclone/Z08b/7.png). These are sampled frames. The browser blocked local-file playback, so continuous match-speed review of every transition remains open.

## Evidence and limits

The final ROM is `089e456ec4bc2a8c5d9f80bca3bb4e8dfc962a64f3120469d5981ed8246c1474`. The offline checks passed for 78 action and menu bindings, 16 special-move tests and a 12,256-byte animation allocation. The hold keeps its required helper joint enabled.

- The [motion check](../artifacts/zangief/cyclone/Z08b/motion-review.json) covered 3,042 ticks across 66 clips. All 11 looping motions return to their starting joint positions. The grab pull joins both throws exactly. The biggest change among the 12 sampled joins was 23.59 model units from the piledriver hold into recovery. Watch the wrist as the opponent releases.
- The [15 inherited body samples](../artifacts/zangief/cyclone/Z08b/common.png) show the guard opening and closing, both rolls, two damage responses, a get-up, a tech, ledge actions and three item poses. They retain a more upright guard and lighter stride than the new walk. The directional shield pose, items themselves, stage travel, KO and rebirth were outside that preview.
- The [build record](../artifacts/zangief/cyclone/Z08b/build.json) identifies the ROM and symbol file. [Boot image](../artifacts/zangief/cyclone/Z08b/boot.json), [action bindings](../artifacts/zangief/cyclone/Z08b/routes.json), [motion allocation](../artifacts/zangief/cyclone/Z08b/heap.json) and [strike commands](../artifacts/zangief/cyclone/Z08b/contacts.json) come from the assembled ROM.
- The compiled special tests cover the initial capture, single landed release, early contact, timeout, interruption, orphan cleanup, late Neutral B, stick direction and the weapon collision branch including the Franklin Badge path. They substitute certain engine services, including world matrices, stage contact and audiovisual output.
- [Four grab exits](../artifacts/zangief/cyclone/Z08b/hold.json) and [repeat-grab cases](../artifacts/zangief/cyclone/Z08b/releases.json) exercise both directions. [Eighteen attachment checks](../artifacts/zangief/cyclone/Z08b/attachments.json) compare the moving wrist with a fixture point during grab pull and the two throws at scales 0.70, 1.08 and 1.41. A fixture point cannot show the opponent's whole pose.
- Defense, damage, tumble, get-ups, ledges, items, KO and rebirth keep native behavior. [Inherited resource inventory](../artifacts/zangief/cyclone/Z08b/inherited.json). Costume slots are inherited. Distinct recolors, damage transitions, player overlap, slopes, ledges, Z-cancels, hit feel, the live select screen and results still need a controller check.
- Six original Sound cues cover effort, lift, roar, hurt, laugh and challenge. Sound blocked the requested spoken name. The selection call uses his laugh. No music was added.
- **Project64 and N64 results are pending.** No full-roster qualification is implied by this scoped pass.

## Continue from the matched package

[Source and exports](../extra_characters/_ZangiefCyclone/Zangief/) · [Package checksums](../extra_characters/_ZangiefCyclone/package.json) · [Authoring scripts](../scripts/zangief/cyclone/) · [Source lock](../scripts/zangief/source-lock.json)

This lane leaves the earlier 17-action package at `extra_characters/Zangief` untouched. The supplied CadNav 22670 OBJ and BMPs are the starting material. The original game and ripper remain unverified. The native fit uses 3,526 triangles. Compare the [source](../artifacts/zangief/cyclone/source.png) and [packed fit](../artifacts/zangief/cyclone/fit1.png). The private build stages exactly one Zangief and uses the canonical InputDelay source.

To compile the saved set again, use a fresh suffix each time in the locked checkout.

```powershell
.\.venv\Scripts\python.exe scripts/heavy_resource.py --timeout 1800 --task "Zangief scoped replay" -- .\.venv\Scripts\python.exe scripts/zangief/cyclone/replay.py Z08replay1
```

For a new motion pass, retain the matched scene and animation sources together. The authoring lane uses `bootstrap.py` for the original local inputs and `pass.py` for each version under the same lease. The sequence here was Z01, Z03, Z05, Z07, Z08 and Z08b. Each combined build carried the intervening work groups. The next request is to compare the first catch and return of control on both controllers, then fix the first genuine mismatch before changing balance.
