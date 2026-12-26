# The questions, word for word

Send these with `AskUserQuestion`, exactly as written: same order, same wording, same options. Change only what stands in `<angle brackets>`. The tool adds a free-text choice by itself, so the user can always answer something else.

- Skip a question only if the user has already answered it in their own words.
- Don't mark, order or describe an option as better. Don't write "my pick", "recommended" or a comment before or after a question.
- "You choose" counts only when the user picks it. Then decide, and write the choice in `job.md`.
- Send the calls directly after each other. Don't explain, summarize or repeat the answers between them.
- Never ask any of them twice. Never ask about folders, test methods, what matters most, number of rounds or project names. Those are fixed below.

If `AskUserQuestion` can't be loaded, say so in one sentence and ask one question per message, with its options as a short lettered list.

## Call 1: the result

```json
{"questions": [
  {"question": "Which version do you want?", "header": "Version", "multiSelect": false, "options": [
    {"label": "One-to-one", "description": "Copies the real object as your photos show it, including wear, marks and small flaws."},
    {"label": "Cleaned up", "description": "The same shape, parts, markings and level of detail, without scratches, dirt or molding flaws."},
    {"label": "Both", "description": "One-to-one first, then a cleaned-up copy. The copy is made after the first one is delivered."}]},
  {"question": "Do you want anything changed from the real one?", "header": "Changes", "multiSelect": false, "options": [
    {"label": "No changes", "description": "Keep the design as it is."},
    {"label": "Minor changes", "description": "For example a color, some text, a finish or one small feature."},
    {"label": "Bigger changes", "description": "Different parts, proportions or function."}]},
  {"question": "What would you like to end up with? The Blender file is always included.", "header": "Result", "multiSelect": true, "options": [
    {"label": "Pictures of every side", "description": "Still pictures from all around."},
    {"label": "Video going around it", "description": "One steady turn around the model."},
    {"label": "Video with details", "description": "Close-ups, or parts opening and moving."},
    {"label": "File for elsewhere", "description": "For a game, website, AR, 3D printing or more editing."}]},
  {"question": "What should it look like around the model?", "header": "Setting", "multiSelect": false, "options": [
    {"label": "Plain white", "description": "Clean studio look."},
    {"label": "Other plain background", "description": "Dark gray. Type a color or \"transparent\" in the text field for something else."},
    {"label": "Like your photos", "description": "Similar light and surroundings."},
    {"label": "You choose", "description": "I'll pick what suits the object."}]}
]}
```

## Call 2: how to work

```json
{"questions": [
  {"question": "Which team should build it?", "header": "Build team", "multiSelect": false, "options": [
    {"label": "Full team (max)", "description": "18 agents: 8 study at once, 1 checks the scale, then 9 build at once. I only direct and join. With the Max test team that makes 27. Hard stop at 45 minutes."},
    {"label": "Lead with helpers", "description": "9 agents: 4 study at once, 1 checks the scale, then 4 build at once. With the Max test team that makes 18. Hard stop at 45 minutes."},
    {"label": "Solo", "description": "No build agents and no time limit. Slowest."}]},
  {"question": "Which team should test how real it looks? They get real photos and renders in pairs and must spot the render.", "header": "Test team", "multiSelect": false, "options": [
    {"label": "Max", "description": "9 agents: 5 test, 3 fix, 1 tests again."},
    {"label": "Medium", "description": "5 agents: 2 test, 2 fix, 1 tests again."},
    {"label": "Small", "description": "2 agents: 1 tests, 1 fixes."},
    {"label": "None", "description": "No blind test. The build team's own review only."}]},
  {"question": "Which renderer should make the final pictures?", "header": "Renderer", "multiSelect": false, "options": [
    {"label": "Blender Cycles", "description": "Built in, free, realistic."},
    {"label": "V-Ray", "description": "Separate program from Chaos. Needs an account, a license and setup at the screen."},
    {"label": "Blender Eevee", "description": "Built in and quick, less exact light and reflections."},
    {"label": "You choose", "description": "I'll pick what suits the result."}]},
  {"question": "How much of your computer may I use?", "header": "Load", "multiSelect": false, "options": [
    {"label": "Full speed", "description": "Fastest. The computer may feel slow meanwhile."},
    {"label": "Gentle", "description": "You can keep working. The 45-minute stop stays, so final pictures may be smaller."}]}
]}
```

Leave out Renderer and Setting if they only want a file. Leave out Test team if there will be no real photos.

## Install call, only if something is missing

```json
{"questions": [
  {"question": "<Blender and ffmpeg> are missing. Shall I install them?", "header": "Install", "multiSelect": false, "options": [
    {"label": "Yes, do it for me", "description": "<What each is for, version, size, official source, and whether a password or pop-up will appear.>"},
    {"label": "Show me how", "description": "I'll give you the steps and wait."},
    {"label": "Not now", "description": "I'll stop here. Your choices are saved."}]}
]}
```

## Call 3: photos, video and measurements

Run `project.py new` first. It makes the folder and opens it on the screen. The full shot list for the preset goes into the file `WHAT TO PUT HERE.txt` in that folder, not into the chat.

```json
{"questions": [
  {"question": "Where are your reference photos? I opened this folder for them: <full path to refs>. Needed: <one line from the shot list, for example: 6 to 9 photos from all around, plus the underside>.", "header": "Photos", "multiSelect": false, "options": [
    {"label": "In that folder", "description": "I have put them in. Start with these."},
    {"label": "In another folder", "description": "Type the folder in the text field. I'll copy them and leave yours alone."},
    {"label": "Not ready yet", "description": "I'll wait and ask again."},
    {"label": "I have none", "description": "You get a plausible version, not a copy."}]},
  {"question": "Have you uploaded your video? Needed: <one line, for example: one slow walk around the object, then under it>.", "header": "Video upload", "multiSelect": false, "options": [
    {"label": "Yes, in that folder", "description": "I have put it in the same folder."},
    {"label": "Yes, somewhere else", "description": "Type the file or folder in the text field. I'll copy it."},
    {"label": "Not ready yet", "description": "I'll wait and ask again."},
    {"label": "No video", "description": "Photos only."}]},
  {"question": "Do you have two tape measurements in different directions, such as height and width?", "header": "Measurements", "multiSelect": false, "options": [
    {"label": "In measurements.txt", "description": "I filled in the file in that folder."},
    {"label": "In the photos", "description": "The tape can be read in them."},
    {"label": "Only one", "description": "Sizes will be marked as estimated."},
    {"label": "No", "description": "Sizes will be marked as estimated."}]}
]}
```

They can also type the measurements straight into the text field. Add these to the same call when they apply:

```json
{"question": "How should the video run? It lasts 8 seconds.", "header": "Video", "multiSelect": false, "options": [
  {"label": "Wide, loops", "description": "The end joins the start without a jump."},
  {"label": "Upright, loops", "description": "For phones. The end joins the start without a jump."},
  {"label": "Wide, plays once", "description": "Starts and ends slowly."},
  {"label": "Upright, plays once", "description": "For phones. Starts and ends slowly."}]}
```

```json
{"question": "What should change?", "header": "What changes", "multiSelect": true, "options": [
  {"label": "Color", "description": "Type which color in the text field."},
  {"label": "Text or logo", "description": "Type the new text, or put the picture in the folder."},
  {"label": "Finish", "description": "For example matte, glossy or metal."},
  {"label": "A part", "description": "Type which part and how."}]}
```

```json
{"question": "Where will you use the file?", "header": "File", "multiSelect": false, "options": [
  {"label": "Website or game", "description": "GLB file."},
  {"label": "Apple AR", "description": "USDZ file."},
  {"label": "3D printing", "description": "3MF file in millimeters."},
  {"label": "More editing", "description": "Blender file only. Type the program if it's another one."}]}
```

Video belongs to the two video results, What changes to minor or bigger changes, and File to "File for elsewhere". If a call would hold more than four questions, send the rest as one more call.

- **Another folder:** copy the files into `refs`, never move them, and check that each copy opens. If no folder was typed, send only that question again.
- **"Not ready yet":** send only that question again. The clock isn't running, so waiting costs nothing.
- **After the answers,** run `project.py start`, with `--photos` if they said there are photos and `--video` if they said there is a video. If one isn't there, the clock doesn't start. Send that question again. "I have none" together with "No video" is the only way to go on without files, with `--no-references`.
- **Files that can't be opened:** name them in one sentence, with the Photos or Video upload question again. Go on with the good ones if a photo from each main side is there.

## Fixed, never asked

| Decision | Always |
|---|---|
| Folder | A new one each time: `3d-models/<object>-<date>-<time>` in the user's home folder, not in OneDrive or iCloud |
| Test method | Blind pairs, one round, then one final check |
| What matters most | Realism of the whole object |
| Hidden areas | A labeled guess |
| Full team or Lead with helpers | The agent numbers in [schedule.md](schedule.md), 27 at most |
| Scale gate | 1% overall, 2% for main features, 1% for the second length |
| Video length | 8 seconds |
| Missing photo | One short request, without waiting |
