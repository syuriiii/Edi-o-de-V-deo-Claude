"""Search & download sound effects / music (stock API: api.magnific.com).
usage: audio_search.py sfx "whoosh" [--limit 10] [--get ID --out file.mp3]
       audio_search.py music "cinematic ambient piano" [--limit 10] [--get ID --out file.mp3]
Pick SFX by the TYPE sfx_detect.py found in the reference (whoosh on transitions, hit on the hero word,
riser into the CTA) and music by mood/genre/BPM matching the reference bed; keep music ~-20 dB under voice."""
import sys, json, argparse, urllib.request, urllib.parse, os
API = os.environ.get("BROLL_API", "https://api.magnific.com/v1")
ap = argparse.ArgumentParser(); ap.add_argument("kind", choices=["sfx", "music"]); ap.add_argument("term")
ap.add_argument("--limit", type=int, default=10); ap.add_argument("--get"); ap.add_argument("--out")
a = ap.parse_args(); ep = "sound-effects" if a.kind == "sfx" else "music"
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Accept": "application/json", "User-Agent": "reverse-edit-skill"}), timeout=40))
if a.get:
    d = get(f"{API}/{ep}/{a.get}/download"); urllib.request.urlretrieve(d["download_url"], a.out); print("->", a.out, d.get("title")); sys.exit()
d = get(f"{API}/{ep}?term={urllib.parse.quote(a.term)}&limit={a.limit}")
for r in d.get("results", [])[: a.limit]:
    if a.kind == "sfx": print(f"{r['id']:>7}  {r['title'][:40]:40s} {r['category']['parent']['name']}/{r['category']['name']}  pop={r.get('popularity')}  premium={r.get('is_premium')}")
    else: print(f"{r['id']:>7}  {r['title'][:30]:30s} {r.get('time')}  {','.join(g['name'] for g in r.get('genres', []))}  moods={','.join(m['name'] for m in r.get('moods', [])[:4])}  premium={r.get('is_premium')}")
