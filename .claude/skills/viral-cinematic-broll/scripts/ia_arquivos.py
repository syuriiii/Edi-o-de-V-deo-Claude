"""Lista os arquivos de vídeo (tamanho, altura, duração) e a licença de itens do archive.org.
uso: ia_arquivos.py <identifier> [...]"""
import sys,json,urllib.request
for i in sys.argv[1:]:
    md=json.load(urllib.request.urlopen(f"https://archive.org/metadata/{i}",timeout=60))
    print("==",i, md.get("metadata",{}).get("licenseurl",""))
    for f in md["files"]:
        if f["name"].lower().endswith((".mp4",".mkv",".webm",".ogv",".avi")): print("  ",f["name"],int(f.get("size",0))//1000000,"MB",f.get("height",""),f.get("length",""))
