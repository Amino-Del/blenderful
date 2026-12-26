# Schedule

The clock starts with `project.py start`, after the user has confirmed the references, and ends when the results are delivered. **Aim for 30 minutes. 45 is the hard stop.** Applies to Full team and Lead with helpers.

| Stage | Name for `stage` | Aim | Last minute | Leaves the stage with |
|---|---|---|---|---|
| 1. Study and rough model | `study` | 0 to 6 | 9 | Reports, sizes, `rough/v01.blend`, studio |
| 2. Agree and scale gate | `gate` | 6 to 8 | 12 | `spec.md`, gate PASS |
| 3. Build parts | `build` | 8 to 15 | 22 | Accepted part files, textures, light |
| 4. Join | `join` | 15 to 17 | 25 | `joined/v01.blend`, gate PASS again |
| 5. Realism test and fixes | `realism` | 17 to 22 | 32 | Fixed version |
| 6. Final check and last fix | `final` | 22 to 24 | 35 | Locked version |
| 7. Final render | `render` | 24 to 28 | 42 | All pictures and frames |
| 8. Check and deliver | `deliver` | 28 to 30 | 45 | Delivered |

Run `project.py stage <name>` when a stage begins and `project.py check` after every agent reply. Its answer has a `do_now` line. Follow it.

**At a stage's last minute,** stop waiting. Use the newest complete file of each agent, write what is missing in `job.md`, and go on. A stage that ends early gives its time to the next one. Never wait for a slow agent when the next stage can begin without it.

## Scale gate, exact

| Check | Limit |
|---|---|
| Overall height, width and depth | each within **1%** of the agreed size |
| Position of every main feature | within **2%** of the object's longest side |
| Second measured length, not used for scaling | within **1%** |

`project.py gate` calculates this. Nobody passes it by judgment, and the limits are never changed for a job.

- **An overall size fails:** nothing starts. The Rough agent sets the failing value to the agreed size, the Gate agent measures again, and the gate runs again.
- **Only a feature fails:** the parts it belongs to wait. All others start.
- **There is no way around a FAIL.** The clock doesn't open the gate either. No part gets detail before it passes, and there is no pass "for now". Correct and measure until it does.
- **A weak reference explains the gap:** it goes in `exceptions` with the photo and the reason. The gate shows it as an exception and the final report names it. "Not enough time" is never a reason.
- **No second length:** the gate can pass, but every size is reported as estimated.
- **The joined model hasn't passed when its time is up:** the script lets the job end on time and marks it. Then "The scale gate has not passed" is the first line of the final report. The realism test waits for this gate too, so the report also says if it didn't run.

The states `checked`, `estimated` and `not established` from `size_check.py` say how far a size can be trusted. They never replace or loosen the gate.

It runs twice: on the rough model, and on the joined one.

## How many agents at once

| | Full team | Lead with helpers |
|---|---|---|
| Wave 1, study | 8 | 4 |
| Gate | 1 | 1 |
| Wave 2, builders | 6 | 3 |
| Wave 2, Texture and Light | 2 | done by the builders |
| Wave 2, Pairs for the test | 1 | 1 |
| **Build team** | **18** | **9** |
| Test team Max / Medium / Small | 9 / 5 / 2 | 9 / 5 / 2 |
| **Most in all** | **27** | **18** |

They can't all run at the same moment, because builders need the study and testers need the model. Everything that can overlap does.

Reviews don't need new agents. Outside, Hidden and Details studied the object and built nothing, so continue their conversations with `SendMessage` for the part reviews, and Video for the delivery check. If they can't be continued, send new ones.

One builder for each part or group of small parts. A body whose sides share edges is one part. Mirrored or repeated parts, such as four legs, are one part. If the object has fewer parts than builders, give the spare builders the areas seen up close, such as joints, edges, hardware and text, as separate files. Only if even that can't be split, send fewer and give the reason to `project.py wave --fewer-because`. Never leave an agent out because you could do its job yourself.

Memory limits how many Blenders run at the same time, not how many agents:

| Memory in the computer | Blenders at once |
|---|---|
| 8 GB or less | 2 |
| 16 GB | 4 |
| 24 GB or more | 6 |

Only one of them may do heavy work, such as a Cycles render or a simulation. The others model and use small gray views. Heavy work goes through `blender_job.py run --heavy`.

## What gets cut when time is short

Always in this order, and always reported:

1. The cleaned-up copy in **Both**, extra exports and extra close-ups. Offer them after delivery.
2. Video settings, in the order `project.py fit` gives.
3. Size of the still pictures, down to 1600 pixels.
4. Parts of the object that no agreed picture shows.

**Never cut:** the scale gate, real wall thickness and edge rounding, material and light matching, wear on a one-to-one copy, the test team the user picked, the final check.

If the video can't fit even at its lowest setting, deliver the pictures and the best video that fits by minute 45. Offer the full-quality video as a render after delivery.

## What makes it look real

Every builder, texture, light and fix agent works to this list:

- Edges rounded as in the photos, never sharp. Real thickness, gaps and seams with depth.
- Color measured from the photos with the room light removed, not guessed.
- Roughness that varies across the surface. Highlights as wide and as soft as in the photos.
- Texture at the right scale and direction. No visible repeats, no two parts with the same pattern.
- Wear where hands, feet and corners cause it, weaker than seems right.
- Small differences between "equal" parts. Contact shadows where it stands.
- The same lens, height and distance as a real photo.

## Effort

Set `effort` on every Agent call if the tool has that field: `high` for Sizes, Materials, Texture, Light, Gate, testers and fixers, `medium` for the rest. Leave `model` unset. If the field isn't there, leave it out and go on without mentioning it.
