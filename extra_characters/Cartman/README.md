# Eric Cartman · South Park 64

Jack's N64 model and Down B growth are the fixed parts of this design. The rest is open to playtest. Cartman waddles to the front of the line, throws his belly at people and stops to admire his own muscles. His short temper comes through in the sudden turns, the police baton and the order he barks during his taunt.

## Development checkpoints

- C01 was a private baseline. The [original and fitted mesh](../../artifacts/cartman/C01/fit.png) use the same camera. The yellow hat tip and both coat seams needed repairs during packing. The name, movement and first 54 bindings built at 0x4D on legacy32, SHA256 `2b4eb9f2317202a07ad187ddb83850f1932bbea4b960168aa881a7bce38ed1d9`. Temporary attacks and inherited B moves.
- C02 added all three specials, A attacks, throws and acting. [ROM checks](../../artifacts/cartman/C02/candidate/build.json) · [Growth](../../artifacts/cartman/C02/candidate/growth.json) · [Review](../../artifacts/cartman/C02/index.html). 0x4D, legacy32, SHA256 `8e3796fb9b7922720ce9fa14671933f2b81cae25f28feed7629e0079f496cedd`. All 76 installed routes match. The baton struck Mario for 14% and an independent gulp raised the other Cartman's scale from 0.73 to 0.9125 in the offline Dream Land fixture. The raw preview initially displayed all props at once. The review now applies the action windows tested on the compiled display callback. The menu portrait still needs regeneration. Move the mitten off his eyes when he flexes, align the label with the camera and lower the contact gap against DK and Kirby. No Project64 or N64 acceptance.
