# Presets

The **Ask for** lines are the shot list. They go into `WHAT TO PUT HERE.txt` with `project.py new --shots`, shortened to one line in the Photos and Video upload questions. Never paste them into the chat. Questions inside them are answered by the study agents or by a labeled guess, except those in [intake.md](intake.md).

Pick the closest one, or combine two (a printed box that opens is **Opens** plus **Printed**). If nothing fits, start from **Simple**. The **Video** lines are for a video with close-ups and were written for ten seconds. Use them only if the user chose that kind of video, and shorten every part to 80%, because videos last 8 seconds. Other results are in [outputs.md](outputs.md).

Contents: Simple, Opens, Moving parts, Lights, Screen, Printed, Clear or shiny, Soft, Large, Scene, Character or stylized, Game or print, No references

**Filming tips to pass on, in a sentence or two:** steady light, plain background, no flash. Move slowly around the object at eye level, then again looking down, with each view overlapping the last. Then turn it over. Add close-ups of text, ports and seams, and a ruler or coin in one shot. For matching colors, put a sheet of plain white paper in one photo and turn filters off.

## Simple

Chargers, adapters, mugs, tools.

- **Ask for:** a video showing a 360-degree view of all sides. Optional: close-ups of text or ports.
- **Watch:** edge rounding, the slight bulge of molded plastic, mold seams, depth inside ports.
- **Video:** orbit 5.5 s, then two zooms of about 2.2 s. Go below the object to show the underside.

## Opens

Earbud cases, glasses cases, laptops, lidded boxes.

- **Ask for:** still photos of all sides, closed and open, plus video of all sides including a 360-degree view as it opens and closes. A side-on clip of the hinge helps most. Ask whether it closes by magnet, latch or friction, or work it out from the video and say what you assumed.
- **Watch:** wall thickness, inside surfaces, the lip where halves meet, an even closed gap. Find the true hinge axis. The lid must not pass through the base at any frame.
- **Video:** orbit 4.5 s closed, 3.5 s from one three-quarter angle while it opens and closes, 2 s on the inside or hinge. Start moving the lid only after the camera has settled, and fit the whole open lid in frame. If the underside has markings, offer a slightly longer video.

## Moving parts

Scissors, stands, lamps, buttons, wheels, cables.

- **Ask for:** the 360-degree video, plus a side-on clip of each movement from start to end and back.
- **Watch:** each joint's axis, range and what it carries. Check the extreme positions for overlap.
- **Video:** orbit 5 s, then 2 to 2.5 s per movement. More than two movements need a longer video, so ask.

## Lights

Combine with another preset when something glows, such as a status light.

- **Ask for:** a close-up of the light off and on in dim and normal light, a clip if it blinks or fades, and when it comes on.
- **Watch:** the light sits behind a hole or a thin, slightly cloudy window. Make the part behind it glow, keep it modest, and check it still has color and isn't plain white.
- **Video:** switch it on during an existing shot instead of adding one.

## Screen

Phones, watches, monitors.

- **Ask for:** the 360-degree video with the screen off, a straight-on photo with it on, and the image to display.
- **Watch:** glass sits above the display with its own reflection. Keep the screen dim enough to read.
- **Video:** orbit 5.5 s with the screen on, zooms on the screen and the camera or ports.

## Printed

Packaging, books, cans, labeled bottles.

- **Ask for:** a sharp straight-on photo of every printed panel, plus the 360-degree video. Original artwork if they have it.
- **Watch:** print scale against a measured edge, glare baked into photos, card thickness at folds, foil and gloss.
- **Video:** orbit 6 s, zooms on the front panel and the finest print.

## Clear or shiny

Glass, chrome, jewelry.

- **Ask for:** the 360-degree video, plus stills on a dark background and a light one.
- **Watch:** real wall thickness, liquid as its own surface, bevels that catch light. Settle the lighting before tuning materials. Light gray often shows edges better than white, so offer it. Dark cards on both sides make glass edges stronger but can look heavy on one side.
- **Video:** orbit 6 s, two zooms of 2 s. Expect slower renders and more noise.

## Soft

Shoes, bags, plush, clothing.

- **Ask for:** the 360-degree video, fabric close-ups lit from the side, seams and stitching.
- **Watch:** sagging and seams make the shape, so block those in first. Match weave size to a measured patch.
- **Video:** orbit 6 s, zooms on fabric and seams.

## Large

Furniture, appliances, vehicles. For furniture, also read [furniture.md](furniture.md).

- **Ask for:** a slow walk-around, each side from far back, details, and overall height, width and depth.
- **Watch:** phone lenses distort nearby large objects, so trust measurements over how it looks.
- **Video:** orbit 6 s at 6 to 24 degrees elevation with a 50 mm lens, two zooms of 2 s.

## Scene

Landscapes, rooms, streets.

- **Ask for:** photos or video from the wanted viewpoint, the path the camera should take, time of day, weather, and one known distance or height.
- **Order:** camera path first, then big shapes in plain gray, then light and sky, then detail. Check the gray version from the start, middle and end of the path before adding detail.
- **Watch:** build near, middle and far layers and put detail only where the camera gets close. Use linked copies or geometry-node instances for trees, rocks and grass. Set the camera's far clip beyond the furthest object. Keep the scene within a few kilometers of the origin.
- **Video:** follow the reference path. The white studio and turntable don't apply.
- **Realism test:** compare the skyline and main shapes first, then light, then surfaces.

## Character or stylized

- **Ask for:** front and side views, a style sheet or examples, and the poses it must hold.
- **Watch:** likeness, hands, hair, and bending in extreme poses. Realism advice can pull it off style, so judge against the style sheet.
- **Video:** orbit 6 s, then the main pose or movement.

## Game or print

- **Ask for:** the target engine and its limits, or the printer, material and size.
- **Watch:** triangle and texture limits and normals after export; or closed meshes, thin walls, overhangs and scale. Test in the engine or slicer. Simple decorative prints are fine here. For engineering parts, suggest a CAD tool.
- **Video:** optional.

## No references

- **Ask for:** a sketch, rough size, similar products, colors, materials, and what must be true about it.
- **Watch:** research how such things are made, and confirm a plain rough model before detailing.
- **Realism test:** the realism review only, because there is no real object to compare with.
