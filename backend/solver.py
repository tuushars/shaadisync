"""Deterministic seeded constraint solver for wedding guest assignments."""
import random
from collections import defaultdict

def solve(payload):
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object.")
    guests = payload.get("guests", [])
    tables = payload.get("tables", [])
    previous = payload.get("previous", {}) or {}
    pairs = payload.get("separations", [])
    if not isinstance(guests, list) or not isinstance(tables, list) or not isinstance(previous, dict) or not isinstance(pairs, list):
        raise ValueError("Expected guest, table and separation lists and a previous assignment object.")
    if len(pairs) > 5000:
        raise ValueError("Maximum 5000 separation rules.")
    if not guests or not tables:
        raise ValueError("Add guests and tables before optimizing.")
    if len(guests) > 1000 or len(tables) > 150:
        raise ValueError("Maximum 1000 guests and 150 tables.")
    for item in guests + tables:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"] or len(item["id"]) > 128:
            raise ValueError("Every guest and table needs a unique non-empty string ID (up to 128 characters).")
    for t in tables:
        if type(t.get("capacity")) is not int or not 1 <= t["capacity"] <= 100:
            raise ValueError("Table capacities must be integers from 1 to 100.")
    for g in guests:
        if not isinstance(g.get("family", ""), str) or len(g.get("family", "")) > 256:
            raise ValueError("Family identifier must be text up to 256 characters.")
        if any(not isinstance(g.get(k, False), bool) for k in ("wheelchair", "senior")):
            raise ValueError("Guest seating requirements must be boolean.")
    if any(not isinstance(t.get(k, False), bool) for t in tables for k in ("warm", "accessible")):
        raise ValueError("Table attributes must be boolean.")
    if any(not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(x,str) for x in pair) for pair in pairs):
        raise ValueError("Each separation must contain two guest IDs.")
    if any(not isinstance(k,str) or not isinstance(v,str) for k,v in previous.items()):
        raise ValueError("Previous assignments must map guest IDs to table IDs.")
    ids = {g["id"] for g in guests}
    tids = {t["id"] for t in tables}
    if len(ids) != len(guests) or len(tids) != len(tables):
        raise ValueError("Guest and table IDs must be unique.")
    forbidden = defaultdict(set)
    for a, b in pairs:
        if a != b and a in ids and b in ids:
            forbidden[a].add(b)
            forbidden[b].add(a)
    capacities = {t["id"]: max(0, int(t["capacity"])) for t in tables}
    gd = {g["id"]: g for g in guests}
    td = {t["id"]: t for t in tables}
    family_total = defaultdict(int)
    for g in guests:
        family_total[g.get("family","")] += 1
    rng = random.Random(42)
    best = None
    # Multiple bounded greedy passes: preserve previous seats where feasible, then
    # minimize family splits and cold seats. Hard constraints are never relaxed.
    for trial in range(10):
        assignment = {}
        occupants = defaultdict(set)
        families = defaultdict(lambda: defaultdict(int))
        def priority(g):
            return (not g.get("wheelchair", False), -len(forbidden[g["id"]]),
                    not g.get("senior", False), -family_total[g.get("family","")],
                    rng.random() if trial else str(g.get("family","")) + g["id"])
        ordered = sorted(guests, key=priority)
        if trial % 2 == 1:
            ordered = sorted(guests, key=lambda g: (not g.get("wheelchair",False),-len(forbidden[g["id"]]),rng.random()))
        if trial == 0 and previous:
            for g in ordered:
                gid = g["id"]
                tid = previous.get(gid)
                if tid not in td or len(occupants[tid]) >= capacities[tid] or (g.get("wheelchair") and not td[tid].get("accessible")) or (forbidden[gid] & occupants[tid]):
                    continue
                assignment[gid] = tid
                occupants[tid].add(gid)
                fam = g.get("family","")
                if fam: families[tid][fam] += 1
        # Group-aware passes pack compatible families together before individual
        # placement. Hard constraints and scarce accessibility remain prioritized.
        if trial >= 8:
            groups = defaultdict(list)
            for g in guests:
                groups[g.get("family") or ("individual",g["id"])].append(g)
            group_list = sorted(groups.values(), key=lambda group: (
                not any(g.get("wheelchair") for g in group),
                not any(g.get("senior") for g in group),
                -len(group), rng.random() if trial == 9 else 0
            ))
            for group in group_list:
                group_ids = {g["id"] for g in group}
                if any(forbidden[g["id"]] & group_ids for g in group):
                    continue
                candidates = []
                for t in tables:
                    tid = t["id"]
                    if len(occupants[tid])+len(group)>capacities[tid]:
                        continue
                    if any((g.get("wheelchair") and not t.get("accessible")) or (forbidden[g["id"]] & occupants[tid]) for g in group):
                        continue
                    cost = sum(80 if g["id"] in previous and previous[g["id"]]!=tid else 0 for g in group)
                    cost += sum(20 for g in group if g.get("senior") and not t.get("warm"))
                    cost += 5 if t.get("accessible") and not any(g.get("wheelchair") for g in group) else 0
                    cost += 3 if t.get("warm") and not any(g.get("senior") for g in group) else 0
                    cost += .03 * (capacities[tid]-len(occupants[tid])-len(group))
                    candidates.append((cost,tid))
                if candidates:
                    _,tid=min(candidates)
                    for g in group:
                        assignment[g["id"]]=tid
                        occupants[tid].add(g["id"])
                        if g.get("family"): families[tid][g["family"]]+=1
        for g in ordered:
            gid = g["id"]
            if gid in assignment:
                continue
            fam = g.get("family","")
            candidates = []
            for t in tables:
                tid = t["id"]
                if len(occupants[tid]) >= capacities[tid] or (g.get("wheelchair") and not t.get("accessible")) or (forbidden[gid] & occupants[tid]):
                    continue
                # Prior seat disruption carries more weight than soft preferences.
                cost = (80 if gid in previous and previous[gid] != tid else 0)
                cost += 20 if g.get("senior") and not t.get("warm") else 0
                cost += -8 * min(4, families[tid][fam]) if fam else 0
                cost += 5 if not g.get("wheelchair") and t.get("accessible") else 0
                cost += 3 if not g.get("senior") and t.get("warm") else 0
                cost += .03 * len(occupants[tid]) + (rng.random() * .7 if trial else 0)
                candidates.append((cost, tid))
            if candidates:
                _, tid = min(candidates)
                assignment[gid] = tid
                occupants[tid].add(gid)
                if fam: families[tid][fam] += 1
        # Repair cold senior placements without disturbing previously assigned
        # seats. Prefer empty warm seats; otherwise swap a compatible non-senior.
        for g in guests:
            gid=g["id"]
            old=assignment.get(gid)
            if not old or not g.get("senior") or td[old].get("warm") or gid in previous:
                continue
            options=[]
            for t in tables:
                tid=t["id"]
                if not t.get("warm") or (g.get("wheelchair") and not t.get("accessible")):
                    continue
                if len(occupants[tid])<capacities[tid] and not (forbidden[gid]&occupants[tid]):
                    options.append((0 if g.get("family") and families[tid][g["family"]] else 1,tid,""))
                for other in sorted(occupants[tid]):
                    h=gd[other]
                    if h.get("senior") or other in previous or (h.get("wheelchair") and not td[old].get("accessible")):
                        continue
                    if (forbidden[gid]&(occupants[tid]-{other})) or (forbidden[other]&(occupants[old]-{gid})):
                        continue
                    if h.get("family") and g.get("family") and h["family"]==g["family"]:
                        continue
                    options.append((2,tid,other))
            if options:
                _,tid,other=min(options)
                occupants[old].remove(gid)
                if g.get("family"):families[old][g["family"]]-=1
                if other:
                    h=gd[other]
                    occupants[tid].remove(other)
                    if h.get("family"): families[tid][h["family"]]-=1
                    occupants[old].add(other)
                    if h.get("family"): families[old][h["family"]]+=1
                    assignment[other]=old
                occupants[tid].add(gid)
                if g.get("family"):families[tid][g["family"]]+=1
                assignment[gid]=tid
        unassigned = [g["id"] for g in guests if g["id"] not in assignment]
        moved = sum(assignment.get(gid) != prev for gid,prev in previous.items() if gid in ids)
        cold = sum(bool(gd[gid].get("senior")) and not td[tid].get("warm") for gid,tid in assignment.items())
        fs = defaultdict(set)
        for gid,tid in assignment.items():
            if gd[gid].get("family"): fs[gd[gid]["family"]].add(tid)
        splits = sum(max(0,len(v)-1) for v in fs.values())
        score = (len(unassigned), moved, 20*cold + 8*splits, cold)
        if best is None or score < best[0]:
            best = (score, {"assignments": assignment, "unassigned": unassigned, "metrics": {
                "seated":len(assignment),"moved":moved,"cold_seniors":cold,"family_splits":splits,
                "capacity":sum(capacities.values()),"hard_violations":0,
                "warm_seniors":sum(bool(gd[gid].get("senior")) and td[tid].get("warm",False) for gid,tid in assignment.items()),
                "accessible_guests":sum(bool(gd[gid].get("wheelchair")) for gid in assignment)
            }, "status":"complete" if not unassigned else "partial"})
    return best[1]
