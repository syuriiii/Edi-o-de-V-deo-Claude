import os
import shutil
from pathlib import Path
import base


class Motor:
    def carregar(self, pasta, opcoes):
        import torch
        from chatterbox import mtl_tts
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        pasta = Path(pasta)
        # o carregador oficial procura o nome fixo s3gen.pt; o pacote V3 chama o mesmo componente de s3gen_v3.pt
        if not (pasta / "s3gen.pt").exists() and (pasta / "s3gen_v3.pt").exists():
            try:
                os.link(pasta / "s3gen_v3.pt", pasta / "s3gen.pt")
            except OSError:
                shutil.copy2(pasta / "s3gen_v3.pt", pasta / "s3gen.pt")
        # o s3gen_v3.pt não traz dois filtros fixos, que o próprio construtor calcula; qualquer outra falta é erro
        fixos = {"tokenizer._mel_filters", "tokenizer.window"}
        original = mtl_tts.S3Gen.load_state_dict

        def carregar_pesos(modelo, estado, strict=True, **kw):
            r = original(modelo, estado, strict=False, **kw)
            faltam = set(r.missing_keys) - fixos
            if faltam or r.unexpected_keys:
                raise RuntimeError(f"pesos incompatíveis: faltam {sorted(faltam)[:5]}, sobram {r.unexpected_keys[:5]}")
            return r
        mtl_tts.S3Gen.load_state_dict = carregar_pesos
        self.disp = base.escolher_dispositivo()
        if self.disp == "cpu":
            torch.set_num_threads(max(1, (os.cpu_count() or 2)))
        self.m = ChatterboxMultilingualTTS.from_local(pasta, self.disp, t3_model=opcoes["t3"])
        self.padrao = self.m.conds
        self.ref = None
        return {"dispositivo": self.disp}

    def gerar(self, p, progresso):
        c = p["controles"]
        semente = base.semear(p.get("semente"))
        ref = p.get("referencia")
        exag = float(c.get("exagero", 0.5))
        if ref:
            if self.ref != ref:
                self.m.prepare_conditionals(ref, exaggeration=exag)
                self.ref = ref
        else:
            self.m.conds, self.ref = self.padrao, None
        onda = self.m.generate(p["texto"], language_id="pt", exaggeration=exag,
                               cfg_weight=float(c.get("cfg", 0.5)), temperature=float(c.get("temperatura", 0.8)))
        return onda.numpy(), self.m.sr, {"semente": semente}


base.servir(Motor())
