#!/usr/bin/env python3
"""Builds the US states quiz from Natural Earth 50m admin-1 data (public domain):
  frontend/public/maps/us-states.json  and  src/main/resources/quizzes/us-states.json
Uses an Albers USA style layout (Alaska and Hawaii as insets). Run: python3 tools/build_us_map.py"""
import json, math, urllib.request
from build_map import ROOT, WIDTH, MARKER_SIZE, simplify_ring, polygons

URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_1_states_provinces.geojson"

def albers(lat0, lon0, p1, p2):
    a, b = math.radians(p1), math.radians(p2)
    n = (math.sin(a) + math.sin(b)) / 2
    c = math.cos(a) ** 2 + 2 * n * math.sin(a)
    rho0 = math.sqrt(c - 2 * n * math.sin(math.radians(lat0))) / n
    def project(lon, lat):
        rho = math.sqrt(c - 2 * n * math.sin(math.radians(lat))) / n
        th = n * math.radians(lon - lon0)
        return rho * math.sin(th), -(rho0 - rho * math.cos(th))
    return project

LOWER48 = albers(37.5, -96, 29.5, 45.5)
ALASKA = albers(50, -154, 55, 65)
HAWAII = albers(3, -157, 8, 18)
ALASKA_SCALE = 0.35

# Answer aliases
ALIASES = {"District of Columbia": ["Washington DC", "Washington D.C.", "DC"]}

def group(p):
    return {"AK": "AK", "HI": "HI"}.get(p["postal"], "L48")

def raw_project(g, lon, lat):
    return {"L48": LOWER48, "AK": ALASKA, "HI": HAWAII}[g](lon, lat)

def main():
    feats = [f for f in json.load(urllib.request.urlopen(URL))["features"] if f["properties"]["iso_a2"] == "US"]
    # (group, state, polygons with raw projected coordinates)
    data = []
    for f in feats:
        p = f["properties"]; g = group(p)
        polys = []
        for poly in polygons(f["geometry"]):
            if g == "AK" and max(c[0] for c in poly[0]) > 0: continue   # drop the Aleutians west of the antimeridian
            if g == "HI" and max(c[0] for c in poly[0]) < -161: continue   # drop the remote north-western islets
            polys.append([[raw_project(g, *c) for c in ring] for ring in poly])
        data.append((g, p, polys))

    def bbox(items):
        xs = [x for polys in items for poly in polys for ring in poly for x, _ in ring]
        ys = [y for polys in items for poly in polys for ring in poly for _, y in ring]
        return min(xs), max(xs), min(ys), max(ys)

    l48 = bbox([d[2] for d in data if d[0] == "L48"])
    ak = bbox([d[2] for d in data if d[0] == "AK"])
    hi = bbox([d[2] for d in data if d[0] == "HI"])
    gap = 0.01
    # Transform per group: (scale, dx, dy) placing insets below the south-west of the lower 48.
    ak_t = (ALASKA_SCALE, l48[0] - ak[0] * ALASKA_SCALE, l48[3] - ak[3] * ALASKA_SCALE + 0.02)
    hi_x0 = l48[0] + (ak[1] - ak[0]) * ALASKA_SCALE + gap
    hi_t = (1.0, hi_x0 - hi[0], l48[3] + 0.02 - hi[3])
    xf = {"L48": (1.0, 0.0, 0.0), "AK": ak_t, "HI": hi_t}

    placed = []
    for g, p, polys in data:
        s, dx, dy = xf[g]
        placed.append((g, p, [[[(x * s + dx, y * s + dy) for x, y in ring] for ring in poly] for poly in polys]))
    allx = [x for _, _, polys in placed for poly in polys for ring in poly for x, _ in ring]
    ally = [y for _, _, polys in placed for poly in polys for ring in poly for _, y in ring]
    minx, maxx, miny, maxy = min(allx), max(allx), min(ally), max(ally)
    scale = WIDTH / (maxx - minx)
    height = (maxy - miny) * scale

    regions, items, context = [], [], []
    for g, p, polys in placed:
        parts, pts_all = [], []
        for poly in polys:
            for ring in poly:
                raw = [((x - minx) * scale, (y - miny) * scale) for x, y in ring]
                pts = simplify_ring(raw)
                if len(pts) < 3: pts = raw[:-1]
                if len(pts) < 3: continue
                pts_all += pts
                parts.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
        d = "".join(parts)
        if p["postal"] == "DC":   # too small to play with, drawn as context
            context.append(d); continue
        r = {"id": p["postal"], "d": d}
        xs, ys = [x for x, _ in pts_all], [y for _, y in pts_all]
        if max(max(xs) - min(xs), max(ys) - min(ys)) < MARKER_SIZE:
            r["marker"] = [round((max(xs) + min(xs)) / 2, 1), round((max(ys) + min(ys)) / 2, 1)]
        regions.append(r)
        item = {"label": p["postal"], "answer": p["name"], "region": p["postal"]}
        if p["name"] in ALIASES: item["aliases"] = ALIASES[p["name"]]
        items.append(item)

    items.sort(key=lambda i: i["answer"])
    (ROOT / "frontend/public/maps/us-states.json").write_text(json.dumps(
        {"width": round(WIDTH), "height": round(height), "regions": regions, "context": "".join(context)},
        separators=(",", ":")), encoding="utf-8")
    quiz = {"id": "us-states", "title": "US states", "category": "Geography",
            "description": "Name all 50 states of the USA – each correct answer lights up on the map.",
            "defaultSeconds": 600, "map": "us-states", "items": items}
    (ROOT / "src/main/resources/quizzes/us-states.json").write_text(
        json.dumps(quiz, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"us-states: {len(items)} states, map {round(WIDTH)}x{round(height)}")

if __name__ == "__main__":
    main()
