import base


class Motor:
    def carregar(self, pasta, opcoes):
        from voxcpm import VoxCPM
        self.disp = base.escolher_dispositivo()
        self.m = VoxCPM.from_pretrained(pasta, load_denoiser=False, optimize=self.disp == "cuda", device=self.disp)
        return {"dispositivo": self.disp}

    def gerar(self, p, progresso):
        import numpy as np
        c = p["controles"]
        semente = base.semear(p.get("semente"))
        texto, kw = p["texto"], {}
        estilo = "; ".join(x for x in [(p.get("descricao") or "").strip(), (p.get("instrucao") or "").strip()] if x)
        if p.get("referencia"):
            kw["reference_wav_path"] = p["referencia"]
            # com a transcrição o timbre fica mais fiel, mas o modelo deixa de aceitar instrução de estilo
            if p.get("texto_referencia") and not estilo:
                kw.update(prompt_wav_path=p["referencia"], prompt_text=p["texto_referencia"])
        if estilo:
            texto = f"({estilo.replace('(', ' ').replace(')', ' ')}){texto}"
        taxa, partes, total = self.m.tts_model.sample_rate, [], 0
        for parte in self.m.generate_streaming(text=texto, cfg_value=float(c.get("cfg", 2.0)),
                                               inference_timesteps=int(c.get("passos", 10)), **kw):
            partes.append(np.asarray(parte).squeeze())
            total += partes[-1].size
            progresso(audio_gerado=round(total / taxa, 2))
        return np.concatenate(partes), taxa, {"semente": semente}


base.servir(Motor())
