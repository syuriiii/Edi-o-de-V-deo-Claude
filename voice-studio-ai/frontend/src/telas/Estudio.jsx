import { useEffect, useMemo, useRef, useState } from "react";
import { AudioLines, FolderPlus, Wand2 } from "lucide-react";
import { api, num } from "../api.js";
import { Automatico, Campo, Chave, Controles, EscolherModelo, EscolherVoz, Geracao, Regua, Topo, Vazio, useEstudio, useGuardado } from "../ui.jsx";

const PAUSAS = [["[pausa curta]", "Pausa curta"], ["[pausa]", "Pausa"], ["[pausa longa]", "Pausa longa"]];
export default function Estudio({ ir }) {
  const { cat, aguardar, dizer, modelo: achar } = useEstudio();
  const [texto, setTexto] = useGuardado("texto", ""), [modelo, setModelo] = useGuardado("modelo", null), [voz, setVoz] = useGuardado("voz", null), [ctl, setCtl] = useState({}), [vel, setVel] = useState(1);
  const [emo, setEmo] = useState("neutro"), [inten, setInten] = useState(0.6), [instr, setInstr] = useState(""), [desc, setDesc] = useState(""), [obj, setObj] = useGuardado("objetivo", "storytelling");
  const [prep, setPrep] = useState(null), [auto, setAuto] = useState(false), [conf, setConf] = useState(false), [res, setRes] = useState([]), [gerando, setGerando] = useState(0), [semente, setSemente] = useState("");
  const area = useRef(null), m = achar(modelo), palavras = texto.trim() ? texto.trim().split(/\s+/).length : 0;
  const tem = (r) => m?.recursos.includes(r), pedeDesc = tem("desenho") && !voz, projeto = palavras > 90;
  const preparar = async () => { try { const r = await api("/texto/preparar", { texto }); setPrep({ ...r, de: texto }); } catch (e) { dizer(e.message, "erro"); } };
  const por = (p) => { const a = area.current, i = a.selectionStart, t = texto.slice(0, i).trimEnd() + " " + p + " " + texto.slice(a.selectionEnd).trimStart(); setTexto(t); a.focus(); };
  const atual = prep && prep.de === texto;
  const trocarModelo = (x) => { setModelo(x); setCtl({}); setVoz(x && achar(x)?.vozes[0] ? `${x}.${achar(x).vozes[0].id}` : null); };
  useEffect(() => { if (cat && !achar(modelo)?.instalado) { const x = cat.modelos.find((y) => y.instalado && y.vozes.length); if (x) trocarModelo(x.id); } }, [cat]);
  const gerar = async () => {
    setGerando((n) => n + 1);
    try {
      const corpo = { modelo, voz_id: voz, controles: ctl, velocidade_pos: vel, conferir: conf, semente: semente ? +semente : null, ...(emo !== "neutro" ? { emocao: emo, intensidade: inten } : {}),
        ...(tem("instrucao") && instr ? { instrucao: instr } : {}), ...(pedeDesc ? { descricao: desc } : {}), ...(atual ? { texto: prep.preparado, original: texto } : { texto, preparar: true }) };
      const r = await aguardar(await api("/gerar", corpo)), g = await api("/geracoes/" + r.geracao);
      setRes((x) => [g, ...x]);
    } catch (e) { dizer(e.message, "erro"); }
    setGerando((n) => n - 1);
  };
  const virar = async () => { try { const p = await api("/projetos", { nome: texto.trim().split(/[\n.!?]/)[0].slice(0, 50), texto, opcoes: { modelo, voz_id: voz, objetivo: obj, velocidade_pos: vel } }); ir("projetos", p.id); } catch (e) { dizer(e.message, "erro"); } };
  const troca = useMemo(() => (res.length ? (g) => setRes((x) => x.map((y) => (y.id === g.id ? g : y))) : null), [res.length]);
  if (cat && !cat.modelos.some((x) => x.instalado && !x.auxiliar)) return <><Topo titulo="Estúdio de narração" /><Vazio><p>Nenhum modelo de voz instalado ainda. Comece pelo Kokoro: ele roda em qualquer computador e já fala português do Brasil.</p><button className="b p" onClick={() => ir("modelos")}>Escolher modelos</button></Vazio></>;
  return <><Topo titulo="Estúdio de narração" />
    <div className="duas">
      <section className="papel">
        <textarea ref={area} id="roteiro" value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Escreva ou cole a narração" aria-label="Texto da narração" rows={10} />
        <div className="barra">{PAUSAS.map(([p, n]) => <button key={p} className="b q" onClick={() => por(p)}>{n}</button>)}<span className="esp" /><small>{palavras} palavras, cerca de {num(palavras / 2.5, 0)} s</small></div>
        {atual ? <div className="prep"><h2>Como será lido</h2><textarea value={prep.preparado} onChange={(e) => setPrep({ ...prep, preparado: e.target.value })} aria-label="Texto preparado" rows={5} />
          {prep.mudancas.length > 0 ? <ul className="trocas">{prep.mudancas.map((x, i) => <li key={i}><del>{x.de}</del><ins>{x.para}</ins><small>{x.regra}</small></li>)}</ul> : <p className="nota">Nada precisou mudar.</p>}{prep.avisos.map((a) => <p className="aviso" key={a}>{a}</p>)}</div>
          : <button className="b" disabled={!texto.trim()} onClick={preparar}><Wand2 size={16} />Ver como será lido</button>}
        {projeto && <p className="aviso linha">Texto longo: num projeto, cada frase vira um áudio que você refaz sem mexer nas outras.<button className="b" onClick={virar}><FolderPlus size={16} />Criar projeto</button></p>}
      </section>
      <aside className="painel">
        <div className="abas"><button aria-pressed={!auto} onClick={() => setAuto(false)}>Eu escolho</button><button aria-pressed={auto} onClick={() => setAuto(true)}>Automático</button></div>
        {auto && <Automatico objetivo={obj} setObjetivo={setObj} onEscolher={(x, e) => { trocarModelo(x); setEmo(e); }} />}
        <EscolherModelo valor={modelo} onChange={trocarModelo} />
        {m && <><EscolherVoz modelo={modelo} valor={voz} onChange={setVoz} vazio={tem("desenho") ? "Descrever uma voz nova" : undefined} />
          {pedeDesc && <Campo rotulo="Descrição da voz" ajuda="Cada geração por descrição sai com uma voz um pouco diferente. Para repetir a voz, salve um perfil em Criar voz."><textarea rows={3} value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Mulher brasileira de 30 anos, voz suave e próxima" /></Campo>}
          <Campo rotulo="Emoção"><select value={emo} onChange={(e) => setEmo(e.target.value)}>{cat.emocoes.map((e) => <option key={e.id} value={e.id}>{e.nome}</option>)}</select></Campo>
          {emo !== "neutro" && <><Regua rotulo="Intensidade" min={0.2} max={1} passo={0.05} padrao={0.6} valor={inten} onChange={setInten} /><Direcao modelo={modelo} emo={emo} inten={inten} /></>}
          {tem("instrucao") && <Campo rotulo="Direção em texto" ajuda="Este modelo entende melhor em inglês."><input value={instr} onChange={(e) => setInstr(e.target.value)} placeholder="warm, slow, close to the microphone" /></Campo>}
          <details className="mais"><summary>Ajustes da voz</summary><Controles modelo={modelo} valores={ctl} onChange={setCtl} vel={vel} onVel={setVel} />{!m.online && m.id !== "kokoro" && <Campo rotulo="Semente" ajuda="O mesmo número repete o mesmo take."><input inputMode="numeric" value={semente} onChange={(e) => setSemente(e.target.value.replace(/\D/g, "").slice(0, 9))} placeholder="Sorteada" /></Campo>}</details>
          {cat.modelos.find((x) => x.id === "whisper")?.instalado && <Chave rotulo="Conferir a fala no fim" valor={conf} onChange={setConf} />}
          {m.licenca.tipo !== "comercial" && <p className="aviso">{m.licenca.nota}</p>}</>}
        <button className="b p g" disabled={!texto.trim() || !modelo || (pedeDesc && !desc.trim()) || (!voz && !tem("desenho"))} onClick={gerar}><AudioLines size={18} />{gerando ? `Gerar mais um (${gerando} na fila)` : "Gerar narração"}</button>
      </aside>
    </div>
    {res.length > 0 && <section className="lista"><h2>Gerados agora</h2>{res.map((g) => <Geracao key={g.id} g={g} onMudar={troca} />)}</section>}
  </>;
}

export function Direcao({ modelo, emo, inten }) {
  const [d, setD] = useState(null);
  useEffect(() => { if (!modelo) return; const t = setTimeout(() => api(`/emocao/dirigir?modelo=${modelo}&emocao_id=${emo}&intensidade=${inten}`).then(setD).catch(() => setD(null)), 150); return () => clearTimeout(t); }, [modelo, emo, inten]);
  const c = Object.entries(d?.controles || {});
  return d ? <p className="nota">{d.explicacao}{c.length > 0 && ` Valores: ${c.map(([k, v]) => `${{ exagero: "expressividade", cfg: "ritmo", velocidade: "velocidade", tom_hz: "tom" }[k]} ${num(v, 2)}`).join(", ")}.`}</p> : null;
}
