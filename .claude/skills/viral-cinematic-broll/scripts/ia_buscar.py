"""Busca filmes no Internet Archive (ordenado por downloads, mostra licenseurl).
uso: ia_buscar.py 'title:("two tars")'"""
import sys,json,urllib.parse,urllib.request
q=sys.argv[1]
url="https://archive.org/advancedsearch.php?"+urllib.parse.urlencode([("q",f"({q}) AND mediatype:movies"),("fl[]","identifier"),("fl[]","title"),("fl[]","year"),("fl[]","downloads"),("fl[]","licenseurl"),("sort[]","downloads desc"),("rows","8"),("output","json")])
for d in json.load(urllib.request.urlopen(url,timeout=40))["response"]["docs"]:
    print(d["identifier"],"|",str(d.get("title"))[:60],d.get("year"),d.get("downloads"),d.get("licenseurl",""))
