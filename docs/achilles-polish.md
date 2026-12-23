# Achilles A08 · Αχιλλέας

December 23, 2026 · [Test ROM](../artifacts/achilles/redesign/polish/A08/ssb64asm_extra.z64) · [Listen to the call](../artifacts/achilles/redesign/polish/A08/Achilleas.wav) · [Interactive preview](../artifacts/achilles/redesign/polish/index.html) · [Editable scene](../artifacts/achilles/redesign/polish/workspace/extra_characters/Achilles/achilles.blend)

Choose **Achilles 0x4D**. This test adds Achilles alone to the base roster. Use a separate **32 KB SRAM** save. Keep the daily R43 full roster on its own 96 KB save.

## What to listen for

The announcer calls **Αχιλλέας** on selection and after a win. The [Modern Greek pronunciation](https://el.wiktionary.org/wiki/Αχιλλέας) is /a.çiˈle.as/. Give **LEH** the stress and finish with a distinct **ahs**. The chi before i is a soft, breathy sound like the beginning of *hue*. The screen still says **ACHILLES**.

The call is an approximation edited from the supplied Remix announcer bank. It combines short portions of the Marina, Hylian Heroes, Ebi and Lucas calls with air from Sheik. [The edit](../scripts/achilles/polish/call.py) preserves one announcer voice and extends the stressed vowel. The two inherited sounds that played during selection were removed. Use **Select Achilles** in the preview to hear the call in time with the pose. **Name only** repeats the isolated recording.

The [compiled audio check](../artifacts/achilles/redesign/polish/A08/audio.json) follows both tables to sound `0x609`, verifies the compressed payload and predictor book against the exported recording and decodes 18,192 samples at 16 kHz. The recording runs for 1.137 seconds. I listened to the decoded call alongside other names from the bank. The compressed voice has the familiar sharp attack and the final vowel is separate. The in-game reverb, announcer mix over music and a native listener’s pronunciation check remain open.

## Poses and artwork

![Selection and defeat at game speed](../artifacts/achilles/redesign/polish/selection.gif)

- [Selection](../artifacts/achilles/redesign/polish/trace-0.png) starts in the same pose as guard. He drops his weight, stamps forward, opens the shield toward the camera and fixes his gaze. The shield stays below his eyes. [From the side](../artifacts/achilles/redesign/polish/trace-1.png) the shaft crosses the line of sight briefly. Check the actual menu angle.
- [Defeat](../artifacts/achilles/redesign/polish/trace-2.png) keeps both hands occupied. He braces on the spear, looks over at the winner and takes another breath. The planted butt and the slower head turn distinguish it from the attack stance. At the steepest [side angle](../artifacts/achilles/redesign/polish/trace-3.png) the shaft can obscure his cheek.
- The [portrait and flash](../artifacts/achilles/redesign/polish/icons.png) use a close render of the owned fighter. The stock icon is a hand-drawn helmet. The winged spear returns as the HUD emblem and character select series mark. The shared bonus grid tile stays unchanged.

The native screen updater ran [guard](../artifacts/achilles/redesign/polish/A08/menu-0.json), [selection](../artifacts/achilles/redesign/polish/A08/menu-4.json) and [defeat](../artifacts/achilles/redesign/polish/A08/menu-5.json) for their full durations plus five ticks. All 25 joints matched the expected transforms through both loops and the held ending. The CPU fixture supplies resource loading, status setup, color and device output. It checked the three victory starts and menu bindings, including the two single-player intro aliases. The [player check](../artifacts/achilles/redesign/polish/playback.json) covers full-speed playback of the six menu motions and half speed on the new pair. Artwork checks cover the compiled [portrait, flash, series symbol and stock images](../artifacts/achilles/redesign/polish/A08/icons.json).

## One set to try with two players

1. Hover over Achilles and lock him in. Check for a single, clear name call and for the spear point staying in frame. Repeat with the second player.
2. Check stock icons and the emblem during a match. Compare a win and a loss, listen for the name after the winner announcement, then go back to select and start another game.
3. Watch for clipping, overlapping audio or a voice that cuts off. Emulator and hardware testing remain with Jack.

## Checkpoint

[A08](../artifacts/achilles/redesign/polish/A08/build.json) · SHA-256 `43f54fc9d50add340fbde1f7f3b0dab484fc12988b018d8f9ce486a4c9455e1d`. The 126 matched inputs are preserved on `codex/achilles-a08` from `codex/achilles-a07`. Reopening the scene reproduced all 76 clips. All 74 A07 clips stayed byte-identical. [Source and export checks](../artifacts/achilles/redesign/polish/parity.json) put the largest new axis deviation under 2.05 native units.

The [boot prerequisites](../artifacts/achilles/redesign/polish/A08/boot.json), [motion allocation](../artifacts/achilles/redesign/polish/A08/heap.json), [movement routes](../artifacts/achilles/redesign/polish/A08/routes.json), [ground attacks](../artifacts/achilles/redesign/polish/A08/ground.json), [aerials](../artifacts/achilles/redesign/polish/A08/air.json), [specials and rage](../artifacts/achilles/redesign/polish/A08/specials.json) passed offline. This pass did not repeat the artistic review of combat, grabs, throws, locomotion, reactions, entrance or taunt. No live gameplay acceptance is claimed.

## Rebuild

Use the locked environment, frozen R43 and matched A07 package. Run each job from the root through one shared heavy-resource lease. Script paths are relative to `scripts/achilles`.

1. Run `ground/stage.py stage --polish`, `polish/call.py` and `polish/presentation.py`. Use Blender 5.2 in background mode with two threads and `specials/animate.py -- polish`, then `-- polish repeat`.
2. Run `polish/install.py`, `ground/stage.py A08 --polish` and `polish/verify.py A08`.
3. Run `ground/verify.py A08 full --polish`, `air/verify_air.py A08 --polish` and `specials/runtime_check.py A08 --polish`.
4. Run `polish/review.py A08`, Node with `polish/playback.cjs` and then `polish/film.py`.
