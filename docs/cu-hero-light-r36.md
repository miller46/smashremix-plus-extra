# Cú Chulainn · Hero Light

December 19, 2026 · [R36 full roster](../Playtest/EXTRA29-20261219R36-CU-HERO-LIGHT-SRAM96.z64) · [Play with the Irish voice](../artifacts/cu-r36/review/index.html) · [Silent loop](../artifacts/cu-r36/review/hero-light.gif) · [Video with sound](../artifacts/cu-r36/review/Riastrad-R36.avi)

Pick **Cú 0x54**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. R36 retains the R35 roster and save layout.

## A match to try

Pick Cú on both controllers. Taunt from opposite sides of the stage. Listen for “Scaoil an cú!” (“Unleash the hound!”). Does the moment his hair lights up feel like the peak of the shout? Check that his expression reads as delighted. Hit or grab one player mid-call. Only that player should lose the glow and stop shouting. Look for any lingering effects on the next stock and in the next match.

R35’s rapid A and stronger neutral B still need controller feedback. Try ten seconds of repeated A against Sonic and compare a charged shaft hit and a tip hit against Mario at 75%. [Combat notes and crash history](cu-hound-r35.md)

## How the taunt plays

Jack thought the R35 wolf looked like a mascot. This [redesign](cu-riastrad-hero-light-plan.md) uses Cú’s own human face, swept blond hair, spear, shield and red cape throughout the one-second taunt. There is no wolf head or enlarged jaw. His normal pupils keep his gaze readable. [Eye comparison](../artifacts/cu-r36/review/eyes.png) shows the rejected red glint above the chosen eyes.

| Ticks | What to watch |
| --- | --- |
| 0–10 | He dips behind the shield. The spiral on his arm catches the first glint. The voice begins at 9. |
| 11–26 | The chest and shoulders broaden, the skin warms to bronze and his blue markings turn gold. His grin opens into the shout. |
| 27–44 | A single sweep travels from his brow through his hair. The brightest pass spans 31–34, on “cú.” The cape follows, peaking at 34–39. |
| 45–60 | He grins again, exhales and lowers the spear. Ordinary drawing resumes at 55, before guard. |

The temporary displays use the same joints and resident file as R35. The projectile prefix and its relocation targets are retained. Shared parts of the face, hair, cloak and chest are drawn from reusable native lists. The file shrank from 87,536 to 86,472 bytes. The effect changes no hitboxes, damage, protection or timing.

A close view caught the neck extending across the grin when Cú lifted his chin. The corrected upper ring tapers into his jaw. The [jaw check](../artifacts/cu-r36/review/jaw.png) renders the head, chest and neck together through both turns.

## Motion review

[Same-scale comparison](../artifacts/cu-r36/review/comparison.png) · [Small views](../artifacts/cu-r36/review/small.png) · [Spear side](../artifacts/cu-r36/review/frames-0.png) · [Shield side](../artifacts/cu-r36/review/frames-1.png) · [Three-quarter](../artifacts/cu-r36/review/frames-2.png)

| R36 coverage | Verdict | Evidence and limits |
| --- | --- | --- |
| Taunt, guard into coil, shout and return to guard, 1 of 48 clips | Acceptable offline | The dip sets up a clear chest-first rise. The wide arms, open grin and following cape read as exhilaration. The spiral shows best on the spear side. The shield obscures the near arm and face in the first turn, but the hair flash and cape carry the second beat. At small size, the expression itself is easiest to see at three-quarter. The colour and size reset before he settles back into guard. |
| Interruptions | Offline logic checked | Supplied hit, grab and other action changes. Live blending, actual camera and game sound mix still need a controller check. |
| Remaining 47 clips including combat, movement and win/loss actions | Unreviewed this pass | All 48 exported motions and the R35 rig are unchanged. No fresh artistic verdict on other actions. |

## Verification

[Scoped build](../artifacts/cu-r36/scoped/guard.json) · [Full build](../artifacts/cu-r36/candidate/qualification.json) · [Blender replay](../artifacts/cu-r36/replay.json) · [Two-player drawing](../artifacts/cu-r36/candidate/riastrad.json) · [Sound stops](../artifacts/cu-r36/candidate/taunt-audio.json) · [Roster tests](../artifacts/cu-r36/candidate/regressions.log)

Both builds passed 553 calls to the compiled drawing hook each, including two actors, phase boundaries, interruption and missing resources. The taunt voice begins at tick 9 and finishes at 58.5. Blender re-exported the same motion bytes. The corrected model keeps the top of the collar behind the lips through all 38 frames in the transformed head. The [resident file check](../artifacts/cu-r36/candidate/residency.json) resolved all 150 pointers.

The [rapid jab replay](../artifacts/cu-r36/candidate/chain.json) passed 20 input sequences. The [physics test](../artifacts/cu-r36/physics-candidate.json) recorded zero faults in 40 cases per build, with 24 reproductions on the old control. All 184 [contact cases](../artifacts/cu-r36/candidate/contact.json) passed and [neutral B launch results](../artifacts/cu-r36/candidate/launch.json) match R35 exactly.

The full build passed offline boot, motion memory checks for 126 fighters, 23 Bomberman callback tests and 81 roster regressions. All 2,723 other animation entries match R35.

All preview images come from decoded model and motion data with a fixed offline camera. The tests supply actors and clocks and intercept native drawing. Project64 and N64 play are unverified.

The matched source checkpoint is **codex/cu-chulainn-r36** over **codex/cu-chulainn-r35**. [Fighter package](../artifacts/cu-r36/workspace/extra_characters/CuChulainn/) · [Export and checks](../artifacts/cu-r36/workspace/scripts/cu_chulainn/r36/) · [Receipt](../artifacts/cu-r36/checkpoint.json)

To reproduce in an empty R36 output directory with the prior build evidence available, run the branch’s `scripts/cu_chulainn/r36/stage.py` at the checkout root. In the staged recipe directory use `package.py`, `build.py scoped candidate` and `verify.py`, still launched from the root under the locked interpreter and heavy resource wrapper. The stage step reuses the R35 combat and roster checks. The R34 negative control remains available for launch comparison and the prior rapid-A fault.

Full ROM SHA-256 is `bb71ca89976ceb505294d84105ca5b141355dd62ad14f17bde1ad2c19e80709b`.
