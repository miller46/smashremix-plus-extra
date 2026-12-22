# N56 | Spear into uppercut

[Play the pair](../artifacts/n56/MK-COMBO-20261220-SRAM32.z64) · [View the poses](../artifacts/n56/view/combo.png) · [Timing and reach](../artifacts/n56/Pair/combo.json) · [Special checks](../artifacts/n56/Pair/elements.json)

Select Scorpion **0x4D** against Sub-Zero **0x4E** with a 32 KB SRAM save separate from R42. Land a grounded neutral B. As Scorpion finishes pulling, flick up and tap A together. Use an uncharged Up Smash. Have P2 mash jump, then try a short pause before the uppercut. Repeat facing both ways. Check the close and far ends of spear range, then see if another spear can trap P2 repeatedly.

N55 allowed 12 ticks of stun after Scorpion recovered. The uppercut’s first active frame is also 12. N56 allows **28 ticks** after an attributed reel-in reaches its target. The time applies to all follow-ups. It does not automate or speed up the uppercut. Jack deferred the original announcer recordings. Both existing calls stay in place.

## Offline verification

- The N55 and N56 ROMs differ by one byte at `0x2D9EFFB`. The maximum stun at the start of the retract changes from 40 to 56. The running callback subtracts elapsed retract time and preserves any longer existing stun.
- The ROM’s damage countdown, interrupt check and spear return ran for five starting distances in each direction. In all ten scenarios 28 ticks remained when Scorpion regained control. Starting the uppercut 14 ticks later still left two ticks at its first hit. At 16 ticks of delay that margin was gone. Hitlag, interrupted pulls and newer hits were also checked.
- The move script places the 14% uppercut on the right hand on frames 12 through 16. At the 160-unit stop, the first active hit overlapped Sub-Zero’s torso in the sampled DamageMid1 pose on both sides at offsets of 0, 4, 8, 12 and 14 ticks. The crouch and rise read clearly, though the two silhouettes overlap at the start. The pose study ends at contact.
- The test supplies initial contact, advances horizontal travel with the spear’s damage velocities and separately samples a native damage animation. It does not simulate controller input, stage collisions, other damage poses or a complete match. This leaves a live test of the combo, especially against other body sizes. Unchanged moves received no new visual pass.

Matched source is on `codex/mk-combo` and in `artifacts/n56/workspace`. The change starts from `codex/mk-elements`. Run `scripts/ninja_rebuild/combo_package.py` on a fresh stage and the paired checks with `combo element ring flow` under the shared lease. Build SHA-256 `961e70f0379b4c4738e6790c5d5e11fc587366fdc173fc8fa484197be80d4dbc`.
