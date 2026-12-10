#!/usr/bin/env python3
"""Baixa arquivos ou pastas do Google Drive (links públicos: "qualquer pessoa com o link").

Uso:
  python3 baixar_drive.py <link1> [<link2> ...] --saida brutos/
"""
import argparse
import os
import re
import sys

import gdown


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("links", nargs="+")
    ap.add_argument("--saida", default="brutos")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    falhas = []
    for link in a.links:
        try:
            if "/folders/" in link:
                r = gdown.download_folder(url=link, output=a.saida, quiet=False)
            else:
                m = re.search(r"/d/([\w-]+)|[?&]id=([\w-]+)", link)
                fid = (m.group(1) or m.group(2)) if m else None
                r = gdown.download(id=fid, output=a.saida + os.sep, quiet=False) if fid else \
                    gdown.download(url=link, output=a.saida + os.sep, quiet=False)
            if not r:
                falhas.append(link)
        except Exception as e:  # noqa: BLE001
            print(f"ERRO em {link}: {e}", file=sys.stderr)
            falhas.append(link)
    print("\nArquivos em", a.saida + ":")
    for f in sorted(os.listdir(a.saida)):
        print("  ", f)
    if falhas:
        print("\nFalharam (confira se o compartilhamento está 'qualquer pessoa com o link'):", *falhas, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
