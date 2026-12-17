# Changelog

All notable changes to Homespun: Pre-Industrial Survival.

## v0.5.0

### New
- Rake head (Blacksmithing 8): forged at the advanced forge with the same steel block and tools as the vanilla garden fork head, but 8 charcoal instead of 6 and 50% more time. The base game has no way to forge one. Learned at Blacksmithing 10, like the fork head, or by researching a rake or a rake head. Put it on a long stick with the vanilla recipe to make a rake.

### Changes
- Homespun no longer replaces the vanilla magazines, cigarettes, cigars, pipes, rake and rake head with its own copies. It now only adds its recipes and the tallow candle to them, so changes the game makes to these items in future updates are kept.

## v0.4.5

### Fixes
- A torch that burns out no longer stays lit in your hand with no charge, impossible to put out or drop. It now burns away, like the vanilla candle. The same goes for the tallow candle.
- A clay oil lamp that runs out of fuel now goes out and stays in your hand, empty and ready to refill.

## v0.4.4

### Changes
- Tooltips and sandbox texts now compare with the vanilla candle and glue instead of "store" or "store-bought".
- The improvised torch now burns for about 4 hours instead of about 27, and the clay oil lamp for about 13 hours per refill instead of about 33. Both used to last longer than the hurricane lantern (about 23 hours). The duration sandbox options still apply on top of this.

### Fixes
- A lit torch or clay oil lamp no longer stays lit in the inventory when another action takes it out of your hand, such as equipping a shovel to dig a grave. It now goes out, as it does when you unequip it.

## v0.4.3

### Changes
- Wooden pegs can now be carved from a plank: 9 pegs, 3 times what a branch gives (follows the pegs per branch sandbox option).
- The tallow-sealed wooden lid is now carved from a plank and needs Carving 3 (30 Carving XP).
- The wooden door pull is now carved from a large branch and needs Carving 2 (20 Carving XP).
- Reinforced wooden tongs now need Carving 4 (40 Carving XP).
- The leather hinge now needs Tailoring 1 and gives 10 Tailoring XP.

### Fixes
- Making a stone mace head on a multiplayer server now uses up the flat stone and wears the tools again. The head still comes out 30% more worn.

## v0.4.2

### Changes
- The stone hoe now gives Knapping XP instead of Carving XP, matching the Knapping 3 it requires.
- Boiling hide glue now requires Cooking 2 and gives a little Cooking XP.
- The stone mace head now needs a stone maul, club hammer or sledgehammer. Regular hammers and hammer stones no longer work.

## v0.4.1

### Sandbox options
- Clay oil lamp duration (0.5x-1.4x, default 1x). Even at the maximum, each tallow lasts less than a hurricane lantern refill.
- Reinforced wooden tongs durability (2-9, default 5).
- Sharpened bone comb durability (2-9, default 5).

### Changes
- The improvised torch can now be lit with a lit tallow candle or a lit clay oil lamp.

### Fixes
- The lit clay oil lamp no longer offers to light itself in its own menu (same fix the improvised torch got in v0.2.0).
- The "Preserves and net need learning" sandbox tooltip now names preserving vegetables in fat instead of the old jar with wooden lid.
- A lit improvised torch, tallow candle or clay oil lamp dragged to the floor or dropped with "Drop" now goes out, like when placed or stored.
- Lighting the clay oil lamp with the torch (or the other way around) no longer leaves the one taken out of your hand lit in the inventory: it goes out.

## v0.4.0

### Changes
- Bone shears no longer shear sheep, like the game's own scissors.
- Canning with the tallow-sealed wooden lid is now preserving in fat: the same vegetables as the game's jars, sealed with the wooden lid and 2 tallow (or lard) near a lit fire. No vinegar or salt needed anymore. Keeps 180 days fresh (a cooked pickled jar keeps about 2 years). Opening it gives back only the empty jar. Same learning as the game's jars (Farming magazine 5 or Cooking 8).

### New
- Sharpened bone comb: shears sheep without metal. Carve the head from an animal bone (Carving 4, knife or sharp stone), then assemble it with a small handle and leather strips. Shearing takes 2.5x longer than with metal shears, needs Animal Care 3, and the comb wears out fast (5 condition).
- Wire from the draw plate: at the primitive forge, draw a quarter bar into a full roll of wire with the game's draw plate (Blacksmithing 2, charcoal, hammer, tongs). The draw plate had no use before, and wire only came from loot, which blocked the wooden bucket and with it the Forge and Advanced Forge.
- Reinforced wooden tongs (Carving 2): two carved sticks, a peg or nail and leather strips. Count as crude tongs at the forge but last 5 condition instead of breaking on the first use. Still not accepted where iron tongs are required.
- Clay oil lamp: shape it by hand from 1 clay, fire it in the kiln, fill it with 2 tallow, lard or vegetable oil and a new wick (twine or a rag). Refillable, it does not disappear when empty, and a fill lasts a long time. Dimmer than the hurricane lantern (radius 9 instead of 15). Held in the hand like the improvised torch; it goes out when unequipped, stored or dropped. Light it with a lighter or matches, at an open fire, or by friction with a notched plank and a stick, like the improvised torch. Held lit, it can light campfires, ovens and other fires, like the torch.

## v0.3.2

### Fixes
- Making a stone mace head now uses up the flat stone, and crafting several in a row no longer stops after the first one.

## v0.3.1

### Changes
- The handmade stone mace head comes out 30% more worn: condition still depends on Masonry like in the game, then loses 30% (a 100% roll becomes 70%), and takes 30% longer to make. Same Masonry 8 as the game's own recipe.
- The treated twine fishing net takes 30% longer to make.

### Fixes
- Fixed two Lua errors on world load ("Duplicate Prop"): the pegs per branch and planks per log sandbox options broke the peg and log splitting recipes.
- Splitting a log is now done crouched, hammering on the ground, instead of over an invisible table.

## v0.3.0

### Changes
- Lighting the improvised torch by friction now follows the game's own friction rules. Right-click the unlit torch with a drilled plank and a branch or stick in your inventory: same animation, luck, time limit and chance of breaking the branch as lighting a fireplace. Wilderness Knowledge, Scout and Outdoorsman help. It is no longer a crafting recipe.
- Tallow, hide glue, treated twine, the improvised torch and log splitting no longer need a table. The fire recipes only need a lit fire nearby.
- Wooden gambrel now takes a long stick and 1 twine instead of a large branch.
- New mod icon (small version of the poster).

### Fixes
- Sandbox options for Homespun's own recipes now apply (pegs per branch, carving time, fat per tallow, planks per log, wedge and lever Carving level, glue per repair, recipes need learning). They were silently ignored.

## v0.2.0

### Sandbox options (new "Homespun" page)
- Pegs: max Carpentry level where pegs replace nails (1-10, default 3), pegs per branch (1-5, default 3), carving time (0.5x-3x).
- Leather hinge and wooden pull: level 1 door and fence gate (on by default), higher wooden door levels and double door (off by default). Metal doors never.
- Animal fat multiplier (0.25x-3x), fat per tallow (1-4, default 2), improvised torch duration (0.5x-1.9x), rough planks per log (1-2), Carving level for wedges (2-7, default 5), hide glue per repair (3-5), treated twine and fishing net on/off, jar and net need learning on/off; wooden lever on/off and its Carving level, stone hoe and glass jacks durability, bone buckle and wooden gambrel on/off.

### New: handmade substitutes for forge items
- Wooden gambrel: replaces the large hook in the butcher hook.
- Bone buckle: accepted wherever a buckle is (32 leather and belt recipes).
- Wooden glass jacks: count as pliers for glassblowing, burn up fast.
- Bone shears now also shear sheep.
- Stone hoe: digs, plows and pulls stumps; durability 4 and half the damage of the garden hoe.
- Clay baking tray (cookies) and clay frying pan (stir-fry, up to 3 ingredients).
- Wooden lever (Carving 7): only pulls planks off barricades, can't force doors, poor weapon.

### Balance
- Animal fat now scales with the fat of each animal's meat: rabbits always give some, cows give the most; chickens now give a little. Raw fat stays fresh twice as long as meat (4/8 days) and cannot be rendered once rotten.
- Bone shears durability 4 -> 5 (metal: 10).
- Treated twine now takes 1 twine instead of 3.

### Fixes
- The lit tallow candle and improvised torch go out when put in a container or dropped, like the vanilla candle (they kept burning in the bag before).
- The lit tallow candle can light cigarettes, like the vanilla candle. The torch can't.

## v0.1.0 - Initial release

### Fire and light
- Animal fat drops when butchering deer, pigs, cows, sheep, raccoons, rabbits and turkeys.
- Tallow: render 2 fat in a can or pot next to an open fire.
- Improvised torch (stick + rag + tallow or lard). Light it with a lighter or matches, at a campfire, or by friction. Burns only while held and goes out when unequipped. Works as a fire source like a lighter (campfires, fireplaces, forges, furnaces, pottery kilns), but not for smoking. Cannot be refuelled.
- Tallow candle: dimmer and shorter-lived than a store candle.

### Wood and building
- Wooden pegs (1 branch = 3 pegs). Accepted alongside nails in simple builds only: level 1 walls, floors, frames and fences, level 1 furniture, farm and workshop stations, molds and box traps (Carpentry 3 or lower). Advanced builds, nail-spiked weapons and armor still need nails.
- Leather hinge and wooden door pull, accepted in the level 1 wooden door and the wooden fence gate. A door built with the pull has no key.
- Log splitting without a saw: carved wooden wedges + stone maul = 2 rough planks, each carved into 1 plank (a metal saw gives 3).
- Leather rain collector: 60% of the tarp collector's capacity, 4 facings.

### Tools, cooking and survival
- Bone shears: count as scissors (cutting cloth, leather sewing), low durability, repaired with glue.
- Stone mace head without metal tools (Masonry 8). Fits the vanilla one- and two-handed mace assembly.
- Clay cooking pot (1 L) with soup, stew and serving into 2 bowls.
- Tallow-sealed wooden lid for preserving jars (single use, learned like the vanilla recipe).
- Hide glue and a repair recipe that uses more glue than store-bought.
- Tallow-treated twine and a fishing net made with it instead of wire (learned like the vanilla net).
- Leather canteen (0.4 L, cannot be heated).

### General
- Every non-metal substitute is weaker than its metal or store-bought counterpart, and metal items keep working everywhere.
- Custom 3D models and icons for every item, and tiles for the leather rain collector.
- Crafting sounds matched to each action.
- Translations for all 28 game languages.
- Multiplayer compatible: vanilla recipe changes run on server and clients at load time, and skip any recipe another mod has already changed. No game files are replaced.
