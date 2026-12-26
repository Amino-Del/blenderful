# The realism test

Everything here is fixed. The user has already picked the team in [intake.md](intake.md). Don't ask about method, focus, rounds or number of judges, and don't change them.

**Always:** blind pairs, one round, then fixes, then one final check. A pair is one real photo and one render from the same viewpoint, as two separate files. The tester must say which one is real.

Why pairs: in one finished project, all renders passed as photos when they were shown alone, but the real photo was picked in all six pairs. Pairs find what single images hide. That is one project, so treat it as a good reason and not as proof.

## Who does what

| Team | Testers, all at once | Fixers, all at once | Final tester |
|---|---|---|---|
| **Max, 9** | 5 | 3 | 1, new |
| **Medium, 5** | 2 | 2 | 1, new |
| **Small, 2** | 1 | 1 | You compare before and after, and say it wasn't blind |
| **None** | "Realism review" in [briefs.md](briefs.md), never called blind | The builders | None |

| Tester | Max | Medium | Small |
|---|---|---|---|
| 1 | Front, front three-quarter | Front, one side, top | Front, back, one side, closest detail |
| 2 | Back, back three-quarter | Back, underside, closest detail | |
| 3 | Left, right | | |
| 4 | Top, underside or inside | | |
| 5 | Two close-ups: main material, finest detail | | |

Each tester also gets one **control pair**: a real photo and a deliberately plain render of the same view. A tester who picks the plain render as real isn't counted. If there is no photo of a view, use another real photo of the same zone. Never use a pair without a real photo.

## Clock

| Minute | What |
|---|---|
| 12 to 25 | The Pairs agent prepares the photo halves and cameras |
| 25 to 27 | It renders the joined model, then the testers go out in one message |
| 27 to 29 | Testers |
| 29 to 32 | Fixers |
| 32 to 33 | Fixed parts joined, their views rendered again |
| 33 to 35 | Final tester. Keep each fix that helped, undo each that made it worse. Lock the version |

If an earlier stage ended sooner, all of this moves forward.

## Rules for the pairs

1. Same angle, crop, lens, light and shape. Match brightness first, then focus blur and noise, as in section 5 of [light-matching.md](light-matching.md). If the backgrounds can't match, cut both out onto the same white, also inside holes and handles.
2. Same size and the same command for photo and render, which also removes camera data. Never enlarge only one of them:

```bash
ffmpeg -nostdin -v error -i "in.png" -map_metadata -1 -vf "scale=1200:900,noise=alls=3:allf=t" -q:v 3 "<random name>.jpg"
```

3. The computer picks the names and which one is A: `openssl rand -hex 3`, `sort -R` in bash or zsh, or `Get-Random` in PowerShell.
4. Each tester's files go into a neutral, randomly named folder outside the project. The answer key stays in `work/pairs/key.json` and is never mentioned to a tester.
5. The Pairs agent looks at every pair once. If anything but the object gives the answer away, it fixes that first.

## Counting

- **Is the test valid?** At least four in five* testers must catch the plain control render: 4 of 5 in Max, both in Medium, the one in Small. Otherwise the result is *inconclusive*. Say so, and fix only what the photos confirm.
- **Fooled:** how many counted pairs had the render picked as the real one, for example "3 of 10". Guessing gives about half, so half or more* is the best a render can do here.
- **Not fooled** pairs are the fault list. Sort by how many testers named the same fault, then by how serious it is.
- Say "3 of 10 pairs fooled the testers". Never turn that into "passed", a percentage of realism, or "can't be told apart". Numbers this small are weak, and agents running the same AI model share blind spots.
- Testers aren't perfectly blind. Background text can hint at a 3D project, but it can't tell them which picture is the render. If a tester could tell from anything but the object, drop that pair.
- Read the answers only when all testers have replied or their time is up.

*A starting value that needs testing on real projects.

## Fixes

- Check each fault against the photos first. Drop it if the real photo shows the same thing.
- Each fixer gets different parts or materials, so no two change the same file. The builder of a part never tests it.
- One change at a time, compared with the last version from the same view, undone if it looks worse.
- Worst faults first, stop at minute 32. What is left goes into the final report.

**Agreed changes and cleaned-up versions:** use photos of an equally clean area for the pairs. If there are none, use the realism review and call it not blind. Tell fixers what was changed on purpose. Never tell testers.

**No real photos:** no blind test is possible. Use the realism review.

## Briefs

Copy them word for word. Testers are Explore agents without the block that begins the other briefs, because that would tell them what this is. Never use a fork or an agent that has worked on the project.

**Pairs** (from wave 2 until minute 27, with the usual block)
> Prepare blind pairs for these zones: `<zones from the table>`. Read "Rules for the pairs" in `<skill>/references/judging.md`. For each zone choose the sharpest matching photo or video frame. Set up its camera from `work/sizes/cameras.json`, or by hand on `rough/v01.blend`. Prepare the photo halves now. When `joined/v01.blend` exists, render the other halves at 1200 x 900 through `blender_job.py run --heavy`, plus one plain render without texture or wear for the control. Write the key to `work/pairs/key.json` and list each tester's two files per pair in `work/pairs/lists.md`. Do the front zone first.

**Tester** (2 minutes)
> You are examining pictures of `<plain description of the object>`. Each pair shows it from one viewpoint. One picture is a photo of the real object and one is computer-made. Open only these files with the Read tool, in this order: `<pairs of files>`. Don't open, list or search anything else.
> Decide from the object itself: proportions, edges, seams, how the material catches light, texture, text, wear, contact with the surface. File names, size, compression and background tell you nothing.
> For each pair answer in this form: which one is real, how sure you are from 50 to 100, the place that gave the other one away, what is wrong there, what a real one shows, and how serious it is (high, medium, low). Be harsh and specific. "Too clean" only counts with a place and what is missing.
> Last, say whether anything other than the object gave the answer away.

**Fixer** (3 minutes, with the usual block)
> Fix these faults, worst first: `<fault, place, photo that shows it>`. Work on a copy of `<part or material file>`, version `<n>`. Change one thing at a time, render the same view small, and compare it with the photo and the last version. Undo what looks worse. Don't touch size or position. Save the next version and write what you changed and what is left.

**Final tester:** the Tester brief, with one pair for each fixed fault, in new random order.
