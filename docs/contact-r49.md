# R49 contact playtest · December 25

[Play the full roster](../Playtest/EXTRA34-20261225R49-CONTACT-SRAM96.z64) · [Qualification receipt](../artifacts/contact-r49/final/candidate/qualification.json) · [Project64 profile](../artifacts/contact-r49/final/candidate/Project64.rdb)

All 24 offline qualification groups and five four-player scenarios passed on the published file. The landing replay passed after resolving the R49 callback addresses. The first run's failed address check remains in the [suite log](../artifacts/contact-r49/suite.log). See the [replay](../artifacts/contact-r49/final/candidate/landing.json) and [final publication log](../artifacts/contact-r49/publish.log).

SHA-256 `9eb6ae685820afe2c5d6c90de5983149581cbf5e9e1f9602243e784fd02cdcc3`

R49 builds on [R48](../artifacts/landing-r48/candidate/qualification.json). It keeps the 34 extra slots, 131 fighter IDs and banked SRAM96 layout. All five changes use the matched R48 packages. The individual Rodman, Mises, Blitz and other standalone experiments stay separate.

## What to try

Start with a fresh boot, 8 MB RDRAM and a separate save. Keep R48 and its states separate. Try these in VS on Dream Land with items off.

1. Pick Boris (bonus 14) against Kirby. Grab, pause in the hold, throw forward, then grab again and throw behind. Swap sides. Check that the victim launches toward the stick, the hands line up during the hold, both players can jump afterward and a missed grab returns to neutral. Interrupt a hold with a third player if available.
2. Put Kirby at Boris’s toes. Use up tilt and uncharged up smash. Jump over Boris and repeat. Look for a single hit on the rise and the high finish. Try a shield, a crouch and one step out of range.
3. Stand next to Mario as Sub-Zero (36) and Dr. Mundo (19). Tap A once and check for 3% and 5% respectively on a fresh stock. Switch to Kirby against Scorpion (32) and Skellington (33). Both openers should do 3%. Swap sides, then try the follow-up punches and a full jab chain.
4. Check both ninjas’ grabs, the inside of their kicks, the two sides of down smash, Mundo's cleaver at close range, and Boris’s keyboard during recovery. Finish the match and rematch.

## Repairs

Boris’s 26-track grab clips already carried a final attachment track. His four grab, pull and throw bindings now request that joint. The native hold uses the terminal pull pose. When the next action has already removed the optional joint, the exit hook leaves it alone. If the next action retained it, the exit hook restores the normal item position. The native release latch controls the victim's damage-facing direction, which is opposite the launch. The first catch-only test revealed reversed launches and a second crash during cleanup. R49 uses latch 1 for forward and 2 for back.

The arm and leg adjustments rotate existing local keys through the fighter's shoulder, torso or hip. Timing, root motion, link tables, first and final poses, model files, script windows, damage and knockback tuning stay in place. Boris's low strike center travels up with the hand. The two ninjas have contact along the inside of extended kicks, plus the rising elbows, uppercuts, grabs and selected aerials. Sub-Zero’s slide has coverage along the leg. Mundo’s jab swings inward, with close coverage on the cleaver and rear sweep. Skellington's jab chain, dash, up tilt and selected kick hitboxes change. Three simultaneous keyboard hitboxes now use separate engine slots.

## Results from R49

The [four-player Dream Land tests](../artifacts/contact-r49/final/candidate) use R49's assembled code and native match updates. They start attacks through the game routines. The tests feed throw directions and jump buttons through the input buffer. Graphics, sound output, a physical controller, Project64 and N64 play are outside these tests.

| Test | Observed result |
| --- | --- |
| [Boris grab, hold and throws](../artifacts/contact-r49/final/candidate/scene-throws.json) | Forward launched Kirby right for 9%. Back launched Jigglypuff left for 11%. Both Boris players returned to idle. All four players accepted jump inputs. |
| [Boris upward attacks](../artifacts/contact-r49/final/candidate/scene-up.json) | Standing Kirby took 11% from up tilt and 18% from up smash. |
| [Sub-Zero and Scorpion](../artifacts/contact-r49/final/candidate/scene-jab1.json) | The first jab did 3% to Mario and 3% to Kirby respectively. |
| [Mundo and Skellington](../artifacts/contact-r49/final/candidate/scene-jab2.json) | The first jab did 5% to Mario and 3% to Kirby respectively. |
| [Ninja catches](../artifacts/contact-r49/final/candidate/scene-catch.json) | Sub-Zero caught Mario and Scorpion caught Kirby. Both entered a linked hold. |

The first diagnostic build exposed a second Boris fault on return to idle and the reversed throw. The initial R49 run handled those transitions but its script waited for simultaneous recovery. Puff grabbed the ledge while Kirby was down. The repeat moved Kirby's pair closer to the edge and sent jump inputs independently as each pair became actionable. The R49 ROM stayed byte-identical.

## Evidence and limits

Across 147 compiled action entries, the scan found changed geometry on 102 entries. This includes aliases for shared attacks. The two unused intermediate forward smash angles for Boris and Skellington have no motion descriptor and were excluded. For the first two punches, dash attack, three standard tilts and three standard smashes against Mario and Kirby, 60 of 90 pairings had no overlap on R48. All 90 had overlap on R49. Both sides of all five down smashes reached these two targets in the geometric check.

The [contact spreadsheet](../artifacts/contact-r49/final/candidate/contact.csv) compares compiled hit volumes between builds. A positive gap means the sampled spheres stayed apart. A negative value means they overlapped. The [six detailed comparisons](../artifacts/contact-r49/final/candidate/comparison.json) include three idle poses per target, at the sum of the two fighters' push radii. The side views use the same camera scale. Depth can make a projected intersection miss in the game.

[Opening attacks](../artifacts/contact-r49/final/poses-1.png) · [Follow-ups and grabs](../artifacts/contact-r49/final/poses-2.png) · [Rising attacks](../artifacts/contact-r49/final/poses-3.png) · [Additional poses](../artifacts/contact-r49/final/poses-4.png)

Each reported strike reached at least one of three sampled idle poses on all 128 targets. Seven of the 2,304 strike and idle-pose pairings still had positive gaps. These were two poses each of Giant Donkey Kong against Sub-Zero, Scorpion and Skellington, plus one of Giant Bowser against Skellington. I kept the ordinary jab range instead of extending those gloves for giant-only spacing. The remaining positive gaps on Kirby were Boris's upward-angled forward tilt and forward smash, Skellington’s two elevated forward tilts and Mundo’s inherited slow ledge attack. Skellington’s elevated tilts also missed Mario in this placement. Preserve a high angle’s tradeoff against short targets. Mundo's small ledge gap needs a moving ledge test. The local check omits the climb onto the stage.

The 22 edited clips were reviewed in matching side-view samples. The elbow rises and Boris’s uppercuts now pass up through the opponent. Skellington’s jab chain reads more clearly at body height. Boris’s ledge strike has little visible extension, and the keyboard and cleaver coverage could feel generous. Full-speed acting, interruption timing and the two-player grip still need hands-on review.

Air and recovery checks scan relative opponent heights and distances in the attack direction. They use idle hurt spheres as a geometric reference. They do not simulate flight paths. The sweep covers melee command windows, including active special contacts. Detached projectile paths, item attacks, shields, moving opponents and every possible combination of spacing, facing and DI are outside that sweep. Throws are tested through the game rather than scored as a standing strike. Pose strips support a provisional visual judgment. Check actual match timing, depth, grip alignment, transitions and animation feel on the controller.

## Reproduction

Use the retained R48 workspace and its receipt. Run each command through `scripts/heavy_resource.py` with the locked Python environment. Supply an unused directory name in place of `final` for a fresh build. The job stages immutable inputs, creates new files for every changed source and cached animation, assembles with the normal builder, and updates the checksum. The source overlay is in [contact.py](../scripts/contact_r49/contact.py) and [pose.py](../scripts/contact_r49/pose.py). Reapply it after an upstream export of these same matched fighters. Later standalone sources would need their own contact check before integration.

```text
scripts/contact_r49/build.py final build
scripts/contact_r49/build.py final suite
scripts/contact_r49/publish.py final
```

The suite checks each release gate in a separate process, including the inherited R48 landing and sprite checks. R49 moved the Sub-Zero special routines by 0x60C. The landing replay first verifies the fault on the unmodified R46 and R47 snapshots and the fix on R48. It checks the R49 action table and the machine instructions that install cleanup, then relocates only those two callback addresses in a temporary copy of the R47 fixture. The ground contact and no-contact outcomes must match R48 on every port. It keeps the new package files and their original scenes, profiles, manifests and bindings in `artifacts/contact-r49/final/matched`. Publication checks the receipts, source inventories and compiled payloads before copying the verified ROM. It refuses to overwrite a playtest ROM.
