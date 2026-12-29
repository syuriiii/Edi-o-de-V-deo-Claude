import base


class Motor:
    def carregar(self, pasta, opcoes):
        from qwen_tts import Qwen3TTSModel
        self.disp, self.tipo, self.prompt = base.escolher_dispositivo(), opcoes["tipo"], (None, None)
        dt = base.tipo_gpu() if self.disp == "cuda" else base.tipo_cpu()
        self.m = Qwen3TTSModel.from_pretrained(pasta, device_map="cuda:0" if self.disp == "cuda" else self.disp,
                                               dtype=dt, attn_implementation="sdpa")
        return {"dispositivo": self.disp, "precisao": str(dt)}

    def gerar(self, p, progresso):
        c = p["controles"]
        semente = base.semear(p.get("semente"))
        # teto proporcional ao texto (12,5 quadros por segundo): impede que uma falha do modelo gere áudio sem fim
        teto = int(max(8.0, len(p["texto"]) / 5) * 12.5)
        kw = dict(text=p["texto"], language="Portuguese", temperature=float(c.get("temperatura", 0.9)),
                  max_new_tokens=teto)
        if self.tipo == "clone":
            if not p.get("referencia"):
                raise ValueError("este modelo só fala com uma voz de referência (perfil com amostra)")
            chave = (p["referencia"], p.get("texto_referencia"))
            if self.prompt[0] != chave:
                self.prompt = (chave, self.m.create_voice_clone_prompt(
                    ref_audio=p["referencia"], ref_text=p.get("texto_referencia") or None,
                    x_vector_only_mode=not p.get("texto_referencia")))
            ondas, taxa = self.m.generate_voice_clone(voice_clone_prompt=self.prompt[1], **kw)
        elif self.tipo == "desenho":
            instr = ". ".join(x for x in [p.get("descricao"), p.get("instrucao")] if x)
            if not instr:
                raise ValueError("descreva a voz desejada")
            ondas, taxa = self.m.generate_voice_design(instruct=instr, **kw)
        else:
            ondas, taxa = self.m.generate_custom_voice(speaker=p.get("voz") or "Ryan",
                                                       instruct=p.get("instrucao") or None, **kw)
        return ondas[0], taxa, {"semente": semente}


base.servir(Motor())
