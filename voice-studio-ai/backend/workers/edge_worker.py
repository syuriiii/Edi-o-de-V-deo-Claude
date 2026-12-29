"""Edge TTS: serviço ON-LINE da Microsoft. O texto sai desta máquina."""
import io
import subprocess
import base


class Motor:
    def carregar(self, pasta, opcoes):
        import os
        import ssl
        import edge_tts.communicate
        import edge_tts.network
        # a biblioteca só confia no pacote certifi; em rede com certificado próprio, vale o do sistema (sem desligar a verificação)
        ca = os.environ.get("SSL_CERT_FILE")
        if ca and os.path.exists(ca):
            ctx = ssl.create_default_context(cafile=ca)
            for mod in (edge_tts.network, edge_tts.communicate):
                if hasattr(mod, "SSL_CTX"):
                    mod.SSL_CTX = ctx
        return {"dispositivo": "online (Microsoft)"}

    def gerar(self, p, progresso):
        import edge_tts
        import numpy as np
        c = p["controles"]
        com = edge_tts.Communicate(
            p["texto"], p.get("voz") or "pt-BR-FranciscaNeural",
            rate=f"{round((float(c.get('velocidade', 1)) - 1) * 100):+d}%",
            pitch=f"{round(float(c.get('tom_hz', 0))):+d}Hz",
            volume=f"{round(float(c.get('volume_pct', 0))):+d}%",
            boundary="WordBoundary")
        audio, palavras = io.BytesIO(), []
        for t in com.stream_sync():
            if t["type"] == "audio":
                audio.write(t["data"])
            elif t["type"] == "WordBoundary":
                palavras.append({"texto": t["text"], "inicio": t["offset"] / 1e7, "fim": (t["offset"] + t["duration"]) / 1e7})
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "24000", "-f", "f32le", "pipe:1"],
                           input=audio.getvalue(), capture_output=True)
        if r.returncode:
            raise RuntimeError(r.stderr.decode(errors="replace")[-300:])
        return np.frombuffer(r.stdout, dtype="float32"), 24000, {"palavras": palavras}


base.servir(Motor())
