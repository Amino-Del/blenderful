# Furniture

The Outside agent and the builders read this for chairs, tables, shelves, beds and the like. It adds to the **Large** preset in [presets.md](presets.md), and nothing here applies to other objects.

## Shot list for `WHAT TO PUT HERE.txt`

- Six to nine full photos from all around, at about seat or table height and from a little above. Same phone lens for all, no zoom, no crop. Step back instead of using the wide lens.
- One photo straight down, one of the underside and one of the back. Tip light furniture over, or hold the phone below the seat.
- A slow video all the way around, then under the seat. Pause for a second on each joint.
- Two tape lengths in different directions, such as overall height and the width across the back, with a photo of each end of the tape. Longer is better than shorter.
- Don't move the furniture, cushions or drawers between photos. Say which side is its own left, as if sitting in it.

## Study

- List every part: legs, rails, stretchers, seat, back, spindles, arms, feet, fasteners. Give each a name with its side, such as `leg_FL` for front left. Left and right are the furniture's own.
- Look for what differs between "equal" parts. Old furniture is rarely symmetrical. Model a real difference, and write down which parts you treat as mirrored.
- Note how parts meet: a leg may go into the seat, end below it or show through on top. The underside usually answers this.
- Mark for each part whether the round shape is turned (changes along its length), a plain rod or a tapered one.

## Marks for sizing

Use corners and joints you can find again: the corner of a seat, where a stretcher's center line meets a leg, the end of a rail. Don't mark the outline of a round leg, because it is a different place on the wood in every photo. On rounded or worn corners, mark where the two straight edges would meet, and raise `mark_error_px`. The steps are in [helpers.md](helpers.md).

## Build

The parts for separate builders are usually: seat, front legs with their stretchers, back legs or posts, back rails and spindles, arms, and joints with hardware. Legs that are turned the same way are one job.

1. Rough model: seat, legs, back and rails as plain solids from the tape lengths. Leg angle first, because it moves every joint.
2. Then thickness and taper of each part, joints, edge rounding, and only then grain, wear and hardware.
3. Wood grain runs along each part and shows end grain on cut ends. Two parts never have the same grain. Shift the texture for each.
4. Upholstery sags where people sit. Block that in with the shape.

## Check

All feet touch the floor, or the wobble is real. No part floats or runs through another except at a joint. Seat height, overall height, width and depth pass the scale gate. Look at the underside and the back as carefully as the front.
