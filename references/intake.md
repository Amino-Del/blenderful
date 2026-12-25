# The one opening message

Ask everything here in one message, so the user answers once and can go and take photos. Drop every question they have already answered or that doesn't fit the object. Keep the wording short and friendly. They can answer like "1a, 2c, you choose the rest", in their own words, or by naming something that isn't listed.

**Before you send it,** do the read-only part of "This computer" in [checks.md](checks.md). It takes a minute, and then the same message can say what is missing. If something is, ask for the yes to install it here too, with what it is, the version, size and official source.

## The questions

Send these as a numbered list with lettered choices. Mark the choice you would make as "my pick". A pick only counts if the user says "you choose".

1. **Which version?**
   a) One-to-one, with the wear, marks and small flaws in your photos. b) Cleaned up: same shape, parts, markings and detail, without scratches, dirt or molding flaws. c) Both, one-to-one first.
2. **Anything changed from the real one?** a) No. b) Minor, such as a color or some text. c) Bigger: parts, proportions or function. Say what.
3. **What would you like to end up with?** More than one is fine. a) Pictures of every side. b) A video going around it. c) A video with close-ups or movement. d) A file for a game, website, AR, 3D printing or more editing. The Blender file is always included.
4. **What should be around it?** a) Plain white. b) Another plain background. c) Like your photos. Skip this if they only want a file.
5. **How should I work?**
   a) Full team: several agents build separate parts at once and others review. Highest usage.
   b) Lead with helpers: one model builds and calls an agent where it helps. Medium usage.
   c) Solo: no agents. Lowest usage, slower on complex objects.
6. **Do you want independent judging at the end?**
   a) Yes, with blind tests: agents see real photos and renders mixed together. Needs real photos. b) Yes, not blind. c) No, I review it myself.
   If yes: a team of about nine (Max), five (Medium) or two (Small)? Which methods, what matters most, and one round or up to three? The choices are in [judging.md](judging.md).
7. **Which renderer?** a) Blender Cycles: built in, free, and the only one tested with this skill. b) V-Ray: needs a Chaos account, a license and setup at the screen. c) Blender Eevee: quicker, less exact. Or name another one. If it fails here, I switch to the next one that works and tell you.
8. **How much of your computer may I use?** a) Gentle, so you can keep working. b) Full speed.
9. **Where should the files go?** Suggest a folder on this computer that isn't synced, as described below.

Then, in the same message:

- **What to send.** The photos and videos from the closest preset in [presets.md](presets.md), in plain words, plus its filming tips. For furniture, use the list in [furniture.md](furniture.md).
- **Two tape measurements in different directions,** with exactly where each one starts and ends, and a photo of the tape in place. The second one checks the first. Without them, say that sizes will be estimates.
- **What must it get right?** Anything else they have in mind.
- **Hidden areas:** another photo, a labeled guess, or left plain? A labeled guess is my pick.
- For one-to-one or "like your photos": a sheet of plain white paper in one photo, in the same light.
- The one or two questions for their result in [outputs.md](outputs.md), if you already know which result they want.

Explain the difference between the working styles only as far as the lines above. More agents give more separate looks. Don't promise a better or faster result, because nobody has measured that.

For any renderer but Cycles, read [renderers.md](renderers.md) as soon as they pick it, because the license can decide what is possible.

## Afterward

- Write every answer in `job.md` in the user's own words. Never ask one of these again, also not after a break.
- If an answer is missing, use your pick and say so in one line. Ask again only if a wrong guess would waste the build, such as a one-to-one copy with a new color.
- A clickable question tool is fine for one leftover choice. Don't split the opening message into several rounds of it.
- Repeat the plan in two or three sentences, then start on whatever has already arrived.

## Where files go

Use a folder on this computer that no sync service touches: `3d-models/<object>` in the user's home folder. Large files that change all the time get half uploaded, locked or emptied to "online only" by sync services, and that breaks a running render.

- **Windows:** avoid anything under a `OneDrive` folder. Documents, Desktop and Pictures are often there, so look at the real path.
- **Mac:** avoid Desktop and Documents, which iCloud often syncs, and anything under `~/Library/Mobile Documents` or `~/Library/CloudStorage`.
- **Any:** avoid Dropbox, Google Drive, Box and network drives, unless the user insists.

If the photos are in a synced folder, copy them into `refs/` in the project and leave the originals alone. Check that each copy opens at full size, because an "online only" file can be an empty placeholder. If the user wants a backup, copy finished versions out at the end.
