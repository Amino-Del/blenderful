# Studio and camera

Use the parts that fit the results in [outputs.md](outputs.md). Still pictures need the scene and camera angles, a plain turn needs only the orbit, and the zooms are for videos with close-ups.

A recipe to build through the Blender MCP. The numbers were tested on Windows with Blender 5.3.1 and Cycles, on a white plastic charger and a dark hinged box. Adjust by eye for other objects.

R is the object's radius: half the diagonal of the box around the whole object, including open positions. C is the center of that box.

Measure only parts that show in the render, not hidden cutting objects.

Put the lights, floor and camera in a collection named `Studio`, and start every name you create with `Studio`, including the world, materials and actions. To rebuild, delete the objects in that collection, then the collection, then unused items with that prefix. Removing the collection alone leaves its objects behind. Hide other lights from the render, not the user's objects, and mention it.

## Scene

- **Engine:** Cycles, unless the user chose another one ([renderers.md](renderers.md)). 48 samples with denoising (albedo and normal passes), noise threshold 0.03. This looked the same as 128 samples in less than half the time. Use 16 samples at half size for previews, and 128 for glass or fine metal.
- **Color:** view transform Standard, look None, exposure 0. AgX and Filmic turn white backgrounds gray.
- **Matching colors:** photo colors include the room light, so a color copied from a photo is only a first value. Render the part in the final studio, compare a flat, evenly lit patch with the target, and adjust the base color in linear values. Repeat up to three times. To make a render look like a particular photo, use [light-matching.md](light-matching.md) first. If a bright color stops improving with its base color near 0.95, the light is the limit. Say so, or raise the light for the whole scene.
- **Textures:** color images use sRGB. Roughness, metalness and normal images use Non-Color.
- **Size:** use what was agreed. If nothing was, 1920 x 1080 at 30 fps for video and 2400 x 2400 for stills. Offer 4K only if wanted.
- **Other plain backgrounds:** change only the color that camera rays see, and check that the edges still stand out. For a dark one, a light behind the object helps. For transparent, see `outputs.md`.
- **Backdrop and light are separate.** In the world shader, use Light Path to give camera rays (and transmission rays, for glass) plain white at strength 1. Combine the two ray outputs with a Maximum node. All other rays see a vertical gray gradient: Texture Coordinate Generated Z, mapped from -1..1 to 0..1, into a Color Ramp with 0.78 at 0, 0.16 at 0.48, 0.30 at 0.62 and 0.80 at 1. The dark horizon keeps white objects visible against white.
- **Floor:** a large plane (about 40 R each way) about 0.001 R below the lowest point, set as a shadow catcher. Leave Film Transparent off. Animate the floor hidden for frames where the camera is below it, or the underside can't be seen.
- **Lights:** four disk area lights aimed at C, hidden from the camera. Power in watts = strength x distance squared, in meters, which keeps the look the same at any object size.

| Light | Azimuth | Elevation | Distance | Diameter | Strength |
|---|---|---|---|---|---|
| Key | -45 | 50 | 5 R | 4 R | 2.6 |
| Fill | 60 | 30 | 6 R | 5 R | 0.9 |
| Back | 180 | 45 | 5 R | 4 R | 1.7 |
| Top | 0 | 89 | 5 R | 4 R | 1.0 |

If the user wants a different scene, build that instead and keep only the camera advice.

## Camera angles

Azimuth 0 looks at the front (camera on -Y), 90 at the object's +X side, 180 at the back. Elevation is degrees above the horizon.

- Direction from target to camera: x = sin(az) cos(el), y = -cos(az) cos(el), z = sin(el)
- Camera rotation (XYZ Euler, no roll): x = 90 - el, y = 0, z = az, in degrees

This stays smooth past straight up, straight down and full turns. Don't use a Track To constraint, which can flip overhead.

Use an 85 mm lens on a 36 mm sensor, or about 50 mm for furniture and vehicles. Set clip start to about 0.01 R, because small objects vanish with the default.

## Camera path

- **Orbit only:** use the orbit below for the whole length and skip everything about zooms.
- **Orbit with close-ups:** scale to the agreed length. As an example, ten seconds with two zooms at 30 fps is orbit frames 1 to 165, then for each zoom about 34 frames moving and 34 holding.
- **Orbit:** start at azimuth -35, a three-quarter front view, and turn a full 360 degrees around C at constant distance. Constant speed, with the first and last 15% of the time eased. Elevation is 14 + 24 sin²(180° x t), where t runs from 0 to 1, so the top shows. The orbit never shows the underside, so make one zoom look up from below (elevation about -30 to -60) whenever the underside has something to show.
- **Distance:** the smallest at which every corner of every part's bounding box stays within 90% of the half-width and half-height, across the whole orbit and all open positions. The object itself will look smaller, about 60 to 70% of the height.
- **Zooms:** aim at a real named part. Ease in and out of the move, then hold with a slow 3 degree drift so it doesn't freeze. Hold for at least half a second. The part's larger side should fill about 45% of the frame.
- **Zoom angle:** look along the direction the part faces, 10 to 15 degrees off straight-on. For text on the top or bottom, find which way its letters point up in world space, or it may appear upside down. From below, az = atan2(up.x, -up.y). From above, az = atan2(-up.x, up.y).
- **Between zooms:** turn the short way. Halfway, be back at the full orbit distance and aimed at C, so the whole object is in frame and the camera never passes through it. Allow more time for a turn of over 60 degrees, which otherwise looks rushed.
- Set location and rotation on every frame.

## Look before rendering

Render small stills at the start, a quarter, half and three quarters of the orbit, the start and end of each hold, and the middle of each move. Check that:

- the object is centered and not cut off, including when open
- nothing blocks a zoom target
- the background is the agreed one wherever it shows, with a soft shadow touching the object if there is a floor
- white parts still have visible edges, and text is readable and the right way up. White plastic reads as light gray up close, about 170 to 200 out of 255, which is expected
