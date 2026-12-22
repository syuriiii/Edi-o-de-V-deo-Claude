"""Semantic B-roll search (stock API: api.magnific.com / Freepik-compatible) -> candidate contact sheets.
usage: broll_search.py plan.json outdir [--per-query 8]
plan.json = [{"beat":"b1","start":9.53,"end":13.1,"said":"...", "concept":"...", "queries":["..",".."],
              "avoid":["text overlays","logos"], "orientation":"any|vertical|horizontal"}]
Writes outdir/<beat>_sheet.jpg (numbered thumbnails + id/duration) and outdir/candidates.json.
Claude MUST look at every sheet and pick by what is VISIBLE (action, people, setting, light) — titles lie."""
import sys, json, os, argparse, urllib.request, urllib.parse, io
from PIL import Image, ImageDraw
API = os.environ.get("BROLL_API", "https://api.magnific.com/v1")
ap = argparse.ArgumentParser(); ap.add_argument("plan"); ap.add_argument("out"); ap.add_argument("--per-query", type=int, default=8)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "reverse-edit-skill"})
    return json.load(urllib.request.urlopen(req, timeout=40))
def secs(d):
    try: h, m, s = (int(x) for x in d.split(":")); return h * 3600 + m * 60 + s
    except Exception: return 0
plan = json.load(open(a.plan)); allc = {}
for beat in plan:
    need = beat["end"] - beat["start"]; seen = {}; order = []
    for q in beat["queries"]:
        try: d = get(f"{API}/videos?term={urllib.parse.quote(q)}&limit={a.per_query}")
        except Exception as e: print("search fail", q, e); continue
        for v in d.get("data", []):
            if v["id"] in seen: seen[v["id"]]["queries"].append(q); continue
            if secs(v.get("duration", "0:0:0")) < need: continue           # too short to cover the beat
            th = next((t["url"] for t in v.get("thumbnails", []) if t.get("width", 0) >= 1000), v["thumbnails"][-1]["url"])
            seen[v["id"]] = dict(id=v["id"], name=v.get("name", ""), dur=v.get("duration"), ratio=v.get("aspect_ratio"), quality=v.get("quality"),
                                 ai=v.get("is_ai_generated"), thumb=th, preview=(v.get("previews") or [{}])[-1].get("url"), queries=[q])
            order.append(v["id"])
    cands = [seen[i] for i in order]
    # rank: hits across several queries first (semantic agreement), then real footage over AI
    cands.sort(key=lambda c: (-len(c["queries"]), bool(c["ai"])))
    cands = cands[:24]; allc[beat["beat"]] = cands
    tw, thh, cols = 320, 180, 4; rows = (len(cands) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, max(1, rows) * (thh + 34) + 40), "white"); dr = ImageDraw.Draw(sheet)
    dr.text((6, 6), f"{beat['beat']} {beat['start']}-{beat['end']}s  SAID: {beat['said'][:120]}", fill="black")
    dr.text((6, 20), f"CONCEPT: {beat.get('concept','')[:140]}", fill="blue")
    for k, c in enumerate(cands):
        try: im = Image.open(io.BytesIO(urllib.request.urlopen(c["thumb"], timeout=30).read())).convert("RGB")
        except Exception: im = Image.new("RGB", (tw, thh), "gray")
        im.thumbnail((tw, thh)); x, y = (k % cols) * tw, 40 + (k // cols) * (thh + 34)
        sheet.paste(im, (x + (tw - im.width) // 2, y)); dr.text((x + 4, y + thh + 2), f"#{k} id{c['id']} {c['dur']} {c['ratio']}{' AI' if c['ai'] else ''} q{len(c['queries'])}", fill="black")
        dr.text((x + 4, y + thh + 16), c["name"][:46], fill=(90, 90, 90))
    sheet.save(f"{a.out}/{beat['beat']}_sheet.jpg", quality=88); print(f"{beat['beat']}: {len(cands)} candidates -> {a.out}/{beat['beat']}_sheet.jpg")
json.dump(allc, open(f"{a.out}/candidates.json", "w"), indent=1, ensure_ascii=False)
