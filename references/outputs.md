# Final results

What to make and check for each kind of result. The questions are in [intake.md](intake.md), and nothing else is asked. The Blender file is always included.

| Result | Always |
|---|---|
| Pictures of every side | Eight views, 2400 x 2400 PNG |
| Video going around it | 8 seconds, one turn, shape and loop as picked |
| Video with close-ups or movement | 8 seconds, every movement the object has, then the details that matter most |
| Matching picture | The sharpest front three-quarter photo, unless they named another |
| Cut-out pictures | Transparent PNG, same views and size |
| Exploded view | Still, only parts that can be seen in the photos |
| Spinning view for a website | 36 pictures, 1200 x 1200 |
| Game, website or AR file | GLB, plus USDZ for Apple AR, unless they named a type |
| 3D print file | 3MF in millimeters |

Sizes, frame rate and samples go down only as `project.py fit` says.

## Pictures of every side

- Eight pictures: front, back, left, right, top, bottom, and two three-quarter views from opposite corners. For something that opens, add the open state. Add close-ups they named.
- Use the same distance, lens and size for all, so the pictures can be compared. A lens of 85 mm or longer keeps the sides straight.
- Leave the lights of the plain studio where they are. In a test they lit front, back, left and right almost equally, the top a little brighter and the bottom a little darker. With other lighting, compare the sides first.
- Hide the floor for the bottom view. Check which way up its text should be.
- Default size 2400 x 2400 PNG, named `front.png`, `back.png` and so on, plus one overview sheet.
- Check that each picture shows the side in its name. Left and right mean the object's own left and right, so say so.

## Video going around it

One steady turn, with no zooms. Use the orbit in [studio.md](studio.md) for the whole length. It lasts 8 seconds. To loop, keep the speed constant, skip the easing, and end one step before the first frame. The orbit doesn't show the underside, so add a still of it.

## Video with close-ups or movement

Use the full camera path in [studio.md](studio.md) and the timings in [presets.md](presets.md), shortened to 8 seconds. If too much is packed in, use fewer stops and offer a longer video after delivery.

## Matching picture

Same camera and light as one of their photos. Follow [light-matching.md](light-matching.md).

## Cut-out pictures

Turn on Film Transparent, hide the floor, and save PNG with alpha. Look at the edges on both a dark and a light background. A soft shadow can be a separate picture.

## Files for other programs

- **Game, website, AR:** GLB is the usual choice for websites and many engines, and USDZ for Apple AR. Apply modifiers on a copy, reduce the triangles to the limit, and turn special materials into image textures. Open the exported file again in an empty Blender and compare size, parts and colors.
- **3D print:** 3MF or STL in millimeters. Every solid must be closed, with walls thick enough for the printer. Import it again and check its size.
- Anything not covered here: look up what the target program accepts before building, because it can change how parts are made.

## Every result

Make one quick, small version of each picture or video and look at it before the final render. Show it to the user, but don't wait for an answer. Changing the plan is cheap at that point. Then follow [checks.md](checks.md).
