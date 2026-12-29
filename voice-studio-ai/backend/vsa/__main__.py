import argparse
import threading
import webbrowser

import uvicorn

ap = argparse.ArgumentParser(prog="voice-studio-ai")
ap.add_argument("--porta", type=int, default=8765)
ap.add_argument("--sem-navegador", action="store_true")
a = ap.parse_args()
url = f"http://127.0.0.1:{a.porta}"
print(f"\n  Voice Studio AI aberto em {url}\n  Para encerrar: Ctrl+C\n", flush=True)
if not a.sem_navegador:
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()
uvicorn.run("vsa.app:app", host="127.0.0.1", port=a.porta, log_level="warning")
