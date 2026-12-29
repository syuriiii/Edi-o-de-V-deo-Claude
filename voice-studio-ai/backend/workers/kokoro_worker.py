from pathlib import Path
import base


class Motor:
    def carregar(self, pasta, opcoes):
        from kokoro import KModel, KPipeline
        self.pasta = Path(pasta)
        self.disp = base.escolher_dispositivo()
        if self.disp == "mps":
            self.disp = "cpu"
        self.modelo = KModel(repo_id="hexgrad/Kokoro-82M", config=str(self.pasta / "config.json"),
                             model=str(self.pasta / "kokoro-v1_0.pth")).to(self.disp).eval()
        self.pipe = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M", model=self.modelo)
        return {"dispositivo": self.disp}

    def gerar(self, p, progresso):
        import numpy as np
        voz = self.pasta / "voices" / f"{p.get('voz') or 'pf_dora'}.pt"
        if not voz.exists():
            raise FileNotFoundError(f"voz {voz.stem} não está instalada")
        partes, fonemas = [], []
        for r in self.pipe(p["texto"], voice=str(voz), speed=float(p["controles"].get("velocidade", 1.0))):
            partes.append(r.audio.cpu().numpy())
            fonemas.append(r.phonemes)
        if not partes:
            raise RuntimeError("nenhum som gerado para este texto")
        return np.concatenate(partes), 24000, {"fonemas": " ".join(fonemas)}


base.servir(Motor())
