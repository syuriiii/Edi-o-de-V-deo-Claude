import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowLeft, ChevronDown, ChevronUp, Download, FileUp, Package, Plus, RefreshCw, Trash2 } from "lucide-react";
import { apagar, api, num, patch, quando, seg, urlAudio } from "../api.js";
import { Campo, Chave, Conferencia, Controles, EscolherModelo, EscolherVoz, Onda, Regua, Selo, Tocar, Topo, Vazio, useEstudio } from "../ui.jsx";
import { Direcao } from "./Estudio.jsx";

export function Projetos({ ir, id }) {
  if (id) return <Projeto key={id} id={id} ir={ir} />;
  return <Lista ir={ir} />;
}
function Lista({ ir }) {
  const { dizer } = useEstudio(), [ps, setPs] = useState(null), [nome, setNome] = useState(""), [texto, setTexto] = useState(""), arq = useRef(null);
  useEffect(() => { api("/projetos").then(setPs).catch((e) => dizer(e.message, "erro")); }, [dizer]);
  const criar = async () => { try { ir("projetos", (await api("/projetos", { nome: nome || texto.trim().split("\n")[0].slice(0, 50), texto })).id); } catch (e) { dizer(e.message, "erro"); } };
  const importar = async (e) => { const f = new FormData(); f.set("arquivo", e.target.files[0]); try { ir("projetos", (await api("/projetos/importar", f)).id); } catch (x) { dizer(x.message, "erro"); } };
  return <><Topo titulo="Projetos audiovisuais"><input ref={arq} type="file" accept=".txt,.md,.markdown,.srt" hidden onChange={importar} /><button className="b" onClick={() => arq.current.click()}><FileUp size={16} />Importar TXT, MD ou SRT</button></Topo>
    <section className="papel"><Campo rotulo="Nome do projeto"><input value={nome} onChange={(e) => setNome(e.target.value)} /></Campo>
      <Campo rotulo="Roteiro" ajuda="Títulos com # ou linhas como “Cena 2:” separam as cenas. Cada frase vira um trecho."><textarea rows={6} value={texto} onChange={(e) => setTexto(e.target.value)} placeholder={"# Abertura\nEra uma noite comum.\n\n# Virada\nAté o telefone tocar."} /></Campo>
      <div className="fim"><button className="b p" disabled={!texto.trim()} onClick={criar}><Plus size={16} />Criar projeto</button></div></section>
    {ps?.length > 0 && <div className="tabela">{ps.map((p) => <button key={p.id} className="linha-p" onClick={() => ir("projetos", p.id)}><b>{p.nome}</b><span>{p.cenas} {p.cenas === 1 ? "cena" : "cenas"}, {p.trechos} trechos</span><span>{p.montado ? seg(p.duracao) : `${p.prontos} de ${p.trechos} gerados`}</span><small>{quando(p.alterado)}</small></button>)}</div>}</>;
}
const ESTADO = { pronto: ["bom", "Pronto"], pendente: ["", "Sem áudio"], alterado: ["medio", "Mudou depois do áudio"], erro: ["mal", "Falhou"] };
function Projeto({ id, ir }) {
  const { dizer, tarefas, cat, modelo } = useEstudio(), [p, setP] = useState(null), [conf, setConf] = useState(false), [fmt, setFmt] = useState(["wav", "mp3"]), [aberto, setAberto] = useState(null);
  const minhas = tarefas.filter((t) => t.alvo === id && !t.fim), t = minhas.find((x) => x.estado === "rodando") || minhas[0], ultima = tarefas.find((x) => x.alvo === id && x.fim);
  const ler = useCallback(() => api("/projetos/" + id).then(setP).catch((e) => { dizer(e.message, "erro"); ir("projetos"); }), [id, dizer, ir]);
  useEffect(() => { ler(); }, [ler, t?.item, t?.id, ultima?.id]);
  useEffect(() => { if (ultima?.estado === "erro" && Date.now() / 1000 - ultima.fim < 4) dizer(ultima.erro, "erro"); }, [ultima?.id, dizer]);
  if (!p) return <Vazio>Abrindo o projeto</Vazio>;
  const mudar = async (d) => { try { setP(await patch("/projetos/" + id, d)); } catch (e) { dizer(e.message, "erro"); } };
  const trecho = async (tid, d) => { try { setP(await patch(`/projetos/${id}/trechos/${tid}`, d)); } catch (e) { dizer(e.message, "erro"); } };
  const acao = async (tid, a) => { try { setP(await api(`/projetos/${id}/trechos/${tid}`, { acao: a })); } catch (e) { dizer(e.message, "erro"); } };
  const gerar = async (c) => { try { await api(`/projetos/${id}/gerar`, { conferir: conf, formatos: fmt, ...c }); ler(); } catch (e) { dizer(e.message, "erro"); } };
  const montar = async () => { try { await api(`/projetos/${id}/montar`, { formatos: fmt }); ler(); } catch (e) { dizer(e.message, "erro"); } };
  const w = cat?.modelos.find((m) => m.id === "whisper")?.instalado, falantes = Object.keys(p.elenco), M = p.montagem, arq = (f, b) => `/api/projetos/${id}/arquivos/${f}?` + (b ? "baixar=true" : "v=" + M.assinatura);
  const mestre = (d) => mudar({ mestre: d }), chaveM = M && M.assinatura + M.lufs;
  let n = 0;
  return <><button className="b q volta" onClick={() => ir("projetos")}><ArrowLeft size={16} />Projetos</button>
    <Topo titulo={<input className="nome" aria-label="Nome do projeto" defaultValue={p.nome} onBlur={(e) => e.target.value.trim() && e.target.value !== p.nome && mudar({ nome: e.target.value.trim() })} />} texto={`${p.cenas.length} ${p.cenas.length === 1 ? "cena" : "cenas"}, ${p.total} trechos, cerca de ${seg(p.duracao_estimada)}${p.pendentes ? `. Faltam ${p.pendentes}` : ""}`}>
      {p.pendentes > 0 ? <><button className="b" disabled={!!t} onClick={() => gerar({})}>Gerar pendentes</button><button className="b p" disabled={!!t} onClick={() => gerar({ montar: true })}>Gerar e montar</button></> : <button className={"b" + (M?.atual ? "" : " p")} disabled={!!t} onClick={montar}>{M ? "Montar de novo" : "Montar narração"}</button>}</Topo>
    {M && <section className="papel entrega"><div className="ger-topo"><Tocar grande url={arq(Object.values(M.arquivos)[0])} titulo={p.nome} /><div className="ger-tx"><p>Narração completa</p><small>{seg(M.duracao)}, {num(M.lufs)} LUFS, pico {num(M.pico)} dB</small></div><a className="b p" href={arq(M.zip, true)}><Package size={16} />Baixar ZIP</a></div>
      <Onda key={chaveM} origem={`/projetos/${id}/onda?v=${chaveM}`} url={arq(Object.values(M.arquivos)[0])} titulo={p.nome} altura={64} pontos={700} />
      <div className="cenas-faixa" aria-hidden="true">{M.cenas.map((c) => <span key={c.numero} style={{ left: (c.inicio / M.duracao) * 100 + "%", width: (c.duracao / M.duracao) * 100 + "%" }}>{c.titulo}</span>)}</div>
      <div className="baixas">{Object.entries(M.arquivos).map(([f, a]) => <a key={f} href={arq(a, true)}><Download size={14} />{f.toUpperCase()}</a>)}<a href={arq("legendas.srt", true)}><Download size={14} />Legenda SRT</a><a href={arq("manifesto.json", true)}><Download size={14} />Tempos JSON</a></div>
      {!M.atual && <p className="aviso">O projeto mudou depois desta montagem.</p>}{M.avisos.map((a) => <p className="aviso" key={a}>{a}</p>)}{!M.por_palavra && <p className="nota">A legenda está por frase. Com o Whisper instalado ela sai em blocos curtos, no tempo de cada palavra.</p>}</section>}
    <div className="duas inv"><section>{p.cenas.map((c) => <section className="cena" key={c.id}><h2>{c.titulo}</h2>{c.trechos.map((x) => { n++; const g = x.audios.find((a) => a.id === x.gen), agora = t?.trecho === x.id && t.estado === "rodando", e = ESTADO[x.estado] || ESTADO.pendente, ab = aberto === x.id;
      return <article key={x.id} className={"trecho" + (agora ? " agora" : "") + (ab ? " ab" : "")}><div className="tr-l">{g ? <Tocar url={urlAudio(g.id)} titulo={x.texto} /> : <span className="n">{n}</span>}
        <div className="tr-t">{x.falante && <b className="quem">{x.falante}</b>}<p onClick={() => setAberto(ab ? null : x.id)}>{x.texto}</p><small><Selo tipo={agora ? "medio" : e[0]}>{agora ? t.fase : e[1]}</Selo>{p.usar_emocao && x.emocao !== "neutro" && <span>{cat?.emocoes.find((y) => y.id === x.emocao)?.nome}</span>}{x.duracao && <span>{seg(x.duracao)}</span>}{g && <Conferencia c={g.conferencia} />}</small>{x.erro && <p className="aviso">{x.erro}</p>}</div>
        <button className="b q" disabled={!!t} onClick={() => gerar({ trechos: [x.id], refazer: !!g })} aria-label={g ? "Refazer este trecho" : "Gerar este trecho"}><RefreshCw size={16} /><span>{g ? "Refazer" : "Gerar"}</span></button>
        <button className="b q" aria-expanded={ab} aria-label="Ajustar trecho" onClick={() => setAberto(ab ? null : x.id)}>{ab ? <ChevronUp size={16} /> : <ChevronDown size={16} />}</button></div>
        {ab && <Ajuste x={x} p={p} trecho={trecho} acao={acao} modeloDe={x.modelo || p.elenco[x.falante]?.modelo || p.modelo} />}</article>; })}</section>)}</section>
      <aside className="painel"><h2>Voz</h2><EscolherModelo valor={p.modelo} onChange={(m) => mudar({ modelo: m, controles: {}, voz_id: modelo(m)?.vozes[0] ? `${m}.${modelo(m).vozes[0].id}` : null })} />{p.modelo && <EscolherVoz modelo={p.modelo} valor={p.voz_id} onChange={(v) => mudar({ voz_id: v })} />}
        {falantes.length > 0 && <><h2>Elenco</h2>{falantes.map((f) => { const e = p.elenco[f]; return <fieldset key={f}><legend>{f}</legend><EscolherModelo vazio="O mesmo do projeto" valor={e.modelo} onChange={(m) => mudar({ elenco: { [f]: { ...e, modelo: m, voz_id: modelo(m)?.vozes[0] ? `${m}.${modelo(m).vozes[0].id}` : null } } })} /><EscolherVoz vazio="A do projeto" modelo={e.modelo || p.modelo} valor={e.voz_id} onChange={(v) => mudar({ elenco: { [f]: { ...e, voz_id: v } } })} /></fieldset>; })}</>}
        <Chave rotulo="Usar a direção emocional" valor={p.usar_emocao} onChange={(v) => mudar({ usar_emocao: v })} /><Chave rotulo="Projeto comercial" ajuda="Impede modelo de uso só pessoal." valor={p.comercial} onChange={(v) => mudar({ comercial: v })} />{w && <Chave rotulo="Conferir e refazer sozinho" ajuda="O Whisper ouve cada trecho e tenta de novo quando faltam palavras." valor={conf} onChange={setConf} />}
        <h2>Ritmo</h2><Solta rotulo="Pausa entre frases" min={0} max={2} passo={0.05} sufixo=" s" valor={p.pausa_padrao} soltar={(v) => mudar({ pausa_padrao: v })} /><Solta rotulo="Pausa entre cenas" min={0} max={5} passo={0.1} sufixo=" s" valor={p.pausa_cena} soltar={(v) => mudar({ pausa_cena: v })} /><Solta rotulo="Velocidade no tratamento" min={0.7} max={1.4} passo={0.05} sufixo="x" valor={p.velocidade_pos} soltar={(v) => mudar({ velocidade_pos: v })} />
        {p.cenas.some((c) => c.trechos.some((x) => x.tempo_srt)) && <Chave rotulo="Encaixar nos tempos do SRT" valor={p.manter_tempos_srt} onChange={(v) => mudar({ manter_tempos_srt: v })} />}
        <details className="mais"><summary>Tratamento do áudio</summary><Solta rotulo="Volume final" min={-24} max={-9} passo={1} sufixo=" LUFS" valor={p.mestre.lufs} soltar={(v) => mestre({ lufs: v })} /><Solta rotulo="Teto de pico" min={-6} max={-0.5} passo={0.5} sufixo=" dB" valor={p.mestre.pico} soltar={(v) => mestre({ pico: v })} />
          <Chave rotulo="Tirar silêncio sobrando" valor={p.mestre.aparar} onChange={(v) => mestre({ aparar: v })} />{p.mestre.aparar && <Solta rotulo="Maior pausa dentro da frase" min={0.2} max={2} passo={0.1} sufixo=" s" valor={p.mestre.silencio_max} soltar={(v) => mestre({ silencio_max: v })} />}<Chave rotulo="Igualar o volume dos trechos" valor={p.mestre.nivelar} onChange={(v) => mestre({ nivelar: v })} /><Chave rotulo="Equalização de voz" valor={p.mestre.equalizar} onChange={(v) => mestre({ equalizar: v })} /><Chave rotulo="Compressão suave" valor={p.mestre.comprimir} onChange={(v) => mestre({ comprimir: v })} /><Solta rotulo="Entrada gradual" min={0} max={3} passo={0.1} sufixo=" s" valor={p.mestre.fade_in} soltar={(v) => mestre({ fade_in: v })} /><Solta rotulo="Saída gradual" min={0} max={3} passo={0.05} sufixo=" s" valor={p.mestre.fade_out} soltar={(v) => mestre({ fade_out: v })} /></details>
        <details className="mais"><summary>Entrega</summary>{["wav", "mp3", "flac"].map((f) => <Chave key={f} rotulo={f.toUpperCase()} valor={fmt.includes(f)} onChange={(v) => setFmt(v ? [...fmt, f] : fmt.filter((y) => y !== f))} />)}<Campo rotulo="Quadros por segundo do vídeo"><select value={p.fps} onChange={(e) => mudar({ fps: +e.target.value })}>{[23.976, 24, 25, 29.97, 30, 50, 59.94, 60].map((f) => <option key={f} value={f}>{num(f, 3)}</option>)}</select></Campo></details>
        <button className="b q mal" onClick={async () => { if (confirm(`Apagar o projeto “${p.nome}”?`)) try { await apagar("/projetos/" + id); ir("projetos"); } catch (e) { dizer(e.message, "erro"); } }}><Trash2 size={15} />Apagar projeto</button></aside></div></>;
}
/* régua que só grava quando a pessoa solta */
function Solta({ valor, soltar, ...r }) {
  const [v, setV] = useState(valor), t = useRef(null);
  useEffect(() => setV(valor), [valor]);
  return <Regua {...r} valor={v} onChange={(x) => { setV(x); clearTimeout(t.current); t.current = setTimeout(() => soltar(x), 450); }} />;
}
function Ajuste({ x, p, trecho, acao, modeloDe }) {
  const { cat, modelo } = useEstudio(), [tx, setTx] = useState(x.texto), [pr, setPr] = useState(x.preparado), m = modelo(modeloDe);
  useEffect(() => { setTx(x.texto); setPr(x.preparado); }, [x.texto, x.preparado]);
  return <div className="ajuste"><Campo rotulo="Texto da tela e da legenda"><textarea rows={2} value={tx} onChange={(e) => setTx(e.target.value)} onBlur={() => tx.trim() && tx !== x.texto && trecho(x.id, { texto: tx })} /></Campo>
    <Campo rotulo="Como será lido"><textarea rows={2} value={pr} onChange={(e) => setPr(e.target.value)} onBlur={() => pr.trim() && pr !== x.preparado && trecho(x.id, { preparado: pr })} /></Campo>{x.avisos?.map((a) => <p className="nota" key={a}>{a}</p>)}
    <div className="grade"><Campo rotulo="Emoção" ajuda={x.pistas?.length ? `Sugerida por: ${x.pistas.join(", ")}` : null}><select value={x.emocao} onChange={(e) => trecho(x.id, { emocao: e.target.value })}>{cat.emocoes.map((e) => <option key={e.id} value={e.id}>{e.nome}</option>)}</select></Campo><Solta rotulo="Intensidade" min={0.2} max={1} passo={0.05} valor={x.intensidade} soltar={(v) => trecho(x.id, { intensidade: v })} />
      <Solta rotulo="Pausa depois" min={0} max={5} passo={0.05} sufixo=" s" valor={x.pausa_depois ?? p.pausa_padrao} soltar={(v) => trecho(x.id, { pausa_depois: v })} /></div>
    {p.usar_emocao && x.emocao !== "neutro" && m && <Direcao modelo={m.id} emo={x.emocao} inten={x.intensidade} />}
    <details className="mais"><summary>Ajustes só deste trecho</summary><AjVoz x={x} modeloDe={modeloDe} trecho={trecho} /></details>
    {x.audios.length > 1 && <div className="takes"><span>Takes</span>{x.audios.map((a, i) => <span key={a.id} className={"take" + (a.id === x.gen ? " on" : "")}><Tocar url={urlAudio(a.id)} titulo={x.texto} /><button onClick={() => trecho(x.id, { gen: a.id })}>{i + 1}{a.id === x.gen ? " em uso" : " usar"}</button></span>)}</div>}
    <div className="fim"><button className="b q" onClick={() => acao(x.id, "subir")}>Subir</button><button className="b q" onClick={() => acao(x.id, "descer")}>Descer</button><button className="b q" onClick={() => acao(x.id, "inserir")}>Inserir depois</button><button className="b q mal" onClick={() => acao(x.id, "apagar")}>Apagar</button></div></div>;
}
function AjVoz({ x, modeloDe, trecho }) {
  const [c, setC] = useState(x.controles), [v, setV] = useState(x.velocidade_pos || 1), t = useRef(null);
  const depois = (d) => { clearTimeout(t.current); t.current = setTimeout(() => trecho(x.id, d), 450); };
  return <Controles modelo={modeloDe} valores={c} onChange={(n) => { setC(n); depois({ controles: n }); }} vel={v} onVel={(n) => { setV(n); depois({ velocidade_pos: n }); }} />;
}
