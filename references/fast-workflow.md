# Fast workflow

How to order the work so that nothing waits without a reason. Quality comes first: a stage that fails its check is repeated, however late it is. No run time has been proven, so give the user estimates only from what this job has measured so far.

This applies to every preset. A **Scene** still starts with its camera path and gray shapes, a **Character** with its style sheet, and **No references** with a confirmed rough model. They skip the sizing step unless real sizes matter.

## The schedule

| Stage | Runs at the same time | May go on when |
|---|---|---|
| 1. Opening | Computer check, then the one message in [intake.md](intake.md) | The user has answered |
| 2. References | Copy and open files; index each video; describe each side; list parts | Every file opened, every sheet looked at |
| 3. Size and rough model | **Together:** marks and sizing, and a rough model from the tape lengths | The sizing gate below |
| 4. Parts | Separate parts, textures and flattened labels; each part is reviewed when it is ready | Every part accepted |
| 5. Join and check | Mesh and movement checks; the matched-view review | No serious fault left |
| 6. Materials and light | Colors, wear, the chosen setting | The matched comparison passes |
| 7. Results | Quick small versions, then final renders | The delivery list passes |
| 8. Extras | Judging rounds, a second version, more videos, exports | The user has seen the main result |

Work ahead only on things that stay useful if a size changes by a few percent. Keep every size as a named value in one place, such as `sizes = {"seat_width": 0.450}` at the top of the build script, so a corrected size changes one number and not the whole model.

**Extras wait.** Everything the user chose still gets made. Do it after the main model has passed stage 5, and tell them the order. Don't start studio polish, final frames, wear, exports or judging on a model whose shape can still change.

## Complete video index

A few evenly spaced frames miss short looks at a surface. Run `video_index.py` from [helpers.md](helpers.md) on each clip. It compares every frame and shows the sharpest of each group that looks alike.

It doesn't know what it shows. Look at every sheet and write in `analysis.md`, for each side and part: the best frame with its time, and a state.

- `clear`: sharp and close enough to build from.
- `weak`: visible, but blurred, small, dark or at a flat angle.
- `not found yet`
- `missing`: only if every frame was decoded (exit code 0), every sheet was looked at, a full-size search around the nearest times found nothing, and later the rough model doesn't predict it in any solved view.

Check each label a second time, front against back and left against right above all. In a test, one of 24 clean frames was named wrongly, and it was such a mix-up. Use a fixed feature to decide, not the direction the camera moves.

Then send **one** request for everything missing or weak that matters, with the closest frame and its time. Keep working on parts that don't need it.

## The sizing gate

Follow "Sizes" in [helpers.md](helpers.md). Each size gets its own state. Never give one accuracy figure for the whole model.

| State | Meaning | What you may do |
|---|---|---|
| `checked` | Marks agree, a second tape in another direction agrees within 1%*, and the answer hardly changes without any one photo | Build detail on it |
| `estimated ±x%` | One tape only, or a wider range | Build detail, keep the value easy to change, and tell the user the range |
| `not established` | No solution, marks or tapes disagree, or the range is above 3%* | No detail on parts that depend on it. Ask for the photo or measurement the script names |

A good-looking fit isn't proof. In simulated tests, photos taken from only one side fit well and gave wrong sizes. If every tape is off by the same share, nothing notices, so look at the tape photos.

If sizes can't be solved, for example with one photo, use the tape lengths, call everything else estimated, and go on with that label. Don't keep the user waiting for a perfect solve.

**Then the scale check.** Compare the rough model with these sizes and the table in [modeling.md](modeling.md). Do it again after joining, because parts can shift.

## Independent matched-view review

Do this once on the rough model and once on the joined model, before materials.

1. Run `matched_views.py`. It renders the model from the solved camera of each photo.
2. Give the pictures, the photos and the sizes to a fresh agent who built nothing. Not the build notes, and not your opinion. Use the reviewer brief in [full-team.md](full-team.md), with "shape and fit" as its focus.
3. It lists each fault with the photo, the place and a measured distance. It reports and doesn't fix.
4. Fix, render the same views again, and have what changed checked again.

In **Solo**, do it yourself in a separate pass, start from the photos, and say in the report that the review wasn't independent. Without solved cameras, compare by eye at the same crop and say that too.

If one view is off, suspect that camera or its marks. If several are off the same way, suspect the model.

## Background work

Heavy jobs are renders, simulations, bakes and large booleans. Start them with `blender_job.py` from [helpers.md](helpers.md). It keeps the state on disk, so any session can carry on, and it holds back a second heavy job.

- **One heavy job at a time** is the limit until `measure` has shown on this computer that more is worth it. It allows another job only while each one slows down by less than 25%*. The result goes in `work/heavy_jobs.json`. Use it as `--slots`, and go back to 1 in gentle mode or when memory is short.
- The limit covers one project folder. If the user has another project rendering, wait for it.
- Every build step saves to a new numbered file, under a temporary name first, and renames it when complete. After a break, the last complete file is the truth.
- If the connector to the open Blender stops, continue with background Blender on the last saved file.
- Don't sit and wait for a render. Do the next thing on the list that doesn't need it.

## Effort of each agent

If the Agent tool has an `effort` field (Claude Code 2.1.292 or newer), pass it on every call: `high` for sizing, both reviews and hard shapes, `medium` for builders with a clear brief. Leave `model` unset, so everyone stays on the lead's model.

If a part made at `medium` comes back twice, give it to an agent at `high`. Whether `medium` keeps the quality hasn't been measured.

If the field isn't there, or `CLAUDE_CODE_EFFORT_LEVEL` is set, everyone runs at the session's level. Say so once. Never switch to a weaker model to save time.

## Times

Write the start and end of each stage in `job.md`, and note what each wait was for. [benchmark.md](benchmark.md) says how to compare two runs. Mention the times in the final report as what happened, not as a promise.

*Starting limits from simulated photos and clips. They still need testing on real work.
