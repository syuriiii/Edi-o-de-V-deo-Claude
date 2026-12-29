import { createContext, useCallback, useContext, useEffect, useId, useMemo, useRef, useState } from "react";
import { Check, Download, Ear, Heart, Pause, Play, Sparkles, X } from "lucide-react";
import { api, num, patch, seg, urlAudio } from "./api.js";

const Ctx = createContext(null);
export const useEstudio = () => useContext(Ctx);

export function Provedor({ children }) {
  const [cat, setCat] = useState(null), [vozes, setVozes] = useState([]), [tarefas, setTarefas] = useState([]), [recados, setRecados] = useState([]);
  const [tocando, setTocando] = useState(null), [pos, setPos] = useState(0), [dur, setDur] = useState(0), [rodando, setRodando] = useState(false), [fora, setFora] = useState(false);
  const som = useRef(null), espera = useRef(new Map()), vistas = useRef(null);
  const dizer = useCallback((texto, tipo = "ok") => {
    const id = Math.random();
    setRecados((r) => [...r.slice(-2), { id, texto, tipo }]);
    setTimeout(() => setRecados((r) => r.filter((x) => x.id !== id)), tipo === "erro" ? 9000 : 4000);
  }, []);
  const recarregar = useCallback(async () => {
    try { const [m, v] = await Promise.all([api("/modelos"), api("/vozes")]); setCat(m); setVozes(v); setFora(false); } catch { setFora(true); }
  }, []);
  useEffect(() => { recarregar(); }, [recarregar]);

  const ativa = tarefas.some((t) => !t.fim);
  const olhar = useCallback(async () => {
    try {
      const ts = await api("/tarefas");
      setTarefas(ts); setFora(false);
      if (!vistas.current) vistas.current = new Set(ts.filter((t) => t.fim && !espera.current.has(t.id)).map((t) => t.id)); // o que já tinha acabado não vira aviso
      for (const t of ts) if (t.fim && !vistas.current.has(t.id)) {
        vistas.current.add(t.id);
        const fs = espera.current.get(t.id);
        if (fs) { espera.current.delete(t.id); t.estado === "pronta" ? fs.ok(t.resultado) : fs.erro(new Error(t.erro || "Tarefa cancelada")); }
        if (t.tipo === "instalacao") { recarregar(); if (t.estado === "pronta") dizer(t.titulo.replace("Instalar", "Instalado:")); else if (t.erro) dizer(t.erro, "erro"); }
      }
    } catch { setFora(true); }
  }, [dizer, recarregar]);
  useEffect(() => { olhar(); const i = setInterval(olhar, ativa ? 900 : 4000); return () => clearInterval(i); }, [olhar, ativa]);
  // espera a tarefa terminar sem travar a tela
  const aguardar = useCallback((t) => { const p = new Promise((ok, erro) => espera.current.set(t.id, { ok, erro })); setTarefas((x) => [t, ...x.filter((y) => y.id !== t.id)]); return p; }, []);

  const tocar = useCallback((item) => {
    const a = som.current;
    if (!item) return;
    if (tocando?.url === item.url) { a.paused ? a.play() : a.pause(); return; }
    setTocando(item); setPos(0); a.src = item.url; a.play().catch(() => dizer("Não consegui tocar este áudio.", "erro"));
  }, [tocando, dizer]);
  const irPara = useCallback((f) => { const a = som.current; if (a.duration) a.currentTime = f * a.duration; }, []);
  const valor = useMemo(() => ({ cat, vozes, tarefas, recarregar, dizer, aguardar, tocar, irPara, tocando, pos, dur, rodando, fora, modelo: (id) => cat?.modelos.find((m) => m.id === id) }),
    [cat, vozes, tarefas, recarregar, dizer, aguardar, tocar, irPara, tocando, pos, dur, rodando, fora]);
  return (
    <Ctx.Provider value={valor}>
      {children}
      <audio ref={som} onTimeUpdate={(e) => setPos(e.target.currentTime)} onDurationChange={(e) => setDur(e.target.duration || 0)} onPlay={() => setRodando(true)} onPause={() => setRodando(false)} onEnded={() => setRodando(false)} />
      <div className="recados" role="status">{recados.map((r) => <div key={r.id} className={"recado " + r.tipo}>{r.texto}</div>)}</div>
    </Ctx.Provider>
  );
}

const ondas = new Map();
export function Onda({ origem, url, titulo, altura = 44, pontos = 160 }) {
  const { tocando, pos, dur, tocar, irPara } = useEstudio();
  const ref = useRef(null), [dados, setDados] = useState(ondas.get(origem)), meu = tocando?.url === url, frac = meu && dur ? pos / dur : 0;
  useEffect(() => {
    let vivo = true;
    if (ondas.has(origem)) setDados(ondas.get(origem));
    else api(`${origem}${origem.includes("?") ? "&" : "?"}pontos=${pontos}`).then((d) => { ondas.set(origem, d); vivo && setDados(d); }).catch(() => {});
    return () => { vivo = false; };
  }, [origem, pontos]);
  useEffect(() => {
    const c = ref.current;
    if (!c || !dados) return;
    const pintar = () => {
      const w = c.clientWidth, h = altura, dpr = devicePixelRatio || 1, css = getComputedStyle(c), g = c.getContext("2d");
      c.width = w * dpr; c.height = h * dpr; g.scale(dpr, dpr);
      const n = Math.max(1, Math.min(dados.length, Math.floor(w / 4))), maior = Math.max(...dados, 0.01);
      for (let i = 0; i < n; i++) {
        const a = Math.floor(i * dados.length / n), b = Math.max(a + 1, Math.floor((i + 1) * dados.length / n));
        const v = Math.max(...dados.slice(a, b)) / maior, y = Math.max(2, v * (h - 4));
        g.fillStyle = css.getPropertyValue(i / n < frac ? "--coral" : "--onda");
        g.beginPath(); g.roundRect(i * w / n, (h - y) / 2, Math.max(1.5, w / n - 1.8), y, 1.5); g.fill();
      }
    };
    pintar();
    const ro = new ResizeObserver(pintar); ro.observe(c);
    return () => ro.disconnect();
  }, [dados, frac, altura]);
  const clicar = (e) => { const r = e.currentTarget.getBoundingClientRect(), f = (e.clientX - r.left) / r.width; meu ? irPara(f) : tocar({ url, titulo }); };
  return <canvas ref={ref} className="onda" style={{ height: altura }} onClick={clicar} aria-hidden="true" />;
}

export function Tocar({ url, titulo, grande }) {
  const { tocar, tocando, rodando } = useEstudio(), on = tocando?.url === url && rodando;
  return <button type="button" className={"tocar" + (grande ? " g" : "")} onClick={() => tocar({ url, titulo })} aria-label={(on ? "Pausar " : "Ouvir ") + (titulo || "áudio")}>{on ? <Pause size={grande ? 20 : 16} fill="currentColor" /> : <Play size={grande ? 20 : 16} fill="currentColor" />}</button>;
}

export function Campo({ rotulo, ajuda, children, className = "" }) {
  return <label className={"campo " + className}><span>{rotulo}</span>{children}{ajuda && <small>{ajuda}</small>}</label>;
}
export function Regua({ rotulo, valor, min, max, passo, onChange, ajuda, sufixo = "", padrao }) {
  const id = useId();
  return <div className="regua"><label htmlFor={id}>{rotulo}</label><output>{num(valor, 2)}{sufixo}</output>
    <input id={id} type="range" min={min} max={max} step={passo} value={valor} onChange={(e) => onChange(+e.target.value)} onDoubleClick={() => padrao != null && onChange(padrao)} style={{ "--p": `${((valor - min) / (max - min)) * 100}%` }} />
    {ajuda && <small>{ajuda}</small>}</div>;
}
export function Chave({ rotulo, valor, onChange, ajuda }) {
  return <label className="chave"><input type="checkbox" checked={!!valor} onChange={(e) => onChange(e.target.checked)} /><i /><span>{rotulo}{ajuda && <small>{ajuda}</small>}</span></label>;
}
export const Selo = ({ tipo = "", children }) => <span className={"selo " + tipo}>{children}</span>;
export function Licenca({ m }) { return <Selo tipo={{ comercial: "bom", pesquisa: "mal", incerta: "medio" }[m.licenca.tipo]}>{m.licenca.rotulo}</Selo>; }

export function EscolherModelo({ valor, onChange, filtro = () => true, rotulo = "Modelo", vazio }) {
  const { cat } = useEstudio(), ms = (cat?.modelos || []).filter((m) => !m.auxiliar && filtro(m)), prontos = ms.filter((m) => m.instalado);
  return <Campo rotulo={rotulo}><select value={valor || ""} onChange={(e) => onChange(e.target.value || null)}>
    {(vazio || !valor) && <option value="">{vazio || (prontos.length ? "Escolha um modelo" : "Nenhum instalado para isto")}</option>}
    {prontos.map((m) => <option key={m.id} value={m.id}>{m.nome}{m.online ? " (internet)" : ""}</option>)}
  </select></Campo>;
}
export function EscolherVoz({ modelo, valor, onChange, rotulo = "Voz", vazio }) {
  const { vozes, modelo: achar } = useEstudio(), m = achar(modelo), vs = vozes.filter((v) => (modelo ? v.modelos.includes(modelo) : v.disponivel));
  const minhas = vs.filter((v) => v.origem !== "pronta"), prontas = vs.filter((v) => v.origem === "pronta");
  return <Campo rotulo={rotulo} ajuda={m && !vs.length ? "Este modelo precisa de uma voz criada ou clonada." : null}><select value={valor || ""} onChange={(e) => onChange(e.target.value || null)}>
    <option value="">{vazio || "Escolha uma voz"}</option>
    {minhas.length > 0 && <optgroup label="Suas vozes">{minhas.map((v) => <option key={v.id} value={v.id}>{v.nome}</option>)}</optgroup>}
    {prontas.length > 0 && <optgroup label="Vozes prontas">{prontas.map((v) => <option key={v.id} value={v.id}>{v.nome}{v.sotaque && v.sotaque !== "Brasileiro" && !v.sotaque.startsWith("Não") ? ` (${v.sotaque})` : ""}</option>)}</optgroup>}
  </select></Campo>;
}

/* Mostra só o que o modelo tem de verdade e diz o que ele não tem. */
export function Controles({ modelo, valores, onChange, vel, onVel }) {
  const { modelo: achar } = useEstudio(), m = achar(modelo);
  if (!m) return null;
  const tem = (k) => m.controles.some((c) => c.chave === k), falta = [];
  if (!tem("velocidade")) falta.push("velocidade");
  if (!tem("tom_hz")) falta.push("tom");
  if (!m.emocao) falta.push("emoção");
  return <div className="controles">
    {m.controles.map((c) => <Regua key={c.chave} rotulo={c.nome} {...c} valor={valores[c.chave] ?? c.padrao} onChange={(v) => onChange({ ...valores, [c.chave]: v })} />)}
    <Regua rotulo="Velocidade no tratamento" min={0.7} max={1.4} passo={0.05} padrao={1} valor={vel} onChange={onVel} sufixo="x" ajuda="Feita pelo FFmpeg depois da fala pronta, sem mudar o tom." />
    {falta.length > 0 && <p className="nota">O {m.nome} não tem controle próprio de {falta.join(", ").replace(/, ([^,]*)$/, " e $1")}.</p>}
  </div>;
}

export function Automatico({ onEscolher, objetivo, setObjetivo }) {
  const { cat, dizer } = useEstudio(), [comercial, setComercial] = useState(true), [online, setOnline] = useState(false), [r, setR] = useState(null);
  const pedir = async () => {
    try { const x = await api("/recomendar", { objetivo, comercial, permitir_online: online }); setR(x); if (x.escolhido) onEscolher(x.escolhido.modelo, x.emocao); else dizer("Nenhum modelo instalado serve para isso. Veja a lista em Modelos.", "erro"); } catch (e) { dizer(e.message, "erro"); }
  };
  return <div className="auto">
    <Campo rotulo="Objetivo"><select value={objetivo} onChange={(e) => { setObjetivo(e.target.value); setR(null); }}>{cat?.objetivos.map((o) => <option key={o.id} value={o.id}>{o.nome}</option>)}</select></Campo>
    <Chave rotulo="Uso comercial" valor={comercial} onChange={setComercial} />
    <Chave rotulo="Aceitar modelo pela internet" valor={online} onChange={setOnline} />
    <button type="button" className="b" onClick={pedir}><Sparkles size={16} />Escolher por mim</button>
    {r?.escolhido && <div className="porque"><b>{r.escolhido.nome}</b><ul>{r.escolhido.a_favor.map((x) => <li key={x}><Check size={14} />{x}</li>)}{r.escolhido.contra.map((x) => <li key={x} className="contra"><X size={14} />{x}</li>)}</ul>
      {r.melhor_nao_instalado && <p className="nota">Sem instalar ainda: {r.melhor_nao_instalado.nome} teria mais pontos para este objetivo.</p>}
      <details><summary>Ver a ordem completa</summary><ol>{r.ordem.map((x) => <li key={x.modelo}>{x.nome}: {num(x.pontos)} pontos{x.instalado ? "" : " (não instalado)"}</li>)}</ol>{r.descartados.map((x) => <p key={x.modelo} className="nota">{x.nome}: {x.fora[0]}</p>)}<p className="nota">{r.criterio}</p></details></div>}
  </div>;
}

export function Baixar({ id }) {
  const [tratado, setTratado] = useState(true);
  return <details className="menu"><summary aria-label="Baixar"><Download size={16} />Baixar</summary><div>
    {["wav", "mp3", "flac"].map((f) => <a key={f} href={urlAudio(id, { formato: f, tratado, baixar: true })} download>{f.toUpperCase()}</a>)}
    <Chave rotulo="Com volume ajustado" valor={tratado} onChange={setTratado} ajuda="-16 LUFS, pico em -1,5 dB" /></div></details>;
}
export function Conferencia({ c }) {
  if (!c) return null;
  const p = Math.round(c.acerto * 100);
  return <details className="conf"><summary><Selo tipo={p >= 92 ? "bom" : p >= 80 ? "medio" : "mal"}><Ear size={13} />{p}% reconhecido</Selo></summary><div><p><b>O Whisper ouviu:</b> {c.ouvido}</p>
    {c.diferencas.map((d, i) => <p key={i}>Pedido “{d.pedido || "nada"}”, ouvido “{d.ouvido || "nada"}”</p>)}<p className="nota">Mede se as palavras saíram, não a beleza da voz. O reconhecedor também erra.</p></div></details>;
}
export function Geracao({ g, onMudar, extra, compacto }) {
  const { dizer, aguardar, cat } = useEstudio(), url = urlAudio(g.id, { v: g.velocidade_pos || 1 }), ouve = cat?.modelos.find((m) => m.id === "whisper")?.instalado;
  const fav = async () => onMudar?.(await patch(`/geracoes/${g.id}`, { favorito: !g.favorito }));
  const conferir = async () => { try { await aguardar(await api(`/geracoes/${g.id}/conferir`, {})); onMudar?.(await api(`/geracoes/${g.id}`)); } catch (e) { dizer(e.message, "erro"); } };
  return <article className="ger">
    <div className="ger-topo"><Tocar url={url} titulo={g.texto} grande /><div className="ger-tx"><p>{g.texto}</p><small>{g.modelo_nome}, {g.voz_nome}</small></div>{extra}</div>
    <Onda origem={`/geracoes/${g.id}/onda`} url={url} titulo={g.texto} altura={compacto ? 36 : 48} />
    <div className="ger-pe"><span>{seg(g.duracao / (g.velocidade_pos || 1))}</span><span>{g.do_cache ? "já estava pronto" : `gerado em ${seg(g.segundos)}`}</span>{g.lufs != null && <span>{num(g.lufs)} LUFS</span>}<Conferencia c={g.conferencia} />
      <span className="esp" />{!g.conferencia && ouve && <button className="b q" onClick={conferir}><Ear size={16} />Conferir fala</button>}<button className={"b q" + (g.favorito ? " on" : "")} onClick={fav} aria-pressed={!!g.favorito} aria-label="Favorito"><Heart size={16} fill={g.favorito ? "currentColor" : "none"} /></button><Baixar id={g.id} /></div>
  </article>;
}
export function Topo({ titulo, texto, children }) { return <header className="topo"><div><h1>{titulo}</h1>{texto && <p>{texto}</p>}</div>{children && <div className="topo-ac">{children}</div>}</header>; }
export const Vazio = ({ children }) => <div className="vazio">{children}</div>;
/* guarda o que foi digitado entre visitas */
export function useGuardado(chave, inicial) {
  const [v, set] = useState(() => { try { const x = localStorage.getItem("vsa." + chave); return x == null ? inicial : JSON.parse(x); } catch { return inicial; } });
  useEffect(() => { try { localStorage.setItem("vsa." + chave, JSON.stringify(v)); } catch { /* sem espaço */ } }, [chave, v]);
  return [v, set];
}
