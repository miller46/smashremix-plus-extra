# Base Human · H03

**December 24 · [Three-person test ROM](../artifacts/base-human/H03/BaseHuman-H03-SRAM96.z64) · [Motion viewer](../artifacts/base-human/H03/index.html) · [Short reel](../artifacts/base-human/H03/motion.gif)**

Use a fresh **SRAM96** save for this test. Keep the R44 save separate. The roster has the regular Remix fighters plus the three people below. R44 remains the daily full roster. Skip H02 because its save layout exceeds 32 KB.

| Select | Look | Scale | Taunt | Fitted scene |
| --- | --- | ---: | --- | --- |
| Core · 0x4D | Average build, red shirt, cropped hair | 1.05 | Come closer | [Core](../artifacts/base-human/fighters/Core/core.blend) |
| Stout · 0x4E | Short, broad, blue jacket, glasses and beard | 0.92 | Come closer | [Stout](../artifacts/base-human/fighters/Stout/stout.blend) |
| Tall · 0x4F | Lean, teal shirt, high curls | 1.16 | Raised fist | [Tall](../artifacts/base-human/fighters/Tall/tall.blend) |

## First match

Choose Tall and Stout together on Dream Land. Stand side by side, taunt and walk past each other. Run, reverse twice, crouch, jump and fast-fall. Tap A twice and try a forward tilt at arm's length. Try a grab at the same distance, hold briefly, throw backward and grab again. Throw forward and swap players. Check the first jump after release and start a rematch with Core.

Watch for Tall punching over Stout, Stout's hands disappearing into the jacket, a shoe sliding during a turn or a floating opponent. Height changes reach even with shared timings. The three have the same gameplay weight, movement settings and attack damage. Their body hurtboxes differ. Hair and glasses are cosmetic.

## What this checkpoint establishes

The [plan](base-human-plan.md) starts with one unarmed fighter. All three use the same 26-joint rig and 54 animation slots. **53 exported clips match byte for byte.** Tall replaces only the taunt, including after two updates to shared motion. The [source](../extra_characters/_BaseHuman/README.md) keeps this group outside automatic full-roster builds.

- **Compiled H03** — [Boot prerequisites](../artifacts/base-human/H03/boot.json), [68 motion and menu routes per person](../artifacts/base-human/H03/routes.json), model and action bytes, and [eight banked save tests](../artifacts/base-human/H03/save.log) passed. The native allocation checks scanned 100 slots. [Core](../artifacts/base-human/H03/Core-heap.json), [Stout](../artifacts/base-human/H03/Stout-heap.json) and [Tall](../artifacts/base-human/H03/Tall-heap.json) each received 11,632 bytes for motion.
- **Paired checks** — [12 throw sequences](../artifacts/base-human/H03/release.json) reached the next grab search. Forward release occurred at tick 16 for 8 damage and back release at tick 18 for 9. [918 attachment samples](../artifacts/base-human/H03/paired.json) covered nine scale combinations, both facings, the pull and both throws. Pulls retain floor height. Throws attach in three dimensions. The fixture supplies a target point, status loading, terrain and damage services. It cannot establish the opponent's rendered pose, a second catch or a full match.
- **Motion review** — Compared [source](../artifacts/base-human/H03/source.png) and [exported](../artifacts/base-human/H03/fitted.png) front and side views, [selection and guard](../artifacts/base-human/H03/lineup.png), then [first poses](../artifacts/base-human/initial/contact.png) and [H03](../artifacts/base-human/H03/contact.png) at the same scale. The preview decodes the saved export with stage movement omitted. It is an offline pose review.
- **Acceptable offline for this trial** — The jab now extends past the guard while the other fist stays in sight. The supporting boot settles under the forward kick. The larger jacket reads clearly in profile and the quiet taunt and raised fist are easy to distinguish. The [sole measurements](../artifacts/base-human/H03/motion-checks.json) include all three people.
- **Remaining review** — The reel samples 15 of 54 slots per body, including the crouch sequence, both punches, walk, run, brake, jump, fall and landing. It omits stage velocity and actual input transitions. The other 39 slots lack a full motion review. Stout's elbows still crowd the jacket on the low guard. Check the long stride on Tall and shoulder clearance on both throws with an actual second player.

Special moves, shield, most reactions, ledge and item actions still use inherited behavior. No separate costume palettes or custom voices in this test. Project64 and N64 play are open. The next pass should check visible reach against short opponents and the full throw interaction before tuning the shared specials.

[Build record and SHA-256](../artifacts/base-human/H03/build.json) · `8db85a6e1c8c1f4f534a2e0290e7d30f29eb299b0590bdac88147425ebb65bec`
