# Judging

Judges look for what gives the model away, and fixers correct it. Tell the user that in one sentence before the first round.

## How to judge

Ask these only when the user wants judging. They belong in the one opening message in [intake.md](intake.md). If they come up later, use one short `AskUserQuestion` call. Leave out any option or question that doesn't fit or is already answered.

**"How big should the judging team be?"** (header `Team size`)

| Option | Description to show |
|---|---|
| Max | About nine agents a round: six test and three fix. Highest usage, and the only size with enough testers for a pass or fail. |
| Medium | About five a round: three test and two fix. Finds faults, but too few for a verdict. |
| Small | About two a round, both mainly fixing. Lowest usage. |

These are choices, with no standard one. The mode doesn't decide the size. If the user names another number, use it.

**"How should the judges look at it?"** (header `Method`, more than one allowed)

| Option | Description to show | Offer it when |
|---|---|---|
| Blind test | They see real photos and renders mixed together and say which is which, without being told. | There will be real photos, and they haven't chosen it or turned it down |
| Model on its own | They see only the model and say what looks unreal. | Always |
| Compare with your photos | They see your photos and the model side by side and list the differences. Not blind. | There will be photos |
| Compare with similar objects | They compare it with real examples found online. Not blind. | It can be looked up (below) |

If they already asked for blind tests, word it "Anything besides the blind test?" and add the option "Blind test only".

**"What matters most?"** (header `Focus`): Everything, Shape and proportions, Color and materials, Small details and text. Swap one for Movement if parts move. Add the answer to the judges' prompt as the thing to look at first, and still cover every side.

**"How many rounds?"** (header `Rounds`): One, or Up to three. More rounds use more, and stop early when nothing serious is left.

If they say "you choose", pick from the object, the result they want and their usage, and say in one line what you picked and why. Before starting, say how many agents that makes in total. Three rounds of Max is up to 27.

**Can it be looked up?** Decide before asking. A product with a known brand or model, or a common thing such as a mug or a bicycle, usually can. Something handmade, custom, private or not yet released can't. If unsure, do one quick search first. If nothing useful turns up, leave the option out.

## What each team does

| Size | Blind test chosen | No blind test | Fixers |
|---|---|---|---|
| Max, about nine | Five judge single images, and one judges pairs | Up to six, each with a side or focus | Three |
| Medium, about five | Two judge single images, and one judges pairs | Up to three, each with several sides | Two |
| Small, about two | One judges single images and one fixes | Two, who each check some parts openly and fix them | Included |

- **Judges and fixers are different agents,** except in Small without a blind test. A judge doesn't fix. A fixer knows the answers, so they never judge blind afterward.
- **If the user wants a blind test with Small,** say that one judge can only give hints, and offer Medium. In a finished project, a single judge called all six images real, renders included.
- **Several methods share the seats.** Run open methods in the first rounds and the blind test in the last, each with a full set of judges. With one round and Max, give the blind test its six seats and do the open comparison yourself. In Medium or Small, ask which one matters more.
- **End on a check.** Fixes made after the last round are untested. If a round is left, use it to test them. If not, report which changes nobody has judged.
- If fewer agents are available at once, run them in batches. Judges in one round must all see the same version.

## Blind and not blind

Keep these apart in the work and in the report.

| Kind | Judges | What the result means |
|---|---|---|
| Blind test | New ones, who never see labels | Whether renders pass as photos. The only result that may be called blind |
| Model on its own | Each with a side or focus | A list of things that look unreal, and a realism score. They know it is a model |
| Side by side with photos or similar objects | Each with a side or focus | A list of differences. No pass rate, and never counted in the blind result |

An agent who has seen a labeled comparison can't judge the blind test later, in this round or another. If several kinds were chosen, run the open ones first, fix what they find, then run the blind test with new judges.

**Agreed changes.** If the version is cleaned up or changed, tell the judges in the open kinds what was changed on purpose, so they don't report it. For a blind test, a clean model beside worn photos gives itself away. Use photos of an equally clean one, or use the model on its own instead. Don't tell blind judges about changes, because that points to the render.

**Similar objects from the web.**

- Search with a plain description of the object. Never upload the user's photos or include their name.
- Prefer photos taken by buyers and reviewers. Shop pictures are often retouched, or are renders themselves.
- Note for each picture whether it shows the same product or only a similar one. A similar one is good for how the material shines, wears and ages. It says nothing about this object's size, text or parts.
- Ask before saving any picture. Keep them in the `work` folder and out of the results.
- Their own photos win when the two disagree.

## First, a matched comparison

Do this before any judges. It asks how the render differs from the photo, which finds wrong shapes. It isn't blind, so never count it in a panel result.

1. Set the camera to match the photo, and the light too if you can ([light-matching.md](light-matching.md)). Prepare the photo, the render, and three to five close-ups cut from the same places, all as separate files.
2. Add one unchanged pair, such as two renders of the same model, to catch false alarms.
3. Ask for proportions, gaps, holes, color and shading, each as "different" or "no difference", with confidence and place. Say that camera and light may differ slightly.
4. For numbers, compare part by part as described in `light-matching.md`.
5. Fix what it finds before spending a round of judges.

In Full team this is the appearance reviewer's job. In Lead with helpers, use one fresh subagent per round. In Solo, do it yourself and start no subagent. If the user chose "Compare with your photos", judges do this comparison in every mode.

In tests, fresh agents found planted faults such as a part 3% too wide and a missing 3 mm hole. The references were clean renders with one obvious fault each, so expect real photos to be harder.

# The blind test

The rest of this file is about the blind test. The rules on who judges, preparing images and fixing also apply to the other kinds.

## Who judges

New subagents each round, as many as the team table gives. Use the Explore type, which didn't receive the user's `CLAUDE.md` in testing. Never use a fork, which inherits this conversation and knows the answers. Don't reuse a judge or an agent that built or reviewed the model, mention the project, or let judges see each other's replies. In every mode, use judges only if the user chose them.

**They are not perfectly blind.** Subagents can still receive background text, a tool list and skill descriptions that hint at a Blender project. In a test, one judge said it expected renders before opening a file. What stays hidden is which images are real, so the real photos and the known fake matter: a judge who calls everything rendered fails the check on real photos. Ask every judge what hinted at the answer, and mention it in the report. If a judge could tell which image was which from anything but the image, discard that verdict.

**Stricter blinding, optional and not tested.** Claude Code can start a separate process without the user's instructions, skills or MCP servers. Ask the user first. Run it in the neutral image folder, and first ask it what it can see. It needs the command line to be signed in. In PowerShell, leave out `< /dev/null` and put `$null |` in front:

```bash
claude -p "<judge prompt>" --safe-mode --tools Read --strict-mcp-config --no-session-persistence --system-prompt "You examine images carefully and answer the question asked." < /dev/null
```

## What each judge sees

Every judge gets a different side or angle to concentrate on, plus a few images that everyone sees. The shared images show whether the panel can tell real from fake at all.

| Images | Who sees them | Why |
|---|---|---|
| One render and one or two comparable real photos of the judge's own side or angle | That judge | Detailed criticism of every side |
| One key render, such as a front three-quarter view | All judges | Several opinions on the same image |
| Two real photos | All judges | Shows whether real photos get called fake |
| One known fake: an older or deliberately plain render | All judges | Shows whether fakes get noticed |

Suggested split for five single-image judges: front, back with ports or hinge, sides, top or bottom with text, and the video. If there is no video, give the fifth judge a close-up of the hardest detail. In Medium, one takes front, top and text, and the other back, sides and bottom.

**Pairs.** One more judge gets a real photo and a render from the same viewpoint, as two separate files named A and B, for up to six viewpoints. The computer picks which is A. They must say which one is real, how sure they are, and what gave it away. This is much harder to pass than single images. In a finished project, renders passed alone but were picked out in all six pairs. Use a judge who has seen none of these images before, and report the pairs separately. Guessing gives about half right. Every image is a separate file. Never put a render beside a real photo in one image.

**Video.** Judges see frames, not motion. Give them a contact sheet of the rendered video and one of the reference video, with the same number of frames, plus a contact sheet of a known-fake movement, such as an early preview with stiff motion. Without that fake, the movement result is inconclusive. This happened in an earlier project, where judges called every clip real.

## Preparing the images

1. Render at the same angle, crop, lens and similar light as the photo. If the backgrounds can't be matched, say in the report that the test was only partly blind. Match brightness first, then focus blur and noise, as in section 5 of `light-matching.md`. Cutting both out onto the same white background, in the same way, also removes background clues. Check the holes too: a scrap of table showing through a handle or ring in the photo gives it away.
2. Give all images the same shape and pixel size, never enlarging one group only. Run every image through the same command, which also removes camera data:

```bash
ffmpeg -nostdin -v error -i "in.png" -map_metadata -1 -vf "scale=1200:900,noise=alls=3:allf=t" -q:v 3 "<random name>.jpg"
```

3. Let the computer pick names and order, because your own choices aren't random: `openssl rand -hex 3` for names, `sort -R` for order (Git Bash or macOS), or `Get-Random` in PowerShell. Give each judge a different order.
4. Copy each judge's images to a neutral folder outside the project, such as a randomly named one in the system's temporary folder. Check with the first judge that it can open them. Keep the answer key in the project folder and never mention it to a judge.
5. Look at the set yourself. If something other than the object gives the answer away, fix it first.

## Prompt for a judge

Use this text and change only the bracketed parts:

> You are examining images of this object: [plain description]. Pay most attention to [side or angle].
>
> Open only these files with the Read tool, in this order. Don't open, list or search anything else, and don't use other tools: [files]
>
> Each image is either real or a computer render, mixed at random. There may be any number of either, so judge each one on its own. [For contact sheets: each image shows frames from one video in order.] Size, compression and file names tell you nothing. Backgrounds and light may differ for innocent reasons, so decide from the object itself: proportions, edges, seams, how the material catches light, texture, text, wear, contact with the surface.
>
> For each image give: real or rendered, your confidence from 50 to 100, the most suspicious place, what is wrong there and what a real one would show, how serious it is (high, medium or low), and what looks convincing. Be harsh and specific, but calling a real photo rendered is as wrong as missing a render. "Too clean" only helps if you say where and what is missing.
>
> Finally, say whether anything other than the images hinted at the answer, and whether it pointed to a particular image.

**For pairs,** replace the third paragraph with: "Each pair shows the object from one viewpoint. One image is a photo and one is a computer render." Then ask which one is real, the confidence from 50 to 100, and what gave the render away.

**For the model on its own, or with no real photos**, don't ask real or rendered. Say that the image is a render, ask for a realism score from 0 to 10, and ask the judge to separate what looks physically wrong from what can't be confirmed. Include the deliberately plain render as a check. If judges don't score it clearly lower, their scores mean little. For stylized work, ask what breaks the agreed style instead.

## Reading the results

Decide the pass rule before sending. Read results only when every judge has replied, because early counts have been misleading. These starting limits are for the five single-image judges in Max and need testing on real projects:

- **The panel is valid** if at least four in five judges catch the known fake and at least 80% of verdicts on real photos are right. Otherwise the result is *inconclusive*: fix the test, not the model.
- **The key render passes** if at most two in five call it rendered and no two judges name the same fault in the same place.
- **The other sides** had one judge each. Treat those verdicts as leads, not votes.

**Medium and Small** have too few judges for a pass. Report the counts and the faults, and call the result a lead. If a judge calls every image real, or every image rendered, their verdicts say nothing about the model. Their remarks may still help.

**Score by difference.** Report the share of renders called rendered, minus the share of real photos called rendered. A hint that reaches every judge raises both numbers, so the difference is fairer than either one.

Say exactly what was counted. "7 of 9 images were called real, each by one judge" is different from "7 of 9 judges". Small counts are weak: 7 of 9 fits a true rate anywhere from about 40% to 97%. Judges running the same AI model can share blind spots, so offer human judges for important work.

## Fixing

1. Sort faults by how many judges named them, then by seriousness.
2. Check each against the references. Judges are sometimes wrong, and faults they also found in real photos are suspect.
3. Save the current version. Give each fixer different parts, so no two change the same file. Tell them the fault, the place, the photo that shows it and the agreed changes. They work in background Blender on their own copy, never through the MCP.
4. Each fix is one change at a time, compared with the last good version from the same viewpoint, and undone if it looks worse. You check each one and join them.
5. Re-render the affected views and, if a round is left, test them with new judges.
6. Stop at a pass, at the agreed number of rounds, or when faults come only from missing references. Keep the best version, which may not be the latest.

For the blind test, report "passed this panel", "did not pass" or "inconclusive", with the counts, both rates and their difference, the remaining faults and the limits above. Report the open kinds separately, under their own names, as faults found and fixed. Never report that the model can't be told apart from the real thing.
