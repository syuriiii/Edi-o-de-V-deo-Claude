#!/usr/bin/env python3
"""Voz neural gratuita (edge-tts), para prova ou quando não há locução nem crédito. O texto vai para um serviço da Microsoft.
uso: tts_gratis.py <projeto> [voz=pt-BR-AntonioNeural] [ritmo=+8%]   lê roteiro.txt, grava voz_bruta.mp3   (pip install edge-tts)"""
import asyncio, os, sys
import certifi
ca = "/root/.ccr/ca-bundle.crt"  # certificado do proxy da nuvem; fora dela usa o normal
if os.path.exists(ca): certifi.where = lambda: ca
import edge_tts
P = os.path.expanduser(sys.argv[1]); voz = sys.argv[2] if len(sys.argv) > 2 else "pt-BR-AntonioNeural"; r = sys.argv[3] if len(sys.argv) > 3 else "+8%"
asyncio.run(edge_tts.Communicate(open(f"{P}/roteiro.txt", encoding="utf8").read(), voz, rate=r).save(f"{P}/voz_bruta.mp3")); print("ok", f"{P}/voz_bruta.mp3")
