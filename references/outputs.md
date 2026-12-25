# Final results

What to ask, make and check for each kind of result. The user can pick several, or describe something that isn't listed. The Blender file is always included.

Ask only the questions for the results they picked, in one message, and offer to choose the rest yourself. Write the answers in `job.md`.

| Result | Ask |
|---|---|
| Pictures of every side | Any extra angles or close-ups? Any needed size or shape, such as square? |
| Video going around it | How long, and wide or upright? Should it loop? |
| Video with close-ups or movement | Which details or movements, how long, and wide or upright? |
| Matching picture | Which photo should it match? |
| Cut-out pictures | Transparent or plain color? Any needed size? |
| Exploded view | Still or animated? Real inner parts, or only the outer ones they can show? |
| Spinning view for a website | How many pictures (24 to 36 is usual), and what size? |
| Game, website or AR file | Which program or site, which file type, any size limit? |
| 3D print file | Printer, material and size? For show, or must it hold a load? |
| Editing file only | What will they change, and in which program? |

**If they say "you choose",** suggest one that fits the object and why, in a sentence. Something that opens or moves suits a video of that movement. A plain object suits pictures of every side. With no hint at all, make the pictures of every side and offer a video afterward.

## Pictures of every side

- Eight pictures: front, back, left, right, top, bottom, and two three-quarter views from opposite corners. For something that opens, add the open state. Add the close-ups they asked for.
- Use the same distance, lens and size for all, so the pictures can be compared. A lens of 85 mm or longer keeps the sides straight.
- Leave the lights of the plain studio where they are. In a test they lit front, back, left and right almost equally, the top a little brighter and the bottom a little darker. With other lighting, compare the sides first.
- Hide the floor for the bottom view. Check which way up its text should be.
- Default size 2400 x 2400 PNG, named `front.png`, `back.png` and so on, plus one overview sheet.
- Check that each picture shows the side in its name. Left and right mean the object's own left and right, so say so.

## Video going around it

One steady turn, with no zooms. Use the orbit in [studio.md](studio.md) for the whole length. Around 8 to 12 seconds is comfortable for a full turn. To loop, keep the speed constant, skip the easing, and end one step before the first frame. The orbit doesn't show the underside, so offer a second, lower turn or a still if the underside matters.

## Video with close-ups or movement

Use the full camera path in [studio.md](studio.md) and the timings in [presets.md](presets.md), scaled to the agreed length. Show only the details and movements they chose. If too much is packed in, suggest a longer video or fewer stops.

## Matching picture

Same camera and light as one of their photos. Follow [light-matching.md](light-matching.md).

## Cut-out pictures

Turn on Film Transparent, hide the floor, and save PNG with alpha. Look at the edges on both a dark and a light background. A soft shadow can be a separate picture.

## Files for other programs

- **Game, website, AR:** GLB is the usual choice for websites and many engines, and USDZ for Apple AR. Apply modifiers on a copy, reduce the triangles to the limit, and turn special materials into image textures. Open the exported file again in an empty Blender and compare size, parts and colors.
- **3D print:** 3MF or STL in millimeters. Every solid must be closed, with walls thick enough for the printer. Import it again and check its size.
- Anything not covered here: look up what the target program accepts before building, because it can change how parts are made.

## Every result

Make one quick, small version of each picture or video and show it before the final render. Changing the plan is cheap at that point. Then follow [checks.md](checks.md).
