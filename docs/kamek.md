# Kamek · K6

[Play the scoped ROM](../artifacts/kamek/K6/KAMEK-K6-SRAM32.z64) · [Move viewer](../artifacts/kamek/K6/index.html) · [Build and input hashes](../artifacts/kamek/K6/build.json) · [Scene](../extra_characters/Kamek/kamek.blend)

Use a separate **32 KB SRAM** save. This is Remix with one extra fighter, **Kamek 0x4D**. The full roster and its SRAM96 save stay separate.

Kamek plays like a fussy court magician. He peers over his glasses, points with the whole shoulder, and tries to regain his dignity after a bad landing. Use the long wand to keep someone out. Once they slip past the jewel, try a palm strike, a grab or a burst. Victory can bring a laugh and a bow, a levitation trick or the selection salute. In defeat he gives a grudging little clap.

## First match

| Input | What to try | What the other player can do |
|---|---|---|
| Neutral B | Start centered, then tilt up or down before the wand points forward on frame 14. The triangle, square and ring travel as a single spinning shot. Try a low one from a jump. | Jump a level shot, shield the cast or move in during the follow-through. Aim locks at release. |
| Up B | Hold left or right to angle the wand vault. Center gives the straight climb. Try the ledge and the stage floor. | Stay clear of the rising wand and challenge the helpless descent. |
| Down B | Cast at close range. The two sides of the burst open on frame 7 and last five ticks. | Bait the pulse and step back in after it closes. |
| A and grab | Chain the palm into the wand. Try angled forward tilt, the second hit behind down smash, back air, down air, then a grab and both throws. | Try a short fighter, change facing, and check that both players can act after release. |

Try a mirror match in different coat colors, finish a round, then rematch. The hat stays blue. Watch the entrance and name call, test the shot near a platform, and check both result poses. Project64 and hardware playtests are still open.

## Evidence

K1b established the fitted model and movement. K2 introduced the spells. K3 added strikes, landings and grabs. **Skip K4**. A change in the starting assembly left the cast reading the wrong return address. K5 fixed it, isolated the fighter's assembly and moved the spell rotation to the roll field. K6 refines the landing, shoe clearance and losing animation. Only use K6 for playtesting.

- [Boot checks](../artifacts/kamek/K6/boot.json) and [native allocation](../artifacts/kamek/K6/allocation.json) cover the cartridge header, boot path and motion memory. The model, spell and 226 animation resources were compared against the build. The six menu rows and six special actions were checked separately.
- [Aim](../artifacts/kamek/K6/cast.json) covers 28 compiled cases in both directions, on the ground and in the air. The stick dead zone includes ±12. The test checks one shot, lifetime, spin, preserved scale, failed allocation and the return request. [Exits](../artifacts/kamek/K6/exits.json) cover early interruption, both Down B exits and ten Up B launch cases.
- [Grab dispatch](../artifacts/kamek/K6/grabs.json) covers four directions and a clear exit callback. [Presentation](../artifacts/kamek/K6/presentation.json) checks the six actor-local costume pointer sets, an invalid index, the results name and the announcer bytes reached by both screens. The CPU tests supply controlled actor memory and stand-ins for engine services. They cannot establish collision, balance, live rendering, sound mix or input feel.

### Artistic review

The [front and side comparison](../artifacts/kamek/fit.png) uses the source and fitted geometry. The viewer decodes 67 custom animation files and projects the shot at the side view. It leaves out native stage movement, the opponent and other effects. All 67 clips were sampled at seven poses each. The [K6 recheck](../artifacts/kamek/K6/K6-recheck.png) covers the 11 changed actions. The other 56 clips are byte-identical to the K5 samples. The verdicts below cover those poses. Full-speed continuity, live control transitions and two-actor contact remain open.

| Group | Verdict on sampled poses | Follow-up |
|---|---|---|
| [Magic, fall and landing](../artifacts/kamek/K6/Magic.png) · 8 | Acceptable offline. Clear windup, long point and recoil. The high trailing wand carries through from the flail into the landing. | Check wand origin against moving targets and fall-to-ledge behavior. |
| [Movement](../artifacts/kamek/K6/Movement.png) · 21 | Acceptable offline. Short steps, forward hunch, head-led turns and quieter ordinary fall. | A few red shoe pixels can still peek through the hem at full stride. Check sliding through repeated reversals. |
| [Ground attacks](../artifacts/kamek/K6/Ground.png) · 17 | Acceptable offline. Palm lead, different tilt lines and a clear rear sweep. | Compare tilt and smash anticipation at match speed. |
| [Aerials and landings](../artifacts/kamek/K6/Air.png) · 10 | Acceptable offline. The rear turn and downward stab read especially well. | Early floor contact, Z-cancels and recovery into movement are unreviewed. |
| [Grab, pull and throws](../artifacts/kamek/K6/Grabs.png) · 4 | Acceptable offline for the solo poses. The shove and overhead release are distinct. | Unreviewed with a victim. Check short and tall opponents and the separate animated hold. |
| [Presentation](../artifacts/kamek/K6/Acting.png) · 7 | Acceptable offline. The salute opens up the face and the clap keeps the jewel low. | Check selection and results with the game camera. |
| Native compatibility bank · 159 | Unreviewed artistically. The files were retargeted and checked offline. | Reactions, ledge, evasion, get-up and other inherited transitions still need live coverage. |

## Matched source and repeat builds

The named Mario Party DS ZIP was empty. The matching adjacent download contained the intact OBJ, MTL, body texture and glasses texture. Its SHA-256 was `f82274a729630aa3bd0b12cdae99dd4d67ec2bd15ff300ed93a45ad7237996c5`. The fitted model has 1,057 triangles. Both textures are packed and both text files are embedded in the [scene](../extra_characters/Kamek/kamek.blend). The model uses rigid pieces and shoulder fills, a Captain-compatible joint layout and the project's native shield and compatibility converters. The [bindings](../extra_characters/Kamek/animation_sources.json) name each clip. The 68th action supplies the hold keyframes in KamekGrabs.asm. The chime is an edited generated sound effect. The announcer call was spliced from the local Lucas, Falco, Metal Mario Brothers and Sonic samples. Generic voice reactions and the inherited chant are muted.

For a new scoped build of the checked-in package, use an unused version from the repository root.

```powershell
.\scripts\build-kamek.ps1 -Version K7 -Refresh
```

The wrapper serializes the private append, assembly and checks using the locked environment. The input ROM stays local. Add `-Preview` when the local model and spell reports are present. [Build script](../scripts/kamek/build.py) · [Verification](../scripts/kamek/check.py)

For edits, preserve a copy of the scene first. The authoring scripts regenerate it. Run each step under a single heavy-resource lease. Use Blender 5.2 in background mode for `unpack.py` if the source folder is missing and for `scene.py` to regenerate and reopen the rig. The full authoring order under [scripts/kamek](../scripts/kamek/) is `body.py`, `compat.py`, `scene.py`, `name.py`, `package.py`, then a new scoped build. The converters use the Dr. Mundo native reference profile, control-track timings and the local classic-11.11 inherited-bank-v1 inventory. Preserve the checked-in glyph WAV when the local source effect is absent. Keep the matched model, bindings, assembly and animations together.
