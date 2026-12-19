# Cú Chulainn · Gaeilge · R31

[Play R31](../Playtest/EXTRA29-20261218R31-CU-GAEILGE-SRAM96.z64) · [Watch and listen](../artifacts/cu-r31/review/index.html) · [14-second reel](../artifacts/cu-r31/review/Cú-Chulainn-R31.wav) · [R30 and R31 results](../artifacts/cu-r31/review/comparison.png)

Pick **Cú Chulainn 0x54**. On EverDrive-64 PRO use **SRAM96** and **Start Game / STD**. Use a separate save. The layout identifier changed from R30’s `31ca2484cb54a223` to `fa896e16a4241173`.

## One match with two controllers

1. Hover, then select Cú. Look for the fada in CÚ and listen for the announcer over his spear salute. Try picking him on both controllers a moment apart.
2. On Dream Land, taunt for the double shield knock and spoken challenge. Try a charged spear, a forward smash, recovery and the chariot. Interrupt one line with another. Check how Cú sounds next to the other fighter. Tap B and mash A to compare the quieter attacks.
3. Win and give Cú about five seconds for his reply. Hold C-Up or C-Down, C-Left or C-Right at the finish to try each victory. Compare his voice with the crowd. Lose once and watch him lower his head while the winner speaks.

## What he says

The game leaves the Irish untranslated. The preview has a **Hide English** button. Each link below plays a decoded sample.

| Cue | Gaeilge | Meaning |
| --- | --- | --- |
| Select and winner announcement | [Cú Chulainn!](../artifacts/cu-r31/review/announcer.wav) | His name |
| Taunt | [An bhfuil tú réidh? Seas an fód!](../artifacts/cu-r31/review/challenge.wav) | Are you ready? Stand your ground! |
| Fully charged neutral B | [Gáe Bulg!](../artifacts/cu-r31/review/spear.wav) | The name of his spear |
| Chariot run | [Ar aghaidh linn!](../artifacts/cu-r31/review/chariot.wav) | Onward! |
| Up B | [Suas!](../artifacts/cu-r31/review/rise.wav) | Up! |
| Forward smash | [Fág an bealach!](../artifacts/cu-r31/review/clear.wav) | Clear the way! |
| Star KO | [Mo chreach!](../artifacts/cu-r31/review/star.wav) | Alas! |
| Win 1 · Raise the spear | [Ulaidh abú!](../artifacts/cu-r31/review/ulster.wav) | Ulster forever! |
| Win 2 · Point the spear | [Ní ghéillfidh mé choíche!](../artifacts/cu-r31/review/oath.wav) | I will never yield! |
| Win 3 · Open the arms | [Is liomsa an bua!](../artifacts/cu-r31/review/triumph.wav) | Victory is mine! |

I used **Irish, Gaeilge**, with two distinct synthetic voices. The announcer aims for a long *Cú* and the rough *ch* of *loch*. [Bitesize Irish](https://inirish.bitesize.irish/how-to-say/9078-cu-chulainn) and the [Irish pronunciation entry](https://en.wiktionary.org/wiki/C%C3%BA_Chulainn#Irish) informed the phonetic rendering. I used the project’s [earlier dialogue notes](cu-chulainn-playtest-priorities-20261211.md#irish-voice-direction) and checked expressions in Teanglann, including [ar aghaidh linn](https://www.teanglann.ie/en/eid/ar_aghaidh), [fág an bealach](https://www.teanglann.ie/en/eid/f%C3%A1g_an_bealach), [suas](https://www.teanglann.ie/en/fgb/suas), [abú](https://www.teanglann.ie/en/fgb/ab%C3%BA) and [bua](https://www.teanglann.ie/en/fgb/bua).

I rendered phonemes offline with [Kokoro-82M](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX), shaped the consonants, pitch and levels, then encoded each line as a 16 kHz mono one-shot. The male voice blends approximate the Irish phones. Broad and slender consonants, vowels and regional accent need an Irish speaker’s ear. No native performance or live game recording is included. The announcer gets game reverb. Cú’s own lines stay dry.

## What changed on screen

The [two title plates](../artifacts/cu-r31/review/plates.png) use **CÚ CHULAINN** and **Cú Chulainn**. The results renderer has a limited alphabet and displays CU CHULAINN. I kept R30’s guard, salute, double knock and attack timing. The announcer gets the selection cue alone. Six of Cú’s swing cues now use his voice. Rapid A and tap B stay wordless.

I reviewed the selection salute, taunt, all three wins and the loss through the [viewer](../artifacts/cu-r31/review/index.html) frame sequences sampled every three ticks. The [fixed-scale comparison](../artifacts/cu-r31/review/comparison.png) holds R30 at the last pose when a prior action ends earlier. In R31 the raised point and open arms separate well at a distance. The oath is quieter while the shield rests at his chest. The point briefly crosses the face on its way up. For the loss, Cú bows, looks back up, then lets his shoulders settle. The taunt line extends beyond the one-second motion. Check interruption during that last phrase. The remaining battle animations, inherited actions and live camera cuts received no new artistic review in this pass.

## Evidence and limits

- [Voices](../artifacts/cu-r31/candidate/voices.json) and [nameplates](../artifacts/cu-r31/candidate/plates.json) passed in both builds. I compared all ten encoded waveforms and prediction tables with the ROM and checked the CSS and winner tables, 60 results selections, the eleven combat action bindings and the separate star KO field. The cue test runs the native voice instruction for each combat binding on a supplied actor. Live interruption, Star KO timing and overlap with effects remain open.
- In the normal singles results check, the pose begins at screen tick 120. The name starts at 210, the crowd at 270 and Cú at 285. Each of the three [win scripts](../artifacts/cu-r31/candidate/voices.json) requests its reply once on pose tick 165. The longest line lasts 1.424 seconds. The silent bow leaves the floor to the winner. The viewer omits the stock introduction, crowd, music and reverb.
- [Animation replay](../artifacts/cu-r31/replay.json) reproduced the four clips from the saved scene. [Roster comparison](../artifacts/cu-r31/candidate/native-File-delta.json) matched all 44 existing clips, 2,723 other named animations and the full aerial command block to R30. The active spear paths and [launch estimates](../artifacts/cu-r31/candidate/launch.json) match R30, including the projected fresh charged tip KO on Mario at 75% from center.
- [Qualification](../artifacts/cu-r31/candidate/qualification.json) covers 126 fighters, 81 regression tests, 14 special tests and [184 Neutral B contacts](../artifacts/cu-r31/candidate/contact.json). The three inherited Kazuya and Meta Knight grab-state warnings remain. Project64 and hardware playtests are still open.

Source checkpoint on `codex/cu-chulainn-r31`. The matched [fighter package](../artifacts/cu-r31/workspace/extra_characters/CuChulainn/) includes the rig, bindings, clips and [audio provenance](../artifacts/cu-r31/workspace/extra_characters/CuChulainn/audio_sources.json). Keep the mixed checkout’s experiments separate. Use the locked interpreter and one shared heavy-resource lease per job. In a fresh checkout with the baseline artifacts, use `scripts/cu_chulainn/r31/stage.py` from this branch, then run `build.py scoped candidate`, `verify.py` and `review.py` from the staged recipe directory with the checkout as working directory. The packed voices are already included. The optional authoring tool uses a separate, local runtime under the ignored studio folder.

ROM SHA-256 `ee07b5314668b124c6b4a47b0a25854025d890da9c8c664230080aced5676bba`
