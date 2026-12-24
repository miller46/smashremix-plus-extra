# Kamek · K9

[Play K9](../artifacts/kamek/K9/KAMEK-K9-SRAM32.z64) · [Compare K6 and K9](../artifacts/kamek/K9/index.html) · [Short reel](../artifacts/kamek/K9/motion.gif) · [Build hashes](../artifacts/kamek/K9/build.json) · [Scene](../extra_characters/Kamek/kamek.blend)

Use a separate **32 KB SRAM** save. This is Remix with one extra fighter, **Kamek 0x4D**. The full roster and its SRAM96 save stay separate.

For a quick comparison, open the viewer and select **Compare with K6**. The buttons above the stage jump to idle, running, broom flight and the spell circle. Drag the timeline to step through them in sync.

Kamek plays like a fussy court magician. He peers over his glasses, points with the whole shoulder, and tries to regain his dignity after a bad landing. Use the long wand to keep someone out. Once they slip past the jewel, try a palm strike, a grab or a burst. Victory can bring a laugh and a bow, a levitation trick or the selection salute. In defeat he gives a grudging little clap.

## First match

| Input | What to try | What the other player can do |
|---|---|---|
| Neutral B | Start centered, then tilt up or down before the wand points forward on frame 14. The triangle, square and ring travel as a single spinning shot. Try a low one from a jump. The old 56-frame timer is now 1,200 frames. A clear shot can cross the stage at its original speed. | Jump a level shot, shield the cast or move in during the follow-through. Aim locks at release. |
| Up B | Hold left or right during the windup to angle the broom. Center goes straight up. Try the ledge and the dismount onto the floor. | Stay clear of the rising wand and challenge the helpless descent. |
| Down B | The rotating circle of shapes and stars follows the wand flourish. Both hitboxes still open on frame 7 and close on frame 12. | Bait the pulse and step back in after it closes. |
| A and grab | Chain the palm into the wand. Try angled forward tilt, the second hit behind down smash, back air, down air, then a grab and both throws. | Try a short fighter, change facing, and check that both players can act after release. |

Try a mirror match in different coat colors, finish a round, then rematch. The hat stays blue. Watch the entrance and name call, test the shot near a platform, and check both result poses. Project64 and hardware playtests are still open.

## Evidence

Jack's K6 playtest flagged a tiptoe stance and asked for a longer cast, broom flight and more magic on Down B. K7 replanted the soles, opened up the heel of the robe and added the glasses adjustment. K8 introduced the broom and ring. The run turn still showed traces of red through the hem. K9 draws in the rear heel during the pivot and refines the crouch, braking and landing poses. Keep K6 for comparison. Avoid K4 because its cast had a return-address fault.

- [Boot prerequisites](../artifacts/kamek/K9/boot.json) and [animation memory](../artifacts/kamek/K9/allocation.json) are offline checks. The model, spell and all 226 animation resources are compared with the build inputs.
- All 116 bytes of the Down B moveset match K6, retaining the original damage, knockback and active frames. The new ring follows the burst and has no extra hitbox.
- [Aim](../artifacts/kamek/K9/cast.json) exercises 28 combinations of stick angle, facing and ground or air. Neutral B keeps the ±12 dead zone and 54 units of horizontal speed per tick. Without a collision, the cleanup timer now allows 64,800 units instead of 3,024. Hits and stage boundaries still apply.
- [Special exits](../artifacts/kamek/K9/exits.json) include early interruption, both burst exits and ten broom launches. Horizontal impulse goes from 0.46 to 0.66 times the stick input, vertical from 86 to 90. Maximal horizontal input is capped at ±80. The ride starts on tick 7 and the helpless request remains on tick 40.
- [Props](../artifacts/kamek/K9/props.json) checks that two actors can choose different displays at once. The empty accessory joint carries a bound straw broom during recovery or a ring of glyphs during the burst. Other statuses clear it, including interruptions. The grip check samples the left hand against the handle from ticks 7–29. [Grab dispatch](../artifacts/kamek/K9/grabs.json) and [presentation](../artifacts/kamek/K9/presentation.json) cover the existing throws, six coats and announcer bytes.

### Motion review

[Source and fitted model](../artifacts/kamek/K9/fit.png) · [Footwork](../artifacts/kamek/K9/Footwork-compare.png) · [Recovery](../artifacts/kamek/K9/Recovery-compare.png) · [Spell circle](../artifacts/kamek/K9/Burst-compare.png)

The viewer plays decoded clips at 60 ticks per second. The reel samples every other tick at nominal speed. Both show motion in place and omit live stage travel, opponents, engine particles, camera changes and collision. The CPU tests use controlled memory and stand-ins for engine services. Full-speed live transitions, feel, rendering on hardware and balance remain open.

| Group | Offline artistic verdict | Check in a match |
|---|---|---|
| [Movement](../artifacts/kamek/K9/Movement.png) · 21 | Acceptable offline. The flatter sole and stagger expose the heel. The glasses push and answering wand flick give the idle a clear beat. | Run both ways and reverse. Watch for sliding during braking. |
| [Magic](../artifacts/kamek/K9/Magic.png) · 8 | Acceptable offline. Kamek grips the handle with his free hand, lifts the wand clear of his face and loses the broom as he flails into the fall. The two-sided burst has a squeeze, a quick open pose and a wrist shake. | Try a ledge catch and interrupt each spell. Confirm both props disappear. |
| [Ground](../artifacts/kamek/K9/Ground.png) · 17 and [air](../artifacts/kamek/K9/Air.png) · 10 | Acceptable offline in the pose samples. The chin and wrist lag behind the swing, then settle toward the idle guard. | Early landings, Z-cancels and the timing of the next input. |
| [Grabs](../artifacts/kamek/K9/Grabs.png) · 4 | Acceptable offline in solo pose samples. The throw finish returns to the new guard. | Victim alignment, hold and escape timing are unreviewed. |
| [Acting](../artifacts/kamek/K9/Acting.png) · 7 | Acceptable offline in pose samples. Two quick snickers break up the taunt salute. | Selection, win and loss in the game camera. |
| Native bank · 159 | Unreviewed artistically. The existing files were checked for integrity. | Hit reactions, ledge and defensive transitions. |

Review covers sampled poses for 67 of 67 custom files. [Floor contact](../artifacts/kamek/K9/soles.json) measures 606 sampled ticks across eleven grounded motions. The [hem comparison](../artifacts/kamek/K9/hem.json) counts frames showing shoe red above a band of robe blue in the side view. The [three-angle check](../artifacts/kamek/K9/angles.json) adds crouch, jumpsquat and landings. The same 516 side-view samples went from 187 flagged frames in K6 to zero in K9. The wider K9 check flagged zero of 676 samples per angle. This screen-space check does not certify every possible camera or intersection.

## Matched source and repeat builds

The named Mario Party DS ZIP was empty. The matching adjacent download contained the intact OBJ, MTL, body texture and glasses texture. Its SHA-256 was `f82274a729630aa3bd0b12cdae99dd4d67ec2bd15ff300ed93a45ad7237996c5`. The base fighter has 1,057 triangles before the two optional displays. Both textures are packed and both text files are embedded in the [scene](../extra_characters/Kamek/kamek.blend). The model uses rigid pieces and shoulder fills, a Captain-compatible joint layout and the project's native shield and compatibility converters. The [bindings](../extra_characters/Kamek/animation_sources.json) name each clip. The broom and circle meshes are defined in [magic.py](../scripts/kamek/magic.py), stored in the scene and emitted as two accessory display lists. The 68th action supplies the hold keyframes in KamekGrabs.asm. The chime is an edited generated sound effect. The announcer call was spliced from the local Lucas, Falco, Metal Mario Brothers and Sonic samples. Generic voice reactions and the inherited chant are muted.

For a new scoped build of the checked-in package, use an unused version from the repository root.

```powershell
.\scripts\build-kamek.ps1 -Version K10 -Refresh
```

The wrapper serializes the private append, assembly and checks using the locked environment. The input ROM stays local. Add `-Preview` when the local model and spell reports are present. [Build script](../scripts/kamek/build.py) · [Verification](../scripts/kamek/check.py)

For edits, preserve a copy of the scene first. The authoring scripts regenerate it. Run each step under a single heavy-resource lease. Use Blender 5.2 in background mode for `unpack.py` if the source folder is missing and for `scene.py` to regenerate and reopen the rig. The full authoring order under [scripts/kamek](../scripts/kamek/) is `body.py`, `compat.py`, `scene.py`, `name.py`, `package.py`, then a new scoped build. The converters use the Dr. Mundo native reference profile, control-track timings and the local classic-11.11 inherited-bank-v1 inventory. Preserve the checked-in glyph WAV when the local source effect is absent. Keep the matched model, bindings, assembly and animations together.
