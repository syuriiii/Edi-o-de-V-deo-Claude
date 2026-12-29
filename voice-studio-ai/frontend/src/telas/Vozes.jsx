import { useState } from "react";
import { Heart, Pencil, RefreshCw, Trash2 } from "lucide-react";
import { apagar, api, patch, urlAudio } from "../api.js";
import { Campo, Chave, EscolherModelo, Geracao, Onda, Selo, Tocar, Topo, Vazio, useEstudio } from "../ui.jsx";

const GEN = ["Feminina", "Masculina", "Não informado"];
export function Biblioteca({ ir }) {
  const { vozes, modelo, cat, recarregar, dizer, aguardar } = useEstudio(), [f, setF] = useState({ busca: "", genero: "", modelo: "", origem: "", fav: false, disp: true }), [edit, setEdit] = useState(null), [indo, setIndo] = useState({});
  const p = (k) => (e) => setF({ ...f, [k]: e.target ? e.target.value : e });
  const vs = vozes.filter((v) => (!f.busca || [v.nome, v.timbre, v.personalidade, v.sotaque, v.descricao, v.idade].join(" ").toLowerCase().includes(f.busca.toLowerCase())) && (!f.genero || v.genero === f.genero) && (!f.modelo || v.modelos.includes(f.modelo)) && (!f.origem || v.origem === f.origem) && (!f.fav || v.favorito) && (!f.disp || v.disponivel));
  const amostra = async (v) => { setIndo((x) => ({ ...x, [v.id]: 1 })); try { await aguardar(await api(`/vozes/${v.id}/amostra`, {})); await recarregar(); } catch (e) { dizer(e.message, "erro"); } setIndo((x) => ({ ...x, [v.id]: 0 })); };
  const tirar = async (v) => { if (!confirm(`Apagar a voz “${v.nome}” e a amostra dela?`)) return; try { await apagar("/vozes/" + v.id); recarregar(); } catch (e) { dizer(e.message, "erro"); } };
  return <><Topo titulo="Biblioteca de vozes"><button className="b" onClick={() => ir("clonar")}>Clonar voz</button><button className="b p" onClick={() => ir("criar")}>Criar voz</button></Topo>
    <div className="filtros"><input type="search" placeholder="Buscar por nome, timbre ou sotaque" aria-label="Buscar voz" value={f.busca} onChange={p("busca")} />
      <select aria-label="Gênero vocal" value={f.genero} onChange={p("genero")}><option value="">Todos os gêneros</option>{GEN.map((g) => <option key={g}>{g}</option>)}</select>
      <select aria-label="Modelo" value={f.modelo} onChange={p("modelo")}><option value="">Todos os modelos</option>{cat?.modelos.filter((m) => !m.auxiliar).map((m) => <option key={m.id} value={m.id}>{m.nome}</option>)}</select>
      <select aria-label="Origem" value={f.origem} onChange={p("origem")}><option value="">Todas as origens</option><option value="pronta">Prontas</option><option value="criada">Criadas por descrição</option><option value="clonada">Clonadas</option></select>
      <Chave rotulo="Favoritas" valor={f.fav} onChange={p("fav")} /><Chave rotulo="Só as que posso usar agora" valor={f.disp} onChange={p("disp")} /></div>
    {vs.length === 0 && <Vazio><p>Nenhuma voz com estes filtros.</p></Vazio>}
    <div className="vozes">{vs.map((v) => <article className="voz" key={v.id}>
      <header>{v.amostra ? <Tocar url={urlAudio(v.amostra)} titulo={"Voz " + v.nome} grande /> : v.referencia ? <Tocar url={`/api/vozes/${v.id}/referencia`} titulo={"Amostra de " + v.nome} grande /> : <span className="inicial" aria-hidden="true">{v.nome[0]}</span>}
        <div><h3>{v.nome}</h3><small>{[v.genero !== "Não informado" && v.genero, v.idade, v.timbre].filter(Boolean).join(", ") || "Sem descrição"}</small></div>
        <button className={"b q" + (v.favorito ? " on" : "")} aria-label="Favoritar" aria-pressed={v.favorito} onClick={async () => { await patch("/vozes/" + v.id, { favorito: !v.favorito }); recarregar(); }}><Heart size={16} fill={v.favorito ? "currentColor" : "none"} /></button></header>
      {v.amostra && <Onda origem={`/geracoes/${v.amostra}/onda`} url={urlAudio(v.amostra)} titulo={"Voz " + v.nome} altura={30} />}
      <p className="voz-info">{v.sotaque && !v.sotaque.startsWith("Não") && <span>{v.sotaque}</span>}<Selo>{{ pronta: "Pronta", criada: "Criada por descrição", clonada: "Clonada" }[v.origem]}</Selo><span>{v.modelos.length === 1 ? modelo(v.modelos[0])?.nome : `Fala em ${v.modelos.length} modelos`}</span></p>
      {v.personalidade && <p className="nota">{v.personalidade}</p>}{v.consentimento && <p className="nota">Voz de {v.consentimento.dono}, com autorização declarada.</p>}{(v.avisos || []).map((a) => <p className="aviso" key={a}>{a}</p>)}
      <footer><button className="b q" onClick={() => setEdit(v)}><Pencil size={15} />Editar</button>{v.disponivel && <button className="b q" disabled={!!indo[v.id]} onClick={() => amostra(v)}><RefreshCw size={15} />{indo[v.id] ? "Gerando" : v.amostra ? "Nova amostra" : "Gerar amostra"}</button>}{v.origem !== "pronta" && <button className="b q mal" onClick={() => tirar(v)}><Trash2 size={15} />Apagar</button>}</footer>
    </article>)}</div>
    {edit && <Editar v={edit} fechar={() => setEdit(null)} />}</>;
}
function Dados({ d, setD }) {
  const c = (k, r, ph) => <Campo rotulo={r} key={k}><input value={d[k] || ""} placeholder={ph} onChange={(e) => setD({ ...d, [k]: e.target.value })} /></Campo>;
  return <div className="grade">{c("nome", "Nome", "Narrador da noite")}<Campo rotulo="Gênero vocal"><select value={d.genero || "Não informado"} onChange={(e) => setD({ ...d, genero: e.target.value })}>{GEN.map((g) => <option key={g}>{g}</option>)}</select></Campo>{c("idade", "Idade aparente", "adulto, 40 anos")}{c("timbre", "Timbre", "grave, aveludado")}{c("personalidade", "Personalidade", "calmo, confiável")}{c("sotaque", "Sotaque", "paulista")}</div>;
}
function Editar({ v, fechar }) {
  const { recarregar, dizer } = useEstudio(), [d, setD] = useState(v);
  const salvar = async () => { try { await patch("/vozes/" + v.id, Object.fromEntries(["nome", "genero", "idade", "timbre", "personalidade", "sotaque", "idioma", "estilo", "texto_referencia", ...(v.origem !== "pronta" ? ["modelo"] : [])].map((k) => [k, d[k]]))); await recarregar(); fechar(); } catch (e) { dizer(e.message, "erro"); } };
  return <div className="veu" onClick={(e) => e.target === e.currentTarget && fechar()} onKeyDown={(e) => e.key === "Escape" && fechar()}><div className="janela" role="dialog" aria-label={"Editar " + v.nome}><h2>Editar voz</h2><Dados d={d} setD={setD} />
    <Campo rotulo="Estilo de interpretação" ajuda="Vai como direção em texto nos modelos que aceitam (VoxCPM2 e Qwen Vozes)."><input value={d.estilo || ""} onChange={(e) => setD({ ...d, estilo: e.target.value })} placeholder="calm, intimate, documentary tone" /></Campo>
    {v.origem !== "pronta" && <><EscolherModelo rotulo="Modelo preferido" valor={d.modelo} onChange={(m) => setD({ ...d, modelo: m })} filtro={(m) => v.modelos.includes(m.id)} vazio="Nenhum" /><Campo rotulo="O que é dito na amostra" ajuda="Tem de ser exatamente o que se ouve: melhora muito a semelhança."><textarea rows={3} value={d.texto_referencia || ""} onChange={(e) => setD({ ...d, texto_referencia: e.target.value })} /></Campo></>}
    <div className="fim"><button className="b" onClick={fechar}>Cancelar</button><button className="b p" onClick={salvar}>Salvar</button></div></div></div>;
}
const TESTE = "Olá! Esta é a minha voz. Hoje eu vou contar uma história simples, que começou com uma decisão difícil.";
const MODELOS_DESC = ["Homem brasileiro maduro, voz grave e calorosa, narrador de documentário, ritmo calmo", "Mulher brasileira jovem, voz clara e próxima, sorridente, ritmo de vídeo curto", "Senhora brasileira de 70 anos, voz doce e rouca, conta histórias devagar", "Menino brasileiro de 10 anos, curioso e animado"];
export function Criar({ ir }) {
  const { dizer, aguardar, recarregar, cat } = useEstudio(), [modelo, setModelo] = useState(null), [desc, setDesc] = useState(""), [texto, setTexto] = useState(TESTE), [n, setN] = useState(2), [res, setRes] = useState([]), [indo, setIndo] = useState(false), [esc, setEsc] = useState(null), [d, setD] = useState({});
  const pode = cat?.modelos.some((m) => m.instalado && m.recursos.includes("desenho"));
  const gerar = async () => {
    setIndo(true); setRes([]); setEsc(null);
    try { const ts = []; for (let i = 0; i < n; i++) ts.push(aguardar(await api("/gerar", { modelo, descricao: desc, texto, preparar: true })).then(async (r) => { const g = await api("/geracoes/" + r.geracao); setRes((x) => [...x, g]); })); const fim = await Promise.allSettled(ts), erro = fim.find((x) => x.status === "rejected"); if (erro) dizer(erro.reason.message, "erro"); } catch (e) { dizer(e.message, "erro"); }
    setIndo(false);
  };
  const salvar = async () => { try { await api("/vozes/de-geracao", { geracao: esc, dados: d }); await recarregar(); dizer("Voz salva na biblioteca"); ir("vozes"); } catch (e) { dizer(e.message, "erro"); } };
  return <><Topo titulo="Criar voz" texto="Descreva uma voz original, ouça algumas versões e salve a que gostar. A versão escolhida vira a amostra fixa do perfil, para a voz sair igual em todo projeto." />
    {!pode && cat ? <Vazio><p>Criar voz por descrição precisa do VoxCPM2 ou do Qwen3-TTS 1.7B Criação.</p><button className="b p" onClick={() => ir("modelos")}>Ver modelos</button></Vazio> : <div className="duas"><section className="papel">
      <Campo rotulo="Descrição da voz"><textarea rows={4} value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Idade, timbre, ritmo, clima" /></Campo>
      <div className="fichas">{MODELOS_DESC.map((x) => <button key={x} className="ficha" onClick={() => setDesc(x)}>{x}</button>)}</div>
      <Campo rotulo="Texto de teste" ajuda="Dez segundos de fala dão uma amostra boa para o perfil."><textarea rows={3} value={texto} onChange={(e) => setTexto(e.target.value)} /></Campo></section>
      <aside className="painel"><EscolherModelo valor={modelo} onChange={setModelo} filtro={(m) => m.recursos.includes("desenho")} /><Campo rotulo="Versões"><select value={n} onChange={(e) => setN(+e.target.value)}>{[1, 2, 3, 4].map((x) => <option key={x}>{x}</option>)}</select></Campo><p className="nota">Não descreva a voz de uma pessoa real. Para isso existe a clonagem autorizada.</p><button className="b p g" disabled={indo || !modelo || !desc.trim() || !texto.trim()} onClick={gerar}>{indo ? "Criando" : "Criar versões"}</button></aside></div>}
    {res.length > 0 && <section className="lista"><h2>Versões</h2>{res.map((g) => <Geracao key={g.id} g={g} compacto onMudar={(x) => setRes((r) => r.map((y) => (y.id === x.id ? x : y)))} extra={<button className={"b" + (esc === g.id ? " p" : "")} onClick={() => setEsc(g.id)}>{esc === g.id ? "Escolhida" : "Escolher"}</button>} />)}</section>}
    {esc && <section className="papel"><h2>Salvar perfil</h2><Dados d={d} setD={setD} /><div className="fim"><button className="b p" disabled={!d.nome?.trim()} onClick={salvar}>Salvar na biblioteca</button></div></section>}</>;
}
export function Clonar({ ir }) {
  const { dizer, recarregar, aguardar, cat } = useEstudio(), [arq, setArq] = useState(null), [d, setD] = useState({}), [dono, setDono] = useState(""), [ok, setOk] = useState(false), [tx, setTx] = useState(""), [ini, setIni] = useState(0), [modelo, setModelo] = useState(null), [indo, setIndo] = useState(false);
  const enviar = async () => {
    const f = new FormData(); f.set("audio_ref", arq); f.set("dono", dono); f.set("autorizado", ok); f.set("texto_referencia", tx); f.set("inicio", ini || 0); f.set("modelo", modelo || "");
    for (const k of ["nome", "genero", "idade", "sotaque"]) if (d[k]) f.set(k, d[k]);
    setIndo(true);
    try { const r = await api("/vozes/clonar", f); if (r.voz.timbre !== d.timbre || d.personalidade) await api("/vozes/" + r.voz.id, { timbre: d.timbre || "", personalidade: d.personalidade || "" }, "PATCH"); r.voz.avisos.forEach((a) => dizer(a, "erro")); if (r.tarefa) await aguardar(r.tarefa).catch((e) => dizer("A voz foi salva, mas a transcrição falhou: " + e.message, "erro")); await recarregar(); dizer("Voz salva. Confira a transcrição da amostra em Editar."); ir("vozes"); } catch (e) { dizer(e.message, "erro"); }
    setIndo(false);
  };
  return <><Topo titulo="Clonar voz" texto="Só a sua voz ou a de quem autorizou. A gravação fica neste computador." />
    <div className="duas"><section className="papel">
      <Campo rotulo="Gravação" ajuda="De 10 a 20 segundos, uma pessoa só, sem música e sem eco."><input type="file" accept="audio/*,video/mp4,video/quicktime" onChange={(e) => setArq(e.target.files[0])} /></Campo>
      {arq && <Previa arq={arq} />}
      <Campo rotulo="Começar em (segundos)" ajuda="Pule a introdução: os primeiros segundos costumam ser os piores."><input type="number" min={0} step={0.5} value={ini} onChange={(e) => setIni(+e.target.value)} /></Campo>
      <Campo rotulo="O que é dito na gravação" ajuda={cat?.modelos.find((m) => m.id === "whisper")?.instalado ? "Em branco, o Whisper transcreve sozinho." : "Escreva exatamente o que se ouve."}><textarea rows={3} value={tx} onChange={(e) => setTx(e.target.value)} /></Campo>
      <h2>Perfil</h2><Dados d={d} setD={setD} /></section>
      <aside className="painel"><EscolherModelo rotulo="Modelo preferido" vazio="Decidir depois" valor={modelo} onChange={setModelo} filtro={(m) => m.recursos.includes("clonagem")} />
        <Campo rotulo="De quem é a voz"><input value={dono} onChange={(e) => setDono(e.target.value)} placeholder="Nome da pessoa" /></Campo>
        <Chave rotulo="A voz é minha ou tenho autorização desta pessoa para clonar e usar" valor={ok} onChange={setOk} />
        <button className="b p g" disabled={!arq || !ok || !dono.trim() || !d.nome?.trim() || indo} onClick={enviar}>{indo ? "Preparando a amostra" : "Salvar voz clonada"}</button></aside></div></>;
}
import { useEffect, useState as uS } from "react";
function Previa({ arq }) { const [u, setU] = uS(null); useEffect(() => { const x = URL.createObjectURL(arq); setU(x); return () => URL.revokeObjectURL(x); }, [arq]); return u && <audio controls src={u} className="previa" />; }
