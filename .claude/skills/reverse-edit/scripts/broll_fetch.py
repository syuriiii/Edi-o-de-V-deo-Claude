"""Download a chosen stock clip, trim it to the beat, colour-match it to the reference, encode for Remotion.
usage: broll_fetch.py <video_id> <seconds_needed> out.mp4 [--in 1.0] [--lut grade.cube] [--max-mb 1500] [--keep]
- prints the file size BEFORE downloading (stock downloads may consume account credits: fetch only final picks)
- output: h264, 1920px wide (keeps aspect), no audio, trimmed to [in, in+seconds+0.4]"""
import sys, os, json, argparse, subprocess, urllib.request, tempfile
API = os.environ.get("BROLL_API", "https://api.magnific.com/v1")
ap = argparse.ArgumentParser(); ap.add_argument("id"); ap.add_argument("secs", type=float); ap.add_argument("out")
ap.add_argument("--in", dest="tin", type=float, default=None); ap.add_argument("--lut"); ap.add_argument("--max-mb", type=float, default=1500); ap.add_argument("--keep", action="store_true")
a = ap.parse_args()
req = urllib.request.Request(f"{API}/videos/{a.id}/download", headers={"Accept": "application/json", "User-Agent": "reverse-edit-skill"})
d = json.load(urllib.request.urlopen(req, timeout=60))["data"]; url = d["url"]
h = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60)
mb = int(h.headers.get("Content-Length", 0)) / 1e6
print(f"{d['filename']}  {mb:.0f} MB")
if mb > a.max_mb: sys.exit(f"too big (> {a.max_mb} MB); pick another clip or raise --max-mb")
tmp = os.path.join(tempfile.mkdtemp(), d["filename"].replace("/", "_"))
urllib.request.urlretrieve(url, tmp)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tmp], capture_output=True, text=True).stdout)
tin = a.tin if a.tin is not None else max(0.0, min(1.0, dur - a.secs - 0.5))
vf = "scale=1920:-2:flags=lanczos" + (f",lut3d={a.lut}" if a.lut else "") + ",format=yuv420p"
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(tin), "-t", str(a.secs + 0.4), "-i", tmp, "-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", "30", a.out], check=True)
if not a.keep: os.remove(tmp)
print("->", a.out, f"(in={tin:.2f}s, {a.secs + 0.4:.2f}s)")
