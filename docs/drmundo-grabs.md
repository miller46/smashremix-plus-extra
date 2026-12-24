# Dr. Mundo M08b · Walk-in clinic

December 23, 2026 · [Play M08b](../artifacts/drmundo/grapple/M08b/ssb64asm_extra.z64) · [Compare with M07b](../artifacts/drmundo/grapple/M08b/index.html) · [Half-speed replay](../artifacts/drmundo/grapple/M08b/reel.gif) · [Paired poses](../artifacts/drmundo/grapple/M08b/pair.png)

Select **Dr. Mundo 0x4D** and give this single-fighter build a **separate 32 KB SRAM save**. It includes the [aerials](drmundo-aerials.md), [ground attacks](drmundo-ground.md), [movement](drmundo-movement.md) and [specials](drmundo-specials.md). [R44](throws-r44.md) remains the full-roster pick with the earlier moves and the same fix for recursive throws.

## A match with two controllers

1. Start with a mirror match on Dream Land. Miss on purpose and watch the empty hand. Grab up close and farther out, then hold long enough to see him check the cleaver. Waiting out the timer should send P2 forward.
2. Grab and flick back immediately. Try it again while he’s looking at the blade. Try forward after switching sides. Watch the opponent through the top of the arc, listen for one impact and try jumping with each controller after release.
3. Grab again after the throw. Try a short opponent and a tall one, first in the middle and then at a platform edge. Repeat after throwing a cleaver or starting Burning Agony.
4. For the earlier freeze, try a back throw on Hyrule Castle while facing left. Check the next input from each player and play through a KO.

**Manual checks remain open.** Project64 and hardware need a match for spacing, controller feel, mix, edge cases and camera readability. The grab’s active frames and local search volume are unchanged. The reaching hand moves through them now, so practical reach changes. Very early and late catches can cut into the same pull at different distances. The right arm and head return to the throw’s starting pose when input interrupts the inspection.

## Acting review

**Acceptable offline for this group.** The viewer ran the four sequences from both sides at the same scale on a 60-tick clock. It rendered every sample, with some frames skipped in real-time display. I also reviewed the half-speed sequence frame by frame, plus the [reverse](../artifacts/drmundo/grapple/M08b/facing.png), [front](../artifacts/drmundo/grapple/M08b/front.png) and [three-quarter](../artifacts/drmundo/grapple/M08b/turn.png) views. The four replacement clips cover reach and miss, pull and both throws. A fifth authored action animates the hold. Idle and the captured partner’s motion were reviewed in context. The remaining 63 custom clips and inherited bank did not receive a new acting pass.

| Action | Timing | Offline verdict |
| --- | --- | --- |
| Reach and miss | Search 10–13, return at 26 | M07b hid the left hand behind the blade. The new low sweep and step read clearly from either side. He looks inside his empty hand on a miss. A second pass brought the hand in toward the opponent's centerline. |
| Pull | 18 ticks | He takes the weight on bent knees and stands the patient up at arm’s length. Frame zero matches grab frame 11. The last pull pose matches the start of both throws. |
| Hold | Up to 60 ticks | He tilts his head, checks the cleaver and nods twice. The palm stays fixed. The opponent’s feet remain subject to the game’s floor constraint. |
| Forward | 9%, 50°, release at 20, end at 44 | He squats, steps through with the shoulder and gives a little goodbye wave. The opponent rolls forward off the palm. |
| Back | 10%, 45°, release at 22, end at 48 | The strongest improvement. He checks behind, squats and heaves the opponent overhead. He stays turned to watch the landing. M07b moved the opponent a short distance across the torso. |

[Movement measurements](../artifacts/drmundo/grapple/M08b/geometry.json) show the back throw grip rising to about 963 model units and releasing about 500 units behind him. The first draft slid the leading boot and brought the blade across his face. The revised step lifts the boot through the change in stance. A paired review also caught a half-turn at throw entry. Both throws now keep the hold’s starting orientation. The native attachment rolls around the palm as Mundo accelerates.

## The throw fix

The [original failure](throw-audit.md) installed input at the exit callback, requesting a second throw before the first status write. M08b keeps the input handler at `+0x9DC` and leaves exit at `+0x9D8` clear. The [hold update](../extra_characters/DrMundo/DrMundoGrabs.asm) runs in the previously empty `+0x9D4` visual update slot on GrabWait. It reads the existing countdown and writes only the rotations of the head and right arm. It makes no function calls. The native hold sentinel, ownership checks, input, launch, damage and release logic stay in place.

- [Native dispatch](../artifacts/drmundo/grapple/M08b/hold.json) ran four selections for each of 98 slots, including both directions and facings with the original exit flag set. No recursive requests. The [scoped build check](../scripts/drmundo/grapple/verify.py) now repeats the four Mundo cases on future builds.
- [Paired chains](../artifacts/drmundo/grapple/M08b/chains.json) cover both miss exits and 26 catches through damage, release, return and the next active search. They include all four grab frames, early and late throws, contrasting sizes and both automatic forward throws. [Regression checks](../artifacts/drmundo/grapple/M08b/release.json) also cover the handoff, takeover, KO and missing release events.
- [Native partner poses](../artifacts/drmundo/grapple/M08b/partner.json) and [attachment traces](../artifacts/drmundo/grapple/M08b/path.json) drive the paired review. The viewer tints the second Mundo green. Toggle **Show grip** to follow the palm. Approach spacing and flight after separation are illustrative. Custom cues reuse the glove, boots and heavy swing. The paired fixtures supply contact, clock, loading, joint matrices and service boundaries for damage, floor and effects.
- [Scene re-export](../artifacts/drmundo/grapple/M08b/reexport.log) reproduced the four body clips, the separate hold and 56 earlier clips. [Build checks](../artifacts/drmundo/grapple/M08b/checks.json) compare all 67 packaged clips, the three model payloads and prior move routes. [Boot](../artifacts/drmundo/grapple/M08b/boot.json), [animation memory](../artifacts/drmundo/grapple/M08b/heap.json) and [viewer playback](../artifacts/drmundo/grapple/M08b/playback.json) are separate from player acceptance.
- [Build receipt](../artifacts/drmundo/grapple/M08b/build.json) · [Authoring and checks](../scripts/drmundo/grapple). Run `./scripts/build-drmundo.ps1` in the locked checkout for another scoped build. Keep the shared heavy-resource lease for export and test jobs.

[Dream Land back throw](../artifacts/drmundo/grapple/M08b/match-back.json) used the offline four-player setup from `codex/throws-r44` with Donkey Kong. All 24 hold poses matched, one throw dealt 10% and both jumps registered. The optional Jigglypuff run stopped at Jack’s request. Leave playtesting to Jack.
