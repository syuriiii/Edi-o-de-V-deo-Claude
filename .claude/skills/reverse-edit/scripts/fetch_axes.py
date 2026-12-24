"""fetch a variable-axis instance: fetch_axes.py "Family" "ital,opsz,wght,SOFT,WONK@1,144,900,100,1" outname outdir"""
import sys, re, urllib.request, os
fam, axes, name, out = sys.argv[1:5]
url = f"https://fonts.googleapis.com/css2?family={fam.replace(' ','+')}:{axes}"
css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Wget/1.0"})).read().decode()
u = re.search(r"url\((https://[^)]+)\)", css).group(1)
os.makedirs(out, exist_ok=True); fn = os.path.join(out, name + ".ttf"); urllib.request.urlretrieve(u, fn); print(fn)
