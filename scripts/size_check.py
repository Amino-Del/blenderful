"""Work out cameras and real sizes from marks on several photos, and say how far each size can be trusted.

  python size_check.py --marks marks.json --out FOLDER

Writes sizes.json and cameras.json. The input format is in references/helpers.md. NumPy only.
States: checked, estimated (with a range), not established. There is never one accuracy figure for the whole model.
Exit: 0 solved, 2 bad input, 4 unreadable file, 5 sizes not established."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from _shared import arguments, finish, guard, read_json, write_json
import numpy as np

UNITS = {"mm": .001, "cm": .01, "m": 1.0, "in": .0254}
# Starting limits, from simulated photos only
CHECKED_RANGE, WIDE_RANGE, TAPE_LIMIT, LOO_LIMIT, RESTART_LIMIT = .6, 3.0, 1.0, 1.0, .3
RANGE_FACTOR = 1.6                       # the predicted range came out up to this much too small
K_PRIOR = .1                             # lens bending is small on phones; keeps it steady with few marks


def skew(v):
    K = np.zeros(v.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0] = -v[..., 2], v[..., 1], v[..., 2]
    K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -v[..., 0], -v[..., 1], v[..., 0]
    return K


def turn(r):
    angle = np.linalg.norm(r, axis=-1)[..., None, None]; K = skew(r / np.maximum(angle[..., 0], 1e-12))
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def look(azimuth, elevation, distance, target):
    """0 looks at the front (-Y) and 90 at the +X side, which is the object's own left."""
    a, e = np.radians(azimuth), np.radians(np.clip(elevation, -88, 88))
    eye = target + distance * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    z = (target - eye) / distance; x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x)
    R = np.stack([x, np.cross(z, x), z])                     # picture right, picture down, forward
    return R, -R @ eye


def project(state, ci, pi, lens):
    R, t, P, f, k = state; g = lens[ci]
    X = np.einsum("nij,nj->ni", R[ci], P[pi]) + t[ci]; x = X[:, :2] / X[:, 2:]; r2 = (x * x).sum(1, keepdims=True)
    return X, x, r2, f[g][:, None] * (1 + k[g][:, None] * r2) * x


def derivatives(state, ci, pi, lens, sigma):
    R, t, P, f, k = state; X, x, r2, uv = project(state, ci, pi, lens)
    m, nc, n, ng, g = len(ci), len(R), len(P), len(f), lens[ci]; Z = X[:, 2]; o = np.zeros(m); fg, kg = f[g][:, None], k[g][:, None]
    A = fg[:, :, None] * ((1 + kg * r2)[:, :, None] * np.eye(2) + 2 * kg[:, :, None] * x[:, :, None] * x[:, None, :])
    B = np.stack([np.stack([1 / Z, o, -x[:, 0] / Z], 1), np.stack([o, 1 / Z, -x[:, 1] / Z], 1)], 1); JX = A @ B
    J = np.zeros((2 * m + ng, 6 * nc + 3 * n + 2 * ng)); q = np.arange(m)
    for M, base in ((-JX @ skew(X - t[ci]), 6 * ci), (JX, 6 * ci + 3), (JX @ R[ci], 6 * nc + 3 * pi)):
        for r in range(2):
            for c in range(3): J[2 * q + r, base + c] = M[:, r, c]
    by_f, by_k = (1 + kg * r2) * x, fg * r2 * x; base = 6 * nc + 3 * n
    for r in range(2): J[2 * q + r, base + g] = by_f[:, r]; J[2 * q + r, base + ng + g] = by_k[:, r]
    J[2 * m + np.arange(ng), base + ng + np.arange(ng)] = sigma / K_PRIOR
    return J


def errors(state, ci, pi, uv, lens, sigma):
    return np.concatenate([(project(state, ci, pi, lens)[3] - uv).ravel(), state[4] * sigma / K_PRIOR])


def solve(state, ci, pi, uv, lens, sigma, rounds=80):
    """Move cameras, points and lenses until the marks fit. Returns state, errors and derivatives."""
    nc, n, ng = len(state[0]), len(state[2]), len(state[3]); base = 6 * nc + 3 * n; damping = 1e-3
    e = errors(state, ci, pi, uv, lens, sigma); cost = e @ e; J = derivatives(state, ci, pi, lens, sigma)
    for _ in range(rounds):
        A = J.T @ J; D = np.diag(np.diag(A) + 1e-9); slope = J.T @ e; better = False
        for _ in range(10):
            s = np.linalg.solve(A + damping * D, -slope); c = s[:6 * nc].reshape(-1, 6)
            new = (turn(c[:, :3]) @ state[0], state[1] + c[:, 3:], state[2] + s[6 * nc:base].reshape(-1, 3), state[3] + s[base:base + ng], state[4] + s[base + ng:])
            if (new[3] > 200).all():
                e2 = errors(new, ci, pi, uv, lens, sigma); better = np.isfinite(e2).all() and e2 @ e2 < cost
            if better: break
            damping *= 6
        if not better: break
        small = cost - e2 @ e2 < 1e-8 * cost; state, e, cost, damping = new, e2, e2 @ e2, damping / 6
        J = derivatives(state, ci, pi, lens, sigma)
        if small: break
    if not (np.isfinite(J).all() and np.abs(J).max() < 1e12): raise ArithmeticError("the solve ran away")
    if (project(state, ci, pi, lens)[0][:, 2] <= 0).any(): raise ArithmeticError("a point ended up behind a camera")
    return state, e, J


def length(P, ab): return float(np.linalg.norm(P[ab[0]] - P[ab[1]]))


def predicted_range(J, state, e, unknowns, sigma, sizes, tape):
    """Predicted 95% range of each size in percent, from the marks alone."""
    P = state[2]; nc = len(state[0]); variance = max(sigma ** 2, e @ e / max(1, len(e) - unknowns))
    w, U = np.linalg.eigh(J.T @ J); C = (U * np.where(w > 1e-13 * w[-1], 1 / np.maximum(w, 1e-300), 0)) @ U.T * variance; out = {}
    for name, ab in sizes.items():
        g = np.zeros(J.shape[1])
        for (a, b), sign in ((ab, 1), (tape, -1)):
            u = (P[a] - P[b]) / length(P, (a, b)) ** 2 * sign; g[6 * nc + 3 * a:6 * nc + 3 * a + 3] += u; g[6 * nc + 3 * b:6 * nc + 3 * b + 3] -= u
        out[name] = float(196 * np.sqrt(max(0, g @ C @ g)))
    return out


def align(state, scale, guess, ground, across):
    """Put the result in the model's own axes: rough guess first, then level ground and a left-right line if given."""
    R, t, P, f, k = state; Q = P * scale; a, b = Q.mean(0), guess.mean(0)
    U, S, Vt = np.linalg.svd((guess - b).T @ (Q - a)); mirrored = bool(np.linalg.det(U @ Vt) < 0 and S[2] > .02 * S[0])
    flip = -1 if np.linalg.det(U @ Vt) < 0 else 1
    T = U @ np.diag([1, 1, flip]) @ Vt; move = b - T @ a
    if len(ground) >= 3:
        G = (Q @ T.T + move)[ground]; n = np.linalg.svd(G - G.mean(0))[2][-1]; n = n if n[2] > 0 else -n
        axis = np.cross(n, [0, 0, 1.]); s = np.linalg.norm(axis)
        if s > 1e-9: T = turn(axis / s * np.arctan2(s, n[2])) @ T
    if across:
        d = T @ (Q[across[1]] - Q[across[0]]); T = turn(np.array([0, 0, -np.arctan2(d[1], d[0])])) @ T
    if len(ground) >= 3: G = (Q @ T.T)[ground].mean(0); move = -G
    elif across: move = b - T @ a
    return R @ T.T, t * scale - np.einsum("nij,j->ni", R @ T.T, move), Q @ T.T + move, mirrored


def load(path):
    """Read and check the marks file. Everything inside is in meters and pixels."""
    d = read_json(path); bad = []
    try:
        unit = UNITS[d.get("units", "mm")]; photos = list(d["photos"]); points = list(d["points"])
        P = np.array([d["points"][p] for p in points], float) * unit; info = [d["photos"][p] for p in photos]
        lenses = sorted({str(q.get("lens", "main")) for q in info}); lens = np.array([lenses.index(str(q.get("lens", "main"))) for q in info])
        views = np.array([q["view"] for q in info], float); views[:, 2] *= unit
        centers = np.array([[q["width"] / 2, q["height"] / 2] for q in info]); seen = set(); ci, pi, uv = [], [], []
        for photo, point, x, y in d["marks"]:
            if photo not in photos or point not in points: bad.append("unknown name in mark %s, %s" % (photo, point)); continue
            if (photo, point) in seen: bad.append("%s is marked twice in %s" % (point, photo)); continue
            seen.add((photo, point)); c = photos.index(photo)
            if not (0 <= x <= info[c]["width"] and 0 <= y <= info[c]["height"]): bad.append("%s lies outside %s" % (point, photo)); continue
            ci.append(c); pi.append(points.index(point)); uv.append([x - centers[c][0], y - centers[c][1]])
        tapes = [((points.index(q["from"]), points.index(q["to"])), float(q["length"]) * unit) for q in d["tapes"]]
        sizes = {k: (points.index(v[0]), points.index(v[1])) for k, v in d["sizes"].items()}
        ground = [points.index(p) for p in d.get("ground", [])]; across = [points.index(p) for p in d.get("left_right", [])]
        focal = np.array([np.mean([float(q.get("focal35", 26)) / 43.27 * np.hypot(q["width"], q["height"]) for q in info if str(q.get("lens", "main")) == g]) for g in lenses])
    except KeyError as e: finish(2, problem="missing entry or unknown name: %s" % e)
    except (TypeError, ValueError, IndexError) as e: finish(2, problem="wrong value: %s" % e)
    ci, pi = np.array(ci, int), np.array(pi, int); uv = np.array(uv, float).reshape(-1, 2)
    if len(photos) < 3: bad.append("needs at least 3 photos, better 6 to 9 from all around")
    if not tapes: bad.append("needs at least one tape length")
    if any(v <= 0 for _, v in tapes): bad.append("tape lengths must be above 0")
    if across and len(across) != 2: bad.append("left_right needs two points")
    if any(a == b for a, b in list(sizes.values()) + [q[0] for q in tapes]): bad.append("a size or tape uses the same point twice")
    if (views[:, 2] <= 0).any(): bad.append("every view needs a distance above 0")
    for c, name in enumerate(photos):
        if (ci == c).sum() < 5: bad.append("%s has fewer than 5 marks" % name)
    for j, name in enumerate(points):
        if (pi == j).sum() < 2: bad.append("%s is marked in fewer than 2 photos" % name)
    unknowns = 6 * len(photos) + 3 * len(points) + 2 * len(lenses) - 7
    if 2 * len(ci) < unknowns + 4: bad.append("too few marks: %d measurements for %d unknowns" % (2 * len(ci), unknowns))
    if bad: finish(2, problem="; ".join(bad[:12]))
    return dict(photos=photos, points=points, info=info, P=P, lens=lens, lenses=lenses, views=views, ci=ci, pi=pi, uv=uv, tapes=tapes,
                sizes=sizes, ground=ground, across=across, focal=focal, sigma=float(d.get("mark_error_px", 2)), unknowns=unknowns)


def start(m, rng=None):
    """First guess. With rng, a clearly different one, to see whether the answer depends on it."""
    v, P = m["views"].copy(), m["P"].copy(); target = P.mean(0); size = np.ptp(P, 0).max()
    if rng is not None:
        v[:, 0] += rng.normal(0, 10, len(v)); v[:, 1] += rng.normal(0, 6, len(v)); v[:, 2] *= 1 + np.clip(rng.normal(0, .15, len(v)), -.4, .4); P = P + rng.normal(0, .05 * size, P.shape)
    RT = [look(*q, target) for q in v]
    return np.array([r for r, _ in RT]), np.array([t for _, t in RT]), P, m["focal"].copy(), np.zeros(len(m["focal"]))


def measure(state, m):
    scale = m["tapes"][0][1] / length(state[2], m["tapes"][0][0])
    return scale, {k: scale * length(state[2], ab) for k, ab in m["sizes"].items()}


def direction_name(azimuth):
    names = ["front", "front and its own left", "its own left", "back and its own left", "back", "back and its own right", "its own right", "front and its own right"]
    return names[int(((azimuth + 22.5) % 360) // 45)]


def run(m):
    ci, pi, uv, lens, sigma = m["ci"], m["pi"], m["uv"], m["lens"], m["sigma"]; removed = []
    state, e, J = solve(start(m), ci, pi, uv, lens, sigma)
    while len(removed) < 12:                                    # drop a mark only if it is far worse than the rest
        r = np.linalg.norm(e[:2 * len(ci)].reshape(-1, 2), axis=1); w = int(r.argmax())
        if r[w] <= 6 * np.median(r) or r[w] <= 3 * sigma or (pi == pi[w]).sum() <= 2: break
        removed.append({"photo": m["photos"][ci[w]], "point": m["points"][pi[w]], "off_px": round(float(r[w]), 1)})
        q = np.arange(len(ci)) != w; ci, pi, uv = ci[q], pi[q], uv[q]; state, e, J = solve(state, ci, pi, uv, lens, sigma)
    freedom = max(1, 2 * len(ci) - m["unknowns"]); fit = float(np.sqrt(e @ e / freedom) / sigma); scale, sizes = measure(state, m)
    r = np.linalg.norm(e[:2 * len(ci)].reshape(-1, 2), axis=1); per_photo = {p: round(float(np.median(r[ci == c])), 2) for c, p in enumerate(m["photos"]) if (ci == c).any()}
    spread = predicted_range(J, state, e, m["unknowns"], sigma, m["sizes"], m["tapes"][0][0])

    # second length, only useful if it runs in another direction
    tape_off = tape_angle = None
    for ab, real in m["tapes"][1:]:
        off = 100 * abs(scale * length(state[2], ab) / real - 1); tape_off = off if tape_off is None else max(tape_off, off)
        u, v = (state[2][q[0]] - state[2][q[1]] for q in (m["tapes"][0][0], ab))
        angle = float(np.degrees(np.arccos(np.clip(abs(u @ v) / np.linalg.norm(u) / np.linalg.norm(v), 0, 1)))); tape_angle = angle if tape_angle is None else max(tape_angle, angle)
    second_ok = tape_off is not None and tape_off <= TAPE_LIMIT and tape_angle >= 30

    # leave out each photo, then start again from other guesses
    change = {k: 0.0 for k in sizes}; untested = []; restart = 0.0
    for c, photo in enumerate(m["photos"]):
        q = ci != c; counts = np.bincount(pi[q], minlength=len(m["points"])); used = {p for ab in list(m["sizes"].values()) + [m["tapes"][0][0]] for p in ab}
        if any(counts[p] < 2 for p in used) or len(m["photos"]) < 4: untested.append(photo); continue
        q &= counts[pi] >= 2
        try: other = measure(solve(state, ci[q], pi[q], uv[q], lens, sigma, 25)[0], m)[1]
        except (ArithmeticError, np.linalg.LinAlgError): untested.append(photo); continue
        for k in sizes: change[k] = max(change[k], 100 * abs(other[k] / sizes[k] - 1))
    for seed in (1, 2):
        try: other = measure(solve(start(m, np.random.default_rng(seed)), ci, pi, uv, lens, sigma)[0], m)[1]
        except (ArithmeticError, np.linalg.LinAlgError): restart = float("inf"); break
        restart = max([restart] + [100 * abs(other[k] / sizes[k] - 1) for k in sizes])

    R, t, P, mirrored = align(state, scale, m["P"], m["ground"], m["across"])
    eyes = -np.einsum("nji,nj->ni", R, t) - P.mean(0); around = np.sort(np.degrees(np.arctan2(eyes[:, 0], -eyes[:, 1])) % 360)
    gaps = np.diff(np.append(around, around[0] + 360)); g = int(gaps.argmax()); gap, middle = float(gaps[g]), float((around[g] + gaps[g] / 2) % 360)
    share = len(removed) / len(m["ci"]); why, advice = [], []
    if fit > 1.5 or share > .05:
        worst = sorted(per_photo, key=per_photo.get, reverse=True)[:2]; why.append("the marks disagree")
        advice.append("Check the marks in %s first: left and right swapped, a cropped or zoomed photo in the wrong lens group, the outline of a round part marked, or a part that moved" % " and ".join(worst))
    if mirrored: why.append("the result is mirrored against the rough positions"); advice.append("Check left and right, and the rough camera directions")
    if tape_off is not None and tape_off > TAPE_LIMIT: why.append("the tape lengths disagree by %.1f%%" % tape_off); advice.append("Measure both lengths again, with exact end points")
    if restart > WIDE_RANGE: why.append("the answer depends on the starting guess"); advice.append("Improve the rough camera directions, or add photos")
    report = {}
    for k, ab in m["sizes"].items():
        wide = max(spread[k] * RANGE_FACTOR, change[k], restart); reasons = list(why)
        if spread[k] > WIDE_RANGE: reasons.append("the photos don't pin this size down (range %.1f%%)" % spread[k])
        if reasons: report[k] = {"state": "not established", "why": reasons, "rough_mm": round(sizes[k] * 1000, 1)}; continue
        missing = []
        if not second_ok: missing.append("no second tape length in another direction" if tape_off is None or tape_angle < 30 else "the second tape is off")
        if spread[k] > CHECKED_RANGE: missing.append("predicted range %.2f%%" % spread[k])
        if change[k] > LOO_LIMIT: missing.append("leaving out a photo changes it by %.1f%%" % change[k])
        if untested: missing.append("couldn't test without %s" % ", ".join(untested[:3]))
        if restart > RESTART_LIMIT: missing.append("another starting guess changes it by %.1f%%" % restart)
        report[k] = {"state": "estimated" if missing else "checked", "mm": round(sizes[k] * 1000, 1), "range_percent": round(max(wide, .1), 1), **({"why": missing} if missing else {})}
    states = [q["state"] for q in report.values()]
    if "checked" not in states or len(set(states)) > 1:
        if gap > 75: advice.append("Add a photo that shows the %s. That is the widest gap between views (%d degrees)" % (direction_name(middle), gap))
        if not second_ok and tape_off is None: advice.append("Measure a second length that runs in another direction")
        few = [p for j, p in enumerate(m["points"]) if (pi == j).sum() < 3]
        if few: advice.append("Mark these in a third photo: " + ", ".join(few[:8]))
    bend = np.abs(state[4][lens[ci]] * state[3][lens[ci]] * (project(state, ci, pi, lens)[2][:, 0] ** 1.5))
    cameras = {p: {"file": m["info"][c].get("file"), "width": m["info"][c]["width"], "height": m["info"][c]["height"], "focal_px": float(state[3][lens[c]]), "bend": float(state[4][lens[c]]),
                   "bend_px": round(float(bend[ci == c].max()), 1) if (ci == c).any() else None, "rotation": R[c].tolist(), "move_m": t[c].tolist()} for c, p in enumerate(m["photos"])}
    usable = all(s != "not established" for s in states)
    return usable, report, cameras, dict(points_mm={p: (P[j] * 1000).round(2).tolist() for j, p in enumerate(m["points"])}, advice=advice, removed_marks=removed,
        checks=dict(fit=round(fit, 2), photo_error_px=per_photo, second_tape_off_percent=None if tape_off is None else round(tape_off, 2), restart_change_percent=None if not np.isfinite(restart) else round(restart, 2), widest_gap_degrees=round(gap)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--marks", required=True); ap.add_argument("--out", required=True); a = ap.parse_args(arguments())
    m = load(os.path.abspath(a.marks)); out = os.path.abspath(a.out); note = "If every tape is wrong by the same share, nothing here can notice it."
    if not m["sizes"]: finish(2, problem="list at least one size to report")
    target = os.path.join(out, "sizes.json"); cameras_file = os.path.join(out, "cameras.json")
    try: usable, report, cameras, more = run(m)
    except (ArithmeticError, np.linalg.LinAlgError) as e:
        report = {k: {"state": "not established", "why": ["no solution: %s" % e]} for k in m["sizes"]}
        write_json(target, {"sizes": report, "note": note})
        if os.path.exists(cameras_file): os.replace(cameras_file, cameras_file + ".old")      # never leave cameras from an earlier solve beside a failed one
        finish(5, sizes=report, advice=["Check the rough camera directions, the lens groups and left and right"], file=target)
    write_json(target, {"sizes": report, "note": note, **more}); write_json(cameras_file, {"usable": usable, "photos": cameras})
    finish(0 if usable else 5, sizes=report, advice=more["advice"], checks=more["checks"], file=target, cameras=cameras_file, note=note)


if __name__ == "__main__": guard(main)
