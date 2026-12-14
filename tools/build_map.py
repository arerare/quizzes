#!/usr/bin/env python3
"""Builds the map quizzes from Natural Earth 50m country data (public domain):
  frontend/public/maps/<key>.json  and  src/main/resources/quizzes/<id>.json
Run: python3 tools/build_map.py [key ...]   (no args = all continents)"""
import json, math, sys, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
WIDTH, TOL, MARKER_SIZE = 1000.0, 0.4, 9.0
ALWAYS_MARKED = {"BHS", "FSM", "SLB", "MHL", "PLW", "VUT", "WSM", "TON", "KIR", "ISR"}   # hard to spot, dot in every quiz

# Playable = Natural Earth CONTINENT matches (or code in `include`), TYPE is not Dependency, code not in `exclude`.
# Russia and Turkey are playable in both Europe and Asia; Cyprus only in Europe.
CONFIGS = {
    "europe": dict(id="european-countries", title="Countries of Europe", continent="Europe", seconds=900,
                   center=(52, 15), view=(-25, 45, 34, 72),
                   include={"CYP", "TUR"}, exclude={"JEY", "GGY", "IMN", "ALD"}),
    "asia": dict(id="asian-countries", title="Countries of Asia", continent="Asia", seconds=1200,
                 center=(38, 88), view=(25, 150, -11, 75),
                 include={"RUS", "MDV"}, exclude={"CYP", "CYN", "MAC", "HKG", "KAS"}),
    "africa": dict(id="african-countries", title="Countries of Africa", continent="Africa", seconds=1500,
                   center=(2, 20), view=(-27, 64, -37, 38), include={"MUS", "SYC"}, exclude={"SOL", "SAH"},
                   force_markers={"STP", "COM", "CPV", "GMB"}),
    "north-america": dict(id="north-american-countries", title="Countries of North America",
                          continent="North America", seconds=900, center=(50, -100), view=(-170, -50, 5, 84),
                          include=set(), exclude={"GRL", "ABW", "CUW", "SXM"},
                          # zoomed Caribbean inset drawn inside the Pacific part of the map (x, y, width in map units)
                          inset=dict(x=10, y=424, width=360, center=(18, -72), view=(-86, -58, 9, 28),
                                     codes={"CUB", "JAM", "HTI", "DOM", "BHS", "TTO", "BRB", "GRD", "LCA", "VCT", "DMA", "ATG", "KNA"})),
    "south-america": dict(id="south-american-countries", title="Countries of South America",
                          continent="South America", seconds=300, center=(-20, -60), view=(-83, -33, -57, 13),
                          include=set(), exclude={"FLK"}),
    # World: every country playable in any continent quiz, on an Equal Earth projection.
    "world": dict(id="world-countries", title="Countries of the World", continent=None, seconds=900,
                  projection="equal-earth", view=(-180, 180, -58, 84), marker_radius=3.5),
    "oceania": dict(id="oceanian-countries", title="Countries of Oceania", continent="Oceania", seconds=420,
                    center=(-15, 155), view=(112, 200, -48, 14), include=set(), exclude=set(), wrap=True),
}

# Natural Earth NAME -> (answer, aliases)
NAMES = {
    "Bosnia and Herz.": ("Bosnia and Herzegovina", ["Bosnia", "Bosnia Herzegovina"]),
    "Czechia": ("Czechia", ["Czech Republic"]),
    "Netherlands": ("Netherlands", ["Holland"]),
    "North Macedonia": ("North Macedonia", ["Macedonia"]),
    "United Kingdom": ("United Kingdom", ["UK", "Great Britain", "Britain", "England"]),
    "Vatican": ("Vatican City", ["Vatican", "Holy See"]),
    "Turkey": ("Turkey", ["Türkiye"]),
    "Myanmar": ("Myanmar", ["Burma"]),
    "Timor-Leste": ("Timor-Leste", ["East Timor"]),
    "United Arab Emirates": ("United Arab Emirates", ["UAE"]),
    "South Korea": ("South Korea", ["Republic of Korea"]),
    "North Korea": ("North Korea", []),
    "Laos": ("Laos", []),
    "Palestine": ("Palestine", []),
    "eSwatini": ("Eswatini", ["Swaziland"]),
    "S. Sudan": ("South Sudan", []),
    "Eq. Guinea": ("Equatorial Guinea", []),
    "Central African Rep.": ("Central African Republic", []),
    "Dem. Rep. Congo": ("Democratic Republic of the Congo", ["DR Congo", "DRC", "Congo-Kinshasa"]),
    "Congo": ("Republic of the Congo", ["Congo", "Congo-Brazzaville"]),
    "Côte d'Ivoire": ("Ivory Coast", ["Côte d'Ivoire"]),
    "Cabo Verde": ("Cape Verde", ["Cabo Verde"]),
    "São Tomé and Principe": ("Sao Tome and Principe", ["São Tomé and Príncipe"]),
    "United States of America": ("United States", ["USA", "US", "America", "United States of America"]),
    "Dominican Rep.": ("Dominican Republic", []),
    "St. Vin. and Gren.": ("Saint Vincent and the Grenadines", ["St Vincent", "Saint Vincent"]),
    "St. Kitts and Nevis": ("Saint Kitts and Nevis", ["St Kitts and Nevis", "St Kitts"]),
    "Antigua and Barb.": ("Antigua and Barbuda", []),
    "Bahamas": ("Bahamas", ["The Bahamas"]),
    "Solomon Is.": ("Solomon Islands", []),
    "Marshall Is.": ("Marshall Islands", []),
    "Micronesia": ("Micronesia", ["Federated States of Micronesia"]),
    "Gambia": ("Gambia", ["The Gambia"]),
}

def is_playable(p, cfg):
    code = p["ADM0_A3"]
    if cfg["continent"] is None:   # world: union of all continent quizzes
        return any(is_playable(p, c) for c in CONFIGS.values() if c["continent"] is not None)
    return (p["CONTINENT"] == cfg["continent"] or code in cfg["include"]) \
        and p["TYPE"] != "Dependency" and code not in cfg["exclude"]

def equal_earth(lon, lat):
    A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
    l, th = math.radians(lon), math.asin(math.sqrt(3) / 2 * math.sin(math.radians(lat)))
    t2, t6 = th * th, th ** 6
    x = 2 * math.sqrt(3) * l * math.cos(th) / (3 * (A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2)))
    return x, -th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))

def make_projection(cfg):
    if cfg.get("projection") == "equal-earth": return equal_earth
    lat0, lon0 = cfg["center"]
    lonmin, lonmax, latmin, latmax = cfg["view"]
    wrap = cfg.get("wrap", False)
    def project(lon, lat):
        if wrap and lon < 0: lon += 360
        # Clamp far-away points (they'd land near the antipode); the margin keeps the clamped edge outside the viewBox.
        lon = max(lonmin - 60, min(lonmax + 60, lon)); lat = max(latmin - 40, min(min(latmax + 40, 89), lat))
        l, p, p0 = math.radians(lon - lon0), math.radians(lat), math.radians(lat0)
        k = math.sqrt(2 / (1 + math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l)))
        return k * math.cos(p) * math.sin(l), -k * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l))
    return project

def rdp(pts, tol):
    if len(pts) < 3: return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    norm = math.hypot(dx, dy) or 1e-9
    idx, dmax = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / norm
        if d > dmax: idx, dmax = i, d
    if dmax <= tol: return [pts[0], pts[-1]]
    return rdp(pts[:idx + 1], tol)[:-1] + rdp(pts[idx:], tol)

def simplify_ring(pts):
    # A closed ring has identical endpoints, so split at the point farthest from the start first.
    pts = pts[:-1]
    far = max(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - pts[0][0], pts[i][1] - pts[0][1]))
    return rdp(pts[:far + 1], TOL)[:-1] + rdp(pts[far:] + [pts[0]], TOL)[:-1]

def polygons(geom):
    return geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]

INSET_MARKER_SIZE = 6.0

def build_inset(ic, features, path_of):
    """Zoomed-in copy of some countries: same region ids, own projection, placed at (x, y) of the main map."""
    pj = make_projection(dict(ic))
    lonmin, lonmax, latmin, latmax = ic["view"]
    edge = [pj(lonmin + (lonmax - lonmin) * t / 40, la) for t in range(41) for la in (latmin, latmax)] + \
           [pj(lo, latmin + (latmax - latmin) * t / 40) for t in range(41) for lo in (lonmin, lonmax)]
    minx, maxx = min(x for x, _ in edge), max(x for x, _ in edge)
    miny, maxy = min(y for _, y in edge), max(y for _, y in edge)
    scale = ic["width"] / (maxx - minx)
    def tf(lon, lat):
        x, y = pj(lon, lat)
        return (ic["x"] + (x - minx) * scale, ic["y"] + (y - miny) * scale)
    def visible(poly):
        lons, lats = [c[0] for c in poly[0]], [c[1] for c in poly[0]]
        return max(lons) >= lonmin and min(lons) <= lonmax and max(lats) >= latmin and min(lats) <= latmax
    regions, context = [], []
    for f in features:
        p = f["properties"]; code = p["ADM0_A3"]
        polys = [pl for pl in polygons(f["geometry"]) if visible(pl)]
        if not polys: continue
        d, pts = path_of(polys, tf)
        if not d: continue
        if code in ic["codes"]:
            r = {"id": code, "d": d}
            xs, ys = [x for x, _ in pts], [y for _, y in pts]
            if code in ALWAYS_MARKED or max(max(xs) - min(xs), max(ys) - min(ys)) < INSET_MARKER_SIZE:
                r["marker"] = [round((max(xs) + min(xs)) / 2, 1), round((max(ys) + min(ys)) / 2, 1)]
            regions.append(r)
        else:
            context.append(d)
    return {"x": ic["x"], "y": ic["y"], "width": round(ic["width"]), "height": round((maxy - miny) * scale),
            "regions": regions, "context": "".join(context)}

def build(key, cfg, features):
    project = make_projection(cfg)
    lonmin, lonmax, latmin, latmax = cfg["view"]
    wrap = cfg.get("wrap", False)
    edge = [project(lonmin + (lonmax - lonmin) * t / 40, la) for t in range(41) for la in (latmin, latmax)] + \
           [project(lo, latmin + (latmax - latmin) * t / 40) for t in range(41) for lo in (lonmin, lonmax)]
    minx, maxx = min(x for x, _ in edge), max(x for x, _ in edge)
    miny, maxy = min(y for _, y in edge), max(y for _, y in edge)
    scale = WIDTH / (maxx - minx)
    height = (maxy - miny) * scale
    def to_svg(lon, lat):
        x, y = project(lon, lat)
        return ((x - minx) * scale, (y - miny) * scale)

    def visible(poly):
        lons = [c[0] + 360 if wrap and c[0] < 0 else c[0] for c in poly[0]]
        lats = [c[1] for c in poly[0]]
        return max(lons) >= lonmin and min(lons) <= lonmax and max(lats) >= latmin and min(lats) <= latmax

    def fully_inside_margin(poly):
        if cfg.get("projection"): return True
        # Context polygons reaching beyond the clamp margin would be distorted into flat bands: drop them.
        for lon, lat in poly[0]:
            if wrap and lon < 0: lon += 360
            if not (lonmin - 60 <= lon <= lonmax + 60 and latmin - 40 <= lat <= latmax + 40): return False
        return True

    def path_of(polys, tf=None):
        tf = tf or to_svg
        parts, allpts = [], []
        for poly in polys:
            for ring in poly:
                raw = [tf(*c) for c in ring]
                pts = simplify_ring(raw)
                if len(pts) < 3: pts = raw[:-1]   # tiny rings (microstates) stay as they are
                if len(pts) < 3: continue
                allpts += pts
                parts.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
        return "".join(parts), allpts

    regions, context, items = [], [], []
    for f in features:
        p = f["properties"]; code = p["ADM0_A3"]
        playable = is_playable(p, cfg)
        polys = [pl for pl in polygons(f["geometry"]) if visible(pl) and (playable or fully_inside_margin(pl))]
        if not polys: continue
        d, pts = path_of(polys)
        if not d: continue
        if playable:
            r = {"id": code, "d": d}
            xs, ys = [x for x, _ in pts], [y for _, y in pts]
            if code in cfg.get("force_markers", ()) or code in ALWAYS_MARKED or max(max(xs) - min(xs), max(ys) - min(ys)) < MARKER_SIZE:
                r["marker"] = [round((max(xs) + min(xs)) / 2, 1), round((max(ys) + min(ys)) / 2, 1)]
            regions.append(r)
            answer, aliases = NAMES.get(p["NAME"], (p["NAME"], []))
            item = {"label": code, "answer": answer, **({"aliases": aliases} if aliases else {}), "region": code}
            if cfg["continent"] is None:   # world: tag each country with its continent(s) for the per-continent counters
                item["groups"] = [c["continent"] for c in CONFIGS.values() if c["continent"] and is_playable(p, c)]
                if code == "CYP": item["groups"] = ["Europe"]   # Cyprus counts only towards Europe in the world quiz
            items.append(item)
        else:
            context.append(d)

    inset = build_inset(cfg["inset"], features, path_of) if "inset" in cfg else None
    items.sort(key=lambda i: i["answer"])
    (ROOT / f"frontend/public/maps/{key}.json").write_text(json.dumps(
        {"width": round(WIDTH), "height": round(height), **({"markerRadius": cfg["marker_radius"]} if "marker_radius" in cfg else {}), "regions": regions, "context": "".join(context), **({"inset": inset} if inset else {})},
        separators=(",", ":")), encoding="utf-8")
    area = cfg["title"].split(" of ")[1]
    area = area.lower() if area.startswith("the ") else area
    quiz = {"id": cfg["id"], "title": cfg["title"],
            "category": "Geography",
            "description": f"Name every country in {area} – each correct answer lights up on the map.",
            "defaultSeconds": cfg["seconds"], "map": key, "items": items}
    (ROOT / f"src/main/resources/quizzes/{cfg['id']}.json").write_text(
        json.dumps(quiz, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{key}: {len(items)} countries, map {round(WIDTH)}x{round(height)}")

if __name__ == "__main__":
    print("downloading…")
    features = json.load(urllib.request.urlopen(URL))["features"]
    for key in sys.argv[1:] or CONFIGS:
        build(key, CONFIGS[key], features)
