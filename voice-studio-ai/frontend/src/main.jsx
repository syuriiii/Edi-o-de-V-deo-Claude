import { StrictMode, useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { AudioLines, Boxes, Clapperboard, Columns3, Drama, History, Layers, Library, Menu, MessagesSquare, Mic, Wand2, X } from "lucide-react";
import "@fontsource-variable/instrument-sans";
import "./estilo.css";
import { api, seg } from "./api.js";
import { Provedor, Tocar, useEstudio } from "./ui.jsx";
import Estudio from "./telas/Estudio.jsx";
import { Projetos } from "./telas/Projetos.jsx";
import { Biblioteca, Clonar, Criar } from "./telas/Vozes.jsx";
import { Comparador, Dialogos, Diretor, Historico, Lote, Modelos } from "./telas/Outras.jsx";

const TELAS = [["Produzir", [["estudio", "Estúdio de narração", AudioLines, Estudio], ["projetos", "Projetos audiovisuais", Clapperboard, Projetos], ["diretor", "Diretor emocional", Drama, Diretor], ["dialogos", "Diálogos", MessagesSquare, Dialogos], ["lote", "Lote", Layers, Lote]]],
  ["Vozes", [["vozes", "Biblioteca", Library, Biblioteca], ["criar", "Criar voz", Wand2, Criar], ["clonar", "Clonar voz", Mic, Clonar], ["comparar", "Comparador", Columns3, Comparador]]],
  ["Estúdio", [["historico", "Histórico", History, Historico], ["modelos", "Modelos", Boxes, Modelos]]]];
const TODAS = TELAS.flatMap((g) => g[1]);
const ler = () => { const [t, id] = location.hash.replace(/^#\/?/, "").split("/"); return { t: TODAS.some((x) => x[0] === t) ? t : "estudio", id }; };

function Barra() {
  const { tocando, pos, dur, irPara, tarefas } = useEstudio(), vivas = tarefas.filter((t) => !t.fim), t = vivas.find((x) => x.estado === "rodando") || vivas[0], [ab, setAb] = useState(false);
  if (!tocando && !t) return null;
  return <div className="rodape">{ab && <div className="fila"><h2>Fila</h2>{vivas.map((x) => <div className="arq" key={x.id}><span>{x.titulo}</span><small>{x.fase}</small><button className="b q" aria-label={"Cancelar " + x.titulo} onClick={() => api(`/tarefas/${x.id}/cancelar`, {})}><X size={16} /></button></div>)}{!vivas.length && <p className="nota">Nada na fila.</p>}</div>}
    {tocando && <div className="toca"><Tocar url={tocando.url} titulo={tocando.titulo} /><div><p>{tocando.titulo}</p><input type="range" aria-label="Posição" min={0} max={1000} value={dur ? (pos / dur) * 1000 : 0} onChange={(e) => irPara(e.target.value / 1000)} style={{ "--p": `${dur ? (pos / dur) * 100 : 0}%` }} /></div><small>{seg(pos)} de {seg(dur)}</small></div>}
    {t && <button className="faz" onClick={() => setAb(!ab)} aria-expanded={ab}><span><b>{t.motor ? `${t.motor}: ` : ""}{t.fase}</b><small>{t.itens ? `${t.item} de ${t.itens}, ` : ""}{seg(t.segundos)}{t.audio_gerado ? `, ${seg(t.audio_gerado)} de fala prontos` : ""}{vivas.length > 1 ? `, mais ${vivas.length - 1} na fila` : ""}</small></span><progress max={100} value={t.pct} /></button>}</div>;
}
function App() {
  const [r, setR] = useState(ler), [menu, setMenu] = useState(false), { fora } = useEstudio();
  useEffect(() => { const f = () => { setR(ler()); setMenu(false); scrollTo(0, 0); }; addEventListener("hashchange", f); return () => removeEventListener("hashchange", f); }, []);
  const ir = useCallback((t, id) => { location.hash = "/" + t + (id ? "/" + id : ""); }, []), Tela = TODAS.find((x) => x[0] === r.t)[3];
  return <><button className="b abre" aria-label="Menu" aria-expanded={menu} onClick={() => setMenu(!menu)}>{menu ? <X size={20} /> : <Menu size={20} />}</button>
    <nav className={menu ? "on" : ""} aria-label="Áreas do estúdio"><a className="marca" href="#/estudio"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M5 13v6M11 8v16M17 11v10M23 5v22M29 13v6" /></svg><span>Voice Studio AI</span></a>{TELAS.map(([g, ts]) => <div key={g}><small>{g}</small>{ts.map(([k, n, I]) => <a key={k} href={"#/" + k} aria-current={r.t === k ? "page" : undefined}><I size={18} />{n}</a>)}</div>)}</nav>
    <main>{fora && <p className="aviso">O estúdio não está respondendo. Abra o Voice Studio AI de novo no terminal.</p>}<Tela ir={ir} id={r.id} /></main><Barra /></>;
}
createRoot(document.getElementById("root")).render(<StrictMode><Provedor><App /></Provedor></StrictMode>);
