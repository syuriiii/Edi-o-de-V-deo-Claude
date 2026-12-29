"""Fish Audio S2 Pro pelo código oficial (fish-speech). Precisa de placa NVIDIA de 24 GB."""
from pathlib import Path
import base


class Motor:
    def carregar(self, pasta, opcoes):
        import torch
        from fish_speech.models.text2semantic import inference as inf
        self.inf, self.pasta, self.ref = inf, Path(pasta), (None, None)
        self.disp = base.escolher_dispositivo()
        self.prec = base.tipo_gpu() if self.disp == "cuda" else torch.bfloat16
        self.modelo, self.decodificar = inf.init_model(self.pasta, self.disp, self.prec)
        self.codec = inf.load_codec_model(self.pasta / "codec.pth", self.disp, self.prec)
        return {"dispositivo": self.disp}

    def gerar(self, p, progresso):
        import torch
        semente = base.semear(p.get("semente"))
        ref, texto_ref = p.get("referencia"), p.get("texto_referencia")
        if ref and not texto_ref:
            raise ValueError("para clonar no Fish Audio, preencha a transcrição da amostra")
        if ref and self.ref[0] != ref:
            self.ref = (ref, self.inf.encode_audio(ref, self.codec, self.disp).cpu())
        partes = []
        for r in self.inf.generate_long(model=self.modelo, device=self.disp, decode_one_token=self.decodificar, text=p["texto"],
                                        temperature=float(p["controles"].get("temperatura", 0.8)),
                                        prompt_text=[texto_ref] if ref else None, prompt_tokens=[self.ref[1]] if ref else None):
            if r.action == "sample":
                partes.append(r.codes)
        if not partes:
            raise RuntimeError("o modelo não gerou áudio")
        onda = self.inf.decode_to_audio(torch.cat(partes, dim=1).to(self.disp), self.codec)
        return onda.float().cpu().numpy(), self.codec.sample_rate, {"semente": semente}


base.servir(Motor())
