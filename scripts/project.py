"""Fixed steps of a job: new folder, reference check, clock, agent waves, scale gate, render settings.

  new    --object NAME [--shots TEXT]                make a new project folder and open refs
  start  --project P --mode full|helpers|solo [--photos] [--video] [--no-references] [--resume-at STAGE]
  wave   --project P --number 1|2 --agents N
  stage  --project P NAME                            study gate build join realism final render deliver
  check  --project P                                 where the job is, and what to do now
  gate   --project P [--file work/gate.json]         PASS or FAIL, by number
  fit    --project P --seconds S [--stills N] [--video-seconds 8]

Exit: 0 fine, 2 bad input or refused, 4 unreadable file, 5 gate failed or over the time."""
import argparse, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from _shared import finish, guard, read_json, write_json

STAGES = [("study", 9), ("gate", 12), ("build", 22), ("join", 25), ("realism", 32), ("final", 35), ("render", 42), ("deliver", 45)]
LAST = dict(STAGES); HARD_STOP = 45
OVERALL, FEATURE, SECOND = 1.0, 2.0, 1.0                    # the scale gate, in percent. Never changed for a job
LEAST = {("full", 1): 8, ("helpers", 1): 4, ("full", 2): 8, ("helpers", 2): 3}
PHOTOS = (".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff", ".dng"); VIDEOS = (".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm")
NEXT = {"study": "Collect the reports into spec.md, then send the Gate agent and run stage gate", "gate": "Run gate. Send builders for every part that passed, in one message, then run stage build",
        "build": "Review each part as it arrives. When all are in, run stage join", "join": "Join, measure the gate again, save joined/v01.blend, then run stage realism",
        "realism": "Send the test team in one message, then the fixers. Then run stage final", "final": "One final check, one last fix, lock the file, then run stage render",
        "render": "Run fit, freeze the file and render. Then run stage deliver", "deliver": "Send the Delivery agent, then hand over the results"}


def synced(path):
    p = os.path.realpath(path).replace("\\", "/").lower()
    return any(w in p for w in ("/onedrive", "/dropbox", "/google drive", "/googledrive", "/library/mobile documents", "/library/cloudstorage", "/icloud"))


def state_of(project):
    path = os.path.join(os.path.abspath(project), "work", "clock.json")
    if not os.path.isfile(path): finish(2, problem="the clock hasn't started. Run start first")
    return path, read_json(path)


def minutes(s): return (time.time() - s["started"]) / 60


def note(project, text):
    with open(os.path.join(os.path.abspath(project), "job.md"), "a", encoding="utf-8") as f: f.write(text + "\n")


def new(a):
    name = re.sub(r"[^\w]+", "-", a.object.strip().lower()).strip("-")[:40] or "object"; parent = os.path.abspath(os.path.expanduser(a.parent))
    if synced(parent): finish(2, problem="that folder is synced online: " + parent)
    base = os.path.join(parent, "%s-%s" % (name, time.strftime("%Y%m%d-%H%M"))); project = base; n = 2
    while os.path.exists(project): project = "%s-%d" % (base, n); n += 1
    for d in ("refs", "analysis", "rough", "parts", "materials", "studio", "reviews", "joined", "results", "work"): os.makedirs(os.path.join(project, d))
    refs = os.path.join(project, "refs")
    with open(os.path.join(refs, "WHAT TO PUT HERE.txt"), "w", encoding="utf-8") as f:
        f.write((a.shots or "6 to 9 sharp photos from all around, top and underside.\nOne slow video all the way around.\nClose-ups of small details.").replace("\\n", "\n") + "\n\nSame lens for all photos, no zoom, no crop, steady light, no flash.\nDon't move the object between photos.\n")
    with open(os.path.join(refs, "measurements.txt"), "w", encoding="utf-8") as f:
        f.write("Two lengths in different directions. Say exactly where each one starts and ends.\n\n1. From ... to ... :        mm / cm / in\n2. From ... to ... :        mm / cm / in\n")
    note(project, "# %s\n\nNotes for this job only. Started %s.\n\n## Choices\n\n## Log\n" % (a.object, time.strftime("%Y-%m-%d %H:%M")))
    if not a.no_open:
        try:
            if os.name == "nt": os.startfile(refs)
            else: subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", refs], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError: pass
    finish(0, project=project, refs=refs, do_now="Send call 3 with this refs path")


def start(a):
    project = os.path.abspath(a.project); refs = os.path.join(project, "refs"); photos, videos, empty = [], [], []
    if not os.path.isdir(refs): finish(2, problem="no refs folder in " + project)
    for folder, _, files in os.walk(refs):
        for f in files:
            kind = photos if f.lower().endswith(PHOTOS) else videos if f.lower().endswith(VIDEOS) else None
            if kind is not None and not f.startswith("."): (kind if os.path.getsize(os.path.join(folder, f)) else empty).append(f)
    missing = [w for w, said, found in (("Photos", a.photos, photos), ("Video upload", a.video, videos)) if said and not found]
    if not photos and not videos and not a.no_references: missing = missing or ["Photos", "Video upload"]
    if missing: finish(2, problem="nothing found in refs for: " + ", ".join(missing), empty_files=empty, do_now="The clock has not started. Send only these questions again: " + ", ".join(missing))
    path = os.path.join(project, "work", "clock.json")
    if os.path.exists(path):
        if not a.resume_at: finish(2, problem="the clock is already running. Use check")
        os.replace(path, os.path.join(project, "work", "clock-until-%s.json" % time.strftime("%Y%m%d-%H%M%S"))); note(project, "- new clock, because the user asked to continue this project")
    if a.resume_at and a.resume_at != "study":               # earlier work counts as done, but the gate must still be measured
        names = [n for n, _ in STAGES]; i = names.index(a.resume_at); done = {"1": "earlier work", **({"2": "earlier work"} if i > names.index("build") else {})}
        write_json(path, {"started": time.time() - STAGES[i - 1][1] * 60, "mode": a.mode, "stage": a.resume_at, "waves": done, "log": [[a.resume_at, STAGES[i - 1][1]]], "photos": len(photos), "videos": len(videos), "resumed": True})
        note(project, "- resumed at %s, clock set to minute %d" % (a.resume_at, STAGES[i - 1][1])); finish(0, stage=a.resume_at, minute=STAGES[i - 1][1], do_now="Send a Gate agent for the current model now, then run gate")
    write_json(path, {"started": time.time(), "mode": a.mode, "stage": "study", "waves": {}, "log": [["study", 0]], "photos": len(photos), "videos": len(videos)})
    n = LEAST.get((a.mode, 1)); note(project, "- 0:00 started, %s, %d photos, %d videos" % (a.mode, len(photos), len(videos)))
    finish(0, photos=len(photos), videos=len(videos), empty_files=empty, do_now="Send all %d wave 1 agents in ONE message now, before anything else" % n if n else "Solo: work through the stages yourself. No time limit")


def wave(a):
    path, s = state_of(a.project); least = LEAST.get((s["mode"], a.number))
    if least is None: finish(2, problem="no agent waves in this mode")
    if a.agents < least and not a.fewer_because: finish(2, problem="wave %d needs at least %d agents in this mode, not %d" % (a.number, least, a.agents), do_now="Send the missing agents now")
    s["waves"][str(a.number)] = {"agents": a.agents, "minute": round(minutes(s), 1), "fewer_because": a.fewer_because}; write_json(path, s)
    note(a.project, "- %.1f wave %d: %d agents%s" % (minutes(s), a.number, a.agents, ", fewer because " + a.fewer_because if a.fewer_because else "")); finish(0, minute=round(minutes(s), 1))


def stage(a):
    path, s = state_of(a.project); names = [n for n, _ in STAGES]
    if s["mode"] != "solo":
        if a.name != "study" and "1" not in s["waves"]: finish(2, problem="wave 1 was never sent", do_now="Send the wave 1 agents in one message")
        if names.index(a.name) >= names.index("join") and "2" not in s["waves"]: finish(2, problem="wave 2 was never sent", do_now="Send the builders in one message")
    at = names.index(a.name); held = None
    if at in (names.index("build"), names.index("join")) and s.get("gate") not in ("PASS", "PARTIAL"): held = "the scale gate hasn't passed for any part"
    if at in (names.index("realism"), names.index("final")) and not (s.get("gate") == "PASS" and s.get("gate_at") == "joined"): held = "the joined model hasn't passed the scale gate"
    if held and (s["mode"] == "solo" or at < names.index("realism") or minutes(s) < STAGES[at][1]): finish(2, problem=held, do_now="Correct the sizes that fail, measure again and run gate. Don't go on without it")
    if at >= names.index("realism") and not (s.get("gate") == "PASS" and s.get("gate_at") == "joined"): s["gate_not_passed"] = True; note(a.project, "- THE SCALE GATE HAS NOT PASSED. This must be the first line of the final report")
    s["stage"] = a.name; s["log"].append([a.name, round(minutes(s), 1)]); write_json(path, s); note(a.project, "- %.1f stage %s" % (minutes(s), a.name)); report(s)


def report(s):
    t = minutes(s); last = LAST[s["stage"]]
    if s["mode"] == "solo": finish(0, stage=s["stage"], minute=round(t, 1), do_now=NEXT[s["stage"]])
    if t >= HARD_STOP: finish(5, stage=s["stage"], minute=round(t, 1), do_now="HARD STOP. Deliver the newest complete files now and say what is missing")
    due = next(n for n, m in STAGES if t < m); late = LAST[due] > last
    todo = "This stage is over its last minute. Use the newest complete files and run stage %s now" % due if late else NEXT[s["stage"]]
    joined_ok = s.get("gate") == "PASS" and s.get("gate_at") == "joined"
    if s["stage"] == "gate" and late and s.get("gate") not in ("PASS", "PARTIAL"): todo = "The scale gate hasn't passed. Correct the failing sizes, measure and run gate again. Nothing else starts"
    if s["stage"] in ("join", "realism") and not joined_ok: todo = "Measure the joined model and run gate. Correct what fails until it passes" if t < LAST["final"] else "The joined model never passed the scale gate. Run stage render, and say so first in the final report"
    if s["stage"] == "study" and "1" not in s["waves"]: todo = "Send the wave 1 agents in ONE message now"
    finish(5 if late else 0, stage=s["stage"], minute=round(t, 1), stage_ends_at=last, minutes_left_in_stage=round(last - t, 1), minutes_to_hard_stop=round(HARD_STOP - t, 1), gate=s.get("gate"), gate_not_passed=s.get("gate_not_passed", False), do_now=todo)


def gate(a):
    path, s = state_of(a.project); d = read_json(os.path.join(os.path.abspath(a.project), a.file)); rows = []; excused = {e["name"]: e["reason"] for e in d.get("exceptions", []) if e.get("reason")}
    try:
        overall = d["overall"]; longest = max(float(q["reference_mm"]) for q in overall)
        if not {q["name"] for q in overall} >= {"height", "width", "depth"}: finish(2, problem="overall needs height, width and depth")
        def add(kind, name, part, off, limit): rows.append({"check": kind, "name": name, "part": part, "off_percent": round(off, 2), "limit": limit, "result": "PASS" if off <= limit else "EXCEPTION" if name in excused else "FAIL"})
        if any(len(q[k]) != 3 for q in d["features"] for k in ("reference_mm", "model_mm")): finish(2, problem="every feature needs three numbers: x, y and z")
        for q in overall: add("overall", q["name"], None, 100 * abs(float(q["model_mm"]) / float(q["reference_mm"]) - 1), OVERALL)
        for q in d["features"]: add("feature", q["name"], q["part"], 100 * sum((float(m) - float(r)) ** 2 for m, r in zip(q["model_mm"], q["reference_mm"])) ** .5 / longest, FEATURE)
        second = d.get("second_length")
        if second: add("second length", second["name"], None, 100 * abs(float(second["model_mm"]) / float(second["reference_mm"]) - 1), SECOND)
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as e: finish(2, problem="gate.json is incomplete: %s %s" % (type(e).__name__, e))
    if not d["features"]: finish(2, problem="list every main feature")
    failed = [r for r in rows if r["result"] == "FAIL"]; whole = [r for r in failed if r["part"] is None]; parts = sorted({q["part"] for q in d["features"]}); waiting = parts if whole else sorted({r["part"] for r in failed})
    s["gate_runs"] = s.get("gate_runs", 0) + 1; joined = STAGES.index((s["stage"], LAST[s["stage"]])) >= 3; result = "PASS" if not failed else "FAIL" if len(waiting) == len(parts) else "PARTIAL"
    s["gate"] = result; s["gate_at"] = "joined" if joined else "rough"
    if result == "PASS" and joined: s.pop("gate_not_passed", None)
    write_json(path, s)
    note(a.project, "- %.1f scale gate %s: %s" % (minutes(s), result, "; ".join("%s %s%% (limit %s%%) %s" % (r["name"], r["off_percent"], r["limit"], r["result"]) for r in rows)))
    todo = {"PASS": "Go on with every part", "PARTIAL": "Start the parts in may_start now. Correct the others, measure and run gate again", "FAIL": "Nothing starts. Correct the sizes that fail, measure and run gate again"}[result]
    finish(0 if result == "PASS" else 5, gate=result, may_start=[p for p in parts if p not in waiting], waiting=waiting, checks=rows, exceptions=excused, sizes="checked against a second length" if second else "estimated, because there is no second length", do_now=todo)


def fit(a):
    """Highest settings that fit into the time left for rendering, from one 1920 x 1080 frame at 48 samples. An estimate."""
    _, s = state_of(a.project); left = 1e9 if s["mode"] == "solo" else (LAST["render"] - minutes(s)) * 60
    fixed = min(.6, a.seconds / 2); cost = lambda pixels, samples: fixed + (a.seconds - fixed) * pixels / (1920 * 1080) * samples / 48; choice = None
    videos = [(1920, 1080, 30, 48), (1920, 1080, 24, 48), (1920, 1080, 24, 32), (1920, 1080, 24, 24), (1600, 900, 24, 24), (1280, 720, 24, 24)] if a.video_seconds else [None]
    for v in videos:                                         # video settings go down before the still pictures do
        for side in ((2400, 2000, 1600) if v == videos[-1] else (2400,)) if a.stills else (0,):
            need = 1.2 * (a.stills * cost(side * side, 48) + (a.video_seconds * v[2] * cost(v[0] * v[1], v[3]) if v else 0))
            choice = {"stills": {"count": a.stills, "pixels": side, "samples": 48} if a.stills else None, "video": {"width": v[0], "height": v[1], "fps": v[2], "samples": v[3], "frames": round(a.video_seconds * v[2])} if v else None, "estimated_seconds": round(need), "seconds_left": round(left) if left < 1e8 else None}
            if need <= left: finish(0, fits=True, **choice, do_now="Render with these settings. Swap width and height for an upright video")
    finish(5, fits=False, **choice, do_now="Render the stills first, then as much video as fits. Offer the full video after delivery")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="what", required=True); p = {k: sub.add_parser(k) for k in ("new", "start", "wave", "stage", "check", "gate", "fit")}
    for k, q in p.items():
        if k != "new": q.add_argument("--project", required=True)
    p["new"].add_argument("--object", required=True); p["new"].add_argument("--shots"); p["new"].add_argument("--parent", default="~/3d-models"); p["new"].add_argument("--no-open", action="store_true")
    p["start"].add_argument("--mode", choices=("full", "helpers", "solo"), required=True); p["start"].add_argument("--photos", action="store_true"); p["start"].add_argument("--video", action="store_true"); p["start"].add_argument("--no-references", action="store_true"); p["start"].add_argument("--resume-at", choices=[n for n, _ in STAGES])
    p["wave"].add_argument("--number", type=int, choices=(1, 2), required=True); p["wave"].add_argument("--agents", type=int, required=True); p["wave"].add_argument("--fewer-because")
    p["stage"].add_argument("name", choices=[n for n, _ in STAGES]); p["gate"].add_argument("--file", default=os.path.join("work", "gate.json"))
    p["fit"].add_argument("--seconds", type=float, required=True); p["fit"].add_argument("--stills", type=int, default=0); p["fit"].add_argument("--video-seconds", type=float, default=0); a = ap.parse_args(sys.argv[1:])
    if a.what == "check": report(state_of(a.project)[1])
    {"new": new, "start": start, "wave": wave, "stage": stage, "gate": gate, "fit": fit}[a.what](a)


if __name__ == "__main__": guard(main)
