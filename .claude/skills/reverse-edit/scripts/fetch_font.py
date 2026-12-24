"""Download a Google Font as TTF. usage: fetch_font.py "Family Name" weight italic(0/1) outdir"""
import sys, re, urllib.request, os
fam, wght, ital, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
q = fam.replace(" ", "+") + (f":ital,wght@1,{wght}" if ital else f":wght@{wght}")
url = f"https://fonts.googleapis.com/css2?family={q}"
req = urllib.request.Request(url, headers={"User-Agent": "Wget/1.0"})  # old UA -> ttf
try:
    css = urllib.request.urlopen(req).read().decode()
except Exception as e:
    print("FAIL", fam, wght, ital, e); sys.exit(1)
m = re.search(r"url\((https://[^)]+)\)", css)
if not m: print("FAIL nourl", fam); sys.exit(1)
os.makedirs(out, exist_ok=True)
fn = os.path.join(out, f"{fam.replace(' ','')}-{wght}{'i' if ital else ''}.ttf")
urllib.request.urlretrieve(m.group(1), fn)
print(fn)
