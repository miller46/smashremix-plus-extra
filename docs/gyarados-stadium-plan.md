# Giant Gyarados

**[Play Giant Gyarados G4](gyarados-stadium.md)** · [Motion reel](../artifacts/gyarados/stadium/G4/motion.gif) · [Scrub moves](../artifacts/gyarados/stadium/G4/index.html)

**December 24 · Design proposal.** [Dragonite D7](dragonite-stadium.md) is the size and playtest reference. The proposed moves, jump count and tuning are starting choices. The build notes above track what shipped and what still needs two players.

> $develop-smash-remix-character Full pass on Giant Gyarados using docs/gyarados-stadium-plan.md. Start with the Stadium fit and first playable test. Carry each reviewed build forward through the two-player rematch checks.

## What the player should feel

Gyarados sizes up the other fighter, draws his head back a fraction and lunges half a platform in a single bite. The jaw stops first. The bend continues down his back until the tail fin flicks. That delay should sell his weight even with the sound off.

Start with a tall S curve, a low belly resting over the player marker and the tail curling back toward the body. At rest, aim for **Dragonite D7's visible height, about 25% above Giga Bowser**. Check all three in comparable idle poses at the same camera scale. Let Gyarados win on length when he uncoils. Keep enough space around a standing Mario to read his shield and attacks.

Give him two strong midair swimming strokes after takeoff. The first carries him forward, the second curls the tail under him for more lift. Let the stick steer either stroke backward while the head stays upright. Start with heavyweight knockback resistance, generous reach and a big payoff on a clean read. A missed lunge leaves his head exposed while the body catches up.

## Three specials

| Input | Tell and payoff | What P2 can do |
| --- | --- | --- |
| **B · Hydro Pump** | Cheeks flare and the neck folds low. A short, sustained whitewater jet shoves the opponent back in pulses, then blasts them away. Aim slightly up or down during the windup. The mouth kicks back while the jet breaks into spray. | Jump over level fire, interrupt the inhale or get behind the locked aim. |
| **Up B · Waterfall** | Compress against the lowest coil, then surge up a steep, steerable arc through a column of spray. The chin scoops at takeoff and the crest launches at the top. The tail streams down and curls in as he falls. | Move outside the rise, then punish the exposed descent. Allow a ledge catch. Spend remaining strokes and enter special fall. |
| **Down B · Whirlpool** | The tail traces a ring around the lower coil. Two short inward hits draw nearby foes toward the belly, then a burst throws them upward. In the air the ring follows the coil during a short stall. | Jump clear of the ring, shield the burst or strike from outside. Allow one stall per airtime. A miss leaves a clear recovery window. |

Prototype **Hydro Pump** first. Make a broad foaming stream with a ragged tip, a visible first splash at the lips and droplets that fall away. Keep the low aim above a flat floor at release. Test the mouth, middle, last visible spray and one step beyond it through recoil. For Whirlpool, use timed hits on the fighter so an interruption ends the move immediately. If the inward hits cannot reliably link against a moving opponent, test one sweeping lift with the same tell. Preserve the escape window.

## Attacks and personality

| Input | Action |
| --- | --- |
| Jab, jab | A low warning nip, then a deeper snap that pushes away. Releasing A after the nip should give control back promptly. |
| Forward, up and down tilt | A quick angled head check, a flick of the crest from chin height and a low tail-tip trip. |
| Dash attack | Skim along the floor jaw-first. Brake by folding the front third of the body back over the belly. |
| Forward Smash · Crunch | Pull back until the neck nearly doubles over, then bite through the space in front. Put the strongest hit at the teeth and a weaker hit beneath the jaw. |
| Up Smash | Dip the lower jaw to the floor on the first active frame and scoop straight up. The crest finishes above the head. Test this before authoring the other smashes. |
| Down Smash | Slap the ground in front with the jaw, then behind with the tail fan. Leave a beat between the two hits. |
| Neutral, forward and back air | Briefly tighten into a striking coil, reach out for a snapping bite, or crack the tail behind with a strong tip. |
| Up and down air | Jab the crest overhead, or fold forward into a downward jaw spike. On early landing, absorb the blow along the neck and recover into the S curve. |
| Grab and throws | Catch low in the jaws and lift just clear of the floor. Spit forward in a short splash or sling backward over the crest. Keep the victim visible throughout hold, escape and release. |

**Acting.** On select, narrow the eyes and snap toward the camera. Enter tail-first through a splash, then rear up. For the taunt, drop to the opponent's eye level, hold a silent beat and roar hard enough to send a wave down the body. One win towers over the camera, another turns a full tail sweep into a proud coil. On defeat the head sinks onto the lower coil and one whisker twitches.

Use the ordinary blue form with a red shiny alternate and two readable team palettes. Keep the cream belly stripe continuous across bends. Check the crest, teeth, whiskers and white fins against both bright and dark stages. Frame the eyes and jaws tightly in the portrait and stock icon. Use **Gyarados** on the select screen, HUD, results and announcer call. Inventory available cries first. Plan distinct bite, jet, ascent, impact and KO cues, and record their sources.

## First technical decision

Use the local [Pokémon Stadium N64 model](../artifacts/incoming/stadium-preferred-20261129/pokemon-stadium/130-gyarados.glb) as the proposed primary source. The [front](../artifacts/giants/stadium-original-views-v2/pokemon-stadium/130-gyarados/negative-Y.png) shows how much of his face depends on the open jaw and whiskers. The [side](../artifacts/giants/stadium-original-views-v2/pokemon-stadium/130-gyarados/positive-X.png) shows two separate arches to preserve. The [X/Y study](gyarados-source-native-plan.md) remains available for color and form reference. Keep Mega separate.

The verified [Stadium inventory](stadium-preferred-source-acquisition-20261129.md) has 701 triangles, 31 images, seven clips and 46 weighted joints. The [source contract](stadium-preferred-source-contract-20261129.md) preserves the original parent relationships and eye timing. Keep the full reference rig intact. Four reserved engine slots leave at most 33 body joints, and a donor may support fewer. [Previous tests](gyarados-stadium-fourth-owner-trajectories-v1.md) and the [follow-up screen](character-pipeline-pause-20261129.md) ruled out a particular set of fixed joint merges for exact motion replay.

Build a separate gameplay rig around the actual usable joint budget. Preserve independent jaw, head, neck, belly, rear arch and tail control. Try attaching small rigid details to their neighboring plates first. Use the seven originals as acting references. Author the fighting poses on the fitted rig and document any visible loss of motion. Compare source, fitted and decoded front, side and rear views in idle, tight bend, full reach and turning. Reject visible gaps, stretched stripes, a folding jaw or a tail that changes sides abruptly. If the first fit fails, identify the exact segment and revise its pivot or local weighting before expanding the move list.

## Playable checkpoints

Keep one owner for the scene, rig, bindings, model and moves. Use the [fighter workflow](../.codex/skills/develop-smash-remix-character/references/full-pass.md) and [shared job rules](agent-coordination.md). Each row describes a milestone. Split a row when one move needs its own build. Carry the last accepted changes forward.

| Pass | Build and review | Ready to advance when |
| --- | --- | --- |
| **G1 · First playable** | Fit the source, choose a compatible native base, bind the basic actions and reactions, and implement idle, slither, turn, jump, low jab and the Up Smash scoop. Label temporary actions. | Select, spawn, move, take a hit, KO and respawn. The size reads clearly and both close attacks reach Mario and Kirby facing either way. |
| **G2 · Swimming** | Finish walk speeds, dash, run, brake, reversals, crouch, both strokes, ordinary and fast fall, landings and ledge behavior. | The head leads each turn, the tail follows without snapping, and two copies can exhaust and restore their jumps independently. |
| **G3 · Specials** | Build Hydro Pump, Waterfall and Whirlpool in individual passes, each grounded and airborne. Include effects, hit timing, exits and interruption. | Watch both players through hit, miss, shield, ledge, KO and recovery. No stray water, stuck victim or free extra stall. |
| **G4 · Ground attacks** | Finish the jab chain, angled tilts, dash attack and charged smashes. Recheck the scoop after the final size and stance changes. | The bite, crest and tail reach where they appear to. Short opponents can be hit at the belly and punish a miss. |
| **G5 · Aerials** | Finish all five aerials and their landings. Try attacks from both strokes, on descent and just before touchdown. | Distinct silhouettes, correct attack directions, and clean ordinary, auto and Z-cancel landings into the next input. |
| **G6 · Two-player interactions** | Finish grab, hold and both throws. Review shield, roll, hit, tumble, tech, get-up, items, ledge, KO and return. | Test escape, timeout, both facings, immediate regrab and swapped roles. Neither player inherits a broken pose or loses control. |
| **G7 · Presentation and polish** | Finish the acting, costumes, sounds, select and results art. Watch selection through rematch, fix the weakest motion and the least convincing contact, then rebuild. | The final comparison shows the fix at match speed. Record reviewed actions, unresolved issues and any unreviewed cases. |

**First two-controller match.** On Dream Land, put Mario directly in front of Gyarados. Tap jab, release A, then try quick and charged Up Smash. Switch sides and repeat with Kirby. Step back to the tip and one step beyond. Turn twice beside the ledge, jump, return and let P2 hit the exposed head. Check what either player can do immediately afterward.

**Repeat after every size or rig change.** Adapt Dragonite's [roster reader](../scripts/dragonite/stadium/roster.py) and [reach tests](../scripts/dragonite/stadium/reach.py) to Gyarados's actual rig, spacing and active frames. Check every fighter slot in the candidate at several idle poses and both facings. Include close, midrange, tip and intentional misses. Track the vulnerable body along the bends and leave the empty spaces between coils clear. Review unmarked motion first, then overlays. Test crouching, moving victims, platforms, shields, mirrors, camera and frame rate separately in play.

Deliver one recommended scoped ROM with its actual ID, save type and hash, plus a same-camera comparison, a short motion reel and a scrubbable viewer. Keep offline evidence separate from Jack's Project64 and N64 results. Keep the daily full-roster pick independent.
