import React, { useEffect, useState } from "react";
import {
  AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender,
  interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import config from "../public/config.json";
import captionsData from "../public/captions.json";

// Composição guiada por dados (config.json é gerado por gerar_projeto.py a partir do roteiro.json).
// Padrão aprovado pelo operador em 15/12/2026: branco + amarelo #FCF598, Poppins, liquid glass, entradas suaves.
const C: any = config;
const BR_ = "#FFFFFF";
const AMA = "#FCF598";
const FONT = "Poppins";
const SH = "0 2px 12px rgba(0,0,0,0.30)";
const SH_FORTE = "0 3px 16px rgba(0,0,0,0.38)";
const FPS = 30;
const s2f = (s: number) => Math.round(s * FPS);
const soft = Easing.bezier(0.33, 0, 0.15, 1);

const PESOS: [string, number][] = [["Poppins-Medium", 500], ["Poppins-SemiBold", 600], ["Poppins-Bold", 700], ["Poppins-ExtraBold", 800]];
const useFont = () => {
  const [h] = useState(() => delayRender("fontes"));
  useEffect(() => {
    Promise.all(PESOS.map(([arq, w]) => new FontFace(FONT, `url(${staticFile(`fonts/${arq}.ttf`)})`, { weight: String(w) }).load()
      .then((ff) => (document.fonts as any).add(ff)))).then(() => continueRender(h)).catch(() => continueRender(h));
  }, [h]);
};

// ---------- câmera ----------
type K = { t: number; s: number; x: number };
const CAM: K[] = C.camera;
const camAt = (t: number) => {
  let i = 0;
  while (i < CAM.length - 1 && CAM[i + 1].t <= t) i++;
  const a = CAM[i], b = CAM[i + 1];
  if (!b) return a;
  const p = interpolate(t, [a.t, b.t], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  return { s: a.s + (b.s - a.s) * p, x: a.x + (b.x - a.x) * p };
};
const Base: React.FC = () => {
  const f = useCurrentFrame();
  const { s, x } = camAt(f / FPS);
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <AbsoluteFill style={{ transform: `translateX(${x}px) scale(${s})`, transformOrigin: "50% 38%" }}>
        <OffthreadVideo src={staticFile("base.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- B-roll ----------
const BRollClip: React.FC<{ b: any }> = ({ b }) => {
  const f = useCurrentFrame();
  const d = s2f(b.t1 - b.t0);
  const inP = interpolate(f, [0, 10], [0, 1], { extrapolateRight: "clamp", easing: soft });
  const outP = interpolate(f, [d - 7, d], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  const sc = interpolate(f, [0, d], [1.08, 1.0]) * (1.12 - 0.12 * inP);
  return (
    <AbsoluteFill style={{ opacity: inP * outP, filter: `blur(${(1 - inP) * 10 + (1 - outP) * 6}px)` }}>
      <OffthreadVideo src={staticFile(b.src)} startFrom={s2f(b.from)} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: b.pos, transform: `scale(${sc})` }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 30%)" }} />
    </AbsoluteFill>
  );
};

// ---------- linguagem de motion: liquid glass + entradas suaves ----------
const Glass: React.FC<{ style?: React.CSSProperties; radius?: number; children: React.ReactNode }> = ({ style, radius = 44, children }) => (
  <div style={{
    position: "relative", borderRadius: radius, overflow: "hidden",
    background: "linear-gradient(150deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.04) 45%, rgba(255,255,255,0.10) 100%), rgba(22,20,24,0.40)",
    backdropFilter: "blur(28px) saturate(160%) brightness(0.62)", WebkitBackdropFilter: "blur(28px) saturate(160%) brightness(0.62)",
    border: "1px solid rgba(255,255,255,0.42)",
    boxShadow: "inset 0 1.5px 0 rgba(255,255,255,0.7), inset 0 -1px 0 rgba(255,255,255,0.14), inset 0 0 30px rgba(255,255,255,0.10), 0 16px 44px rgba(0,0,0,0.16)",
    ...style,
  }}>
    <div style={{ position: "absolute", inset: 0, background: "radial-gradient(120% 70% at 18% -10%, rgba(255,255,255,0.30) 0%, rgba(255,255,255,0) 55%)", pointerEvents: "none" }} />
    <div style={{ position: "relative" }}>{children}</div>
  </div>
);
const entra = (f: number, at: number, dur = 18) => {
  const p = interpolate(f, [at, at + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  return { opacity: p, transform: `translateY(${(1 - p) * 18}px) scale(${0.97 + 0.03 * p})`, filter: `blur(${(1 - p) * 6}px)` };
};
const sai = (f: number, d: number) => {
  const p = interpolate(f, [d - 12, d], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  return { opacity: p, filter: `blur(${(1 - p) * 6}px)` };
};
const T = (extra: React.CSSProperties): React.CSSProperties => ({ fontFamily: FONT, ...extra });

// título lateral: frase branca + palavra-chave amarela em caixa alta; o rosto vai para o outro lado (zoom lateral na câmera)
const TituloLateral: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  const side = m.lado || "left";
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", top: m.top ?? 640, [side]: 52, width: 470, ...T({ textAlign: side }) }}>
        <div style={{ ...entra(f, 0), fontSize: 44, fontWeight: 600, color: BR_, lineHeight: 1.1, textShadow: SH }}>{m.kicker}</div>
        {m.linhas.map((l: string, i: number) => (
          <div key={i} style={{ overflow: "hidden", paddingTop: 4 }}>
            <div style={{ ...entra(f, 6 + i * 4, 20), fontSize: m.tamanho ?? 82, fontWeight: 800, color: AMA, lineHeight: 1.0, letterSpacing: -1, textShadow: SH_FORTE }}>{l}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// cartão de vidro: kicker branco, destaque amarelo, barra opcional (linha do tempo) e rodapé
const Cartao: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [8, 44], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", left: 80, right: 80, top: m.top ?? 1060, ...entra(f, 0, 20) }}>
        <Glass style={{ padding: "34px 50px 30px" }}>
          {m.kicker && <div style={T({ fontSize: 36, fontWeight: 500, color: BR_ })}>{m.kicker}</div>}
          <div style={T({ fontSize: m.tamanho ?? 70, fontWeight: 800, color: AMA, lineHeight: 1.05, textShadow: SH })}>{m.destaque}</div>
          {m.barra && (
            <div style={{ position: "relative", height: 44, marginTop: 18 }}>
              <div style={{ position: "absolute", top: 20, left: 0, right: 0, height: 3, borderRadius: 2, background: "rgba(255,255,255,0.35)" }} />
              <div style={{ position: "absolute", top: 19, left: 0, width: `${p * 100}%`, height: 5, borderRadius: 3, background: AMA }} />
              <div style={{ position: "absolute", top: 12, left: `calc(${p * 100}% - 10px)`, width: 20, height: 20, borderRadius: 10, background: AMA, boxShadow: "0 0 18px rgba(252,245,152,0.8)" }} />
            </div>
          )}
          {m.barra && (
            <div style={T({ display: "flex", justifyContent: "space-between", fontSize: 28, fontWeight: 500, color: "rgba(255,255,255,0.88)" })}>
              <span>{m.barra[0]}</span><span style={{ opacity: 0.4 + 0.6 * p }}>{m.barra[1]}</span>
            </div>
          )}
          {m.rodape && <div style={{ ...entra(f, 16), ...T({ fontSize: 28, fontWeight: 500, color: "rgba(255,255,255,0.9)", marginTop: 10 }) }}>{m.rodape}</div>}
        </Glass>
      </div>
    </AbsoluteFill>
  );
};

// estatística: número grande amarelo contando + texto
const Stat: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [6, 42], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", left: 70, right: 70, top: m.top ?? 1030, ...entra(f, 0, 20) }}>
        <Glass style={{ padding: "26px 44px", display: "flex", alignItems: "center", gap: 30 }}>
          <div style={T({ fontSize: 168, fontWeight: 800, color: AMA, letterSpacing: -4, lineHeight: 1, textShadow: SH, minWidth: 330 })}>
            {Math.round(m.valor * p)}<span style={{ fontSize: 96 }}>{m.sufixo ?? ""}</span>
          </div>
          <div style={T({})}>
            <div style={{ ...entra(f, 12), fontSize: 40, fontWeight: 700, color: BR_, lineHeight: 1.12, textShadow: SH }}>{m.texto}</div>
            {m.subtexto && <div style={{ ...entra(f, 20), fontSize: 29, fontWeight: 500, color: "rgba(255,255,255,0.9)", marginTop: 10, lineHeight: 1.2 }}>{m.subtexto}</div>}
          </div>
        </Glass>
        {m.fonte && <div style={{ ...entra(f, 28), ...T({ fontSize: 22, fontWeight: 500, color: "rgba(255,255,255,0.85)", textShadow: SH, marginTop: 10, textAlign: "right" }) }}>{m.fonte}</div>}
      </div>
    </AbsoluteFill>
  );
};

// número de item (listas: "1", "2"...) com rótulo
const Numero: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", left: 70, ...(m.compacto ? {} : { right: 70 }), top: m.top ?? 1060, ...entra(f, 0, 16) }}>
        <Glass style={{ padding: "20px 44px", display: "flex", alignItems: "center", gap: 34 }}>
          <div style={T({ fontSize: 150, fontWeight: 800, color: AMA, lineHeight: 1, letterSpacing: -4, textShadow: SH })}>{m.num}</div>
          <div style={T({})}>
            {m.kicker && <div style={{ ...entra(f, 8), fontSize: 30, fontWeight: 500, color: "rgba(255,255,255,0.9)" }}>{m.kicker}</div>}
            <div style={{ ...entra(f, 10), fontSize: m.tamanho ?? 46, fontWeight: 700, color: BR_, lineHeight: 1.12, textShadow: SH }}>{m.rotulo}</div>
          </div>
        </Glass>
      </div>
    </AbsoluteFill>
  );
};

// comparação: dois cartões lado a lado
const Comparacao: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", left: 50, right: 50, top: m.top ?? 1010, display: "flex", gap: 22 }}>
        {m.colunas.map((c: any, i: number) => (
          <div key={i} style={{ flex: 1, ...entra(f, i * 8, 18) }}>
            <Glass radius={40} style={{ padding: "26px 28px 24px" }}>
              <div style={T({ fontSize: 46, fontWeight: 800, color: AMA, textShadow: SH })}>{c.titulo}</div>
              {c.linhas.map((l: string, k: number) => (
                <div key={k} style={{ ...entra(f, 14 + i * 8 + k * 6, 16), ...T({ fontSize: 30, fontWeight: 600, color: BR_, marginTop: 10, lineHeight: 1.18 }) }}>{l}</div>
              ))}
            </Glass>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// lista de pílulas de vidro na coluna direita (itens entram no tempo da fala)
const Chips: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", top: m.top ?? 540, right: 44, width: 470, display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 16, fontFamily: FONT }}>
        <div style={{ ...entra(f, 0), fontSize: 34, fontWeight: 600, color: BR_, textShadow: SH, marginBottom: 4 }}>{m.titulo}{m.destaque && <> <span style={{ color: AMA }}>{m.destaque}</span></>}</div>
        {m.itens.map((it: any, i: number) => (
          <div key={i} style={entra(f, s2f(it.t - m.t0), 16)}>
            <Glass radius={40} style={{ padding: "13px 30px", maxWidth: 470 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 14, fontSize: it.txt.length > 22 ? 30 : 38, fontWeight: 600, color: BR_, lineHeight: 1.12 }}>
                <span style={{ width: 12, height: 12, minWidth: 12, borderRadius: 6, background: AMA, display: "inline-block", boxShadow: "0 0 10px rgba(252,245,152,0.7)" }} />{it.txt}
              </div>
            </Glass>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// lista de pares/linhas dentro de um cartão (itens entram no tempo da fala)
const Pares: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", left: 80, right: 80, top: m.top ?? 1000, ...entra(f, 0, 20) }}>
        <Glass style={{ padding: "30px 46px 30px" }}>
          <div style={T({ fontSize: 36, fontWeight: 600, color: BR_, textShadow: SH })}>{m.titulo}{m.destaque && <> <span style={{ color: AMA, fontWeight: 800 }}>{m.destaque}</span></>}</div>
          {m.itens.map((it: any, i: number) => (
            <div key={i} style={{ ...entra(f, s2f(it.t - m.t0), 16), display: "flex", alignItems: "center", gap: 18, marginTop: 14 }}>
              <span style={{ width: 14, height: 14, minWidth: 14, borderRadius: 7, background: AMA, boxShadow: "0 0 12px rgba(252,245,152,0.75)" }} />
              <span style={T({ fontSize: it.txt.length > 26 ? 38 : 46, fontWeight: 700, color: BR_, lineHeight: 1.1, textShadow: SH })}>{it.txt}</span>
            </div>
          ))}
        </Glass>
      </div>
    </AbsoluteFill>
  );
};

// cartões de foto (banco de imagens): lateral (esquerda/direita, empilhados) ou no topo; legenda e crédito da licença
const Imagem: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  const lado = m.lado || "left";
  const topo = lado === "topo";
  const W = topo ? (m.largura ?? 820) : 470;
  const alturaTotal = m.altura ?? (topo ? 330 : 760);
  const gap = 20;
  const imgs = m.imgs;
  const h = topo ? alturaTotal : (alturaTotal - gap * (imgs.length - 1)) / imgs.length;
  const box: React.CSSProperties = topo ? { left: (1080 - W) / 2, top: m.top ?? 175 } : { [lado]: 44, top: m.top ?? 250 };
  const dir = lado === "right" ? 1 : -1;
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", width: W, display: "flex", flexDirection: "column", gap, ...box }}>
        {imgs.map((im: any, i: number) => {
          const at = s2f((im.t ?? m.t0) - m.t0);
          const p = interpolate(f, [at, at + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
          const kb = 1.0 + 0.07 * interpolate(f, [at, at + 150], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          return (
            <div key={i} style={{ height: h, position: "relative", borderRadius: 40, overflow: "hidden", opacity: p, transform: `translate${topo ? "Y" : "X"}(${(1 - p) * (topo ? -50 : 70 * dir)}px) scale(${0.94 + 0.06 * p})`, filter: `blur(${(1 - p) * 8}px)`,
              border: "1.5px solid rgba(255,255,255,0.6)", boxShadow: "0 18px 50px rgba(0,0,0,0.38), inset 0 0 0 1px rgba(255,255,255,0.12)" }}>
              <Img src={staticFile(im.src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: im.pos ?? "50% 50%", transform: `scale(${(im.zoom ?? 1) * kb})` }} />
              <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
              {im.label && (
                <div style={{ position: "absolute", left: 18, bottom: 16, padding: "7px 20px", borderRadius: 30, background: "rgba(22,20,24,0.55)", border: "1px solid rgba(255,255,255,0.4)", backdropFilter: "blur(14px)",
                  ...T({ fontSize: 30, fontWeight: 700, color: AMA, letterSpacing: 0.5, textShadow: SH }) }}>{im.label}</div>
              )}
              {im.credito && <div style={{ position: "absolute", left: 14, top: 10, ...T({ fontSize: 15, fontWeight: 500, color: "rgba(255,255,255,0.85)", textShadow: "0 1px 6px rgba(0,0,0,0.8)" }) }}>{im.credito}</div>}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ondas (ilustrativo)
const Ondas: React.FC<{ m: any; d: number }> = ({ m, d }) => {
  const f = useCurrentFrame();
  const W = 820, H = 190;
  const onda = (amp: number, freq: number, ph: number) => {
    let s = "";
    for (let x = 0; x <= W; x += 6) {
      const y = H / 2 + amp * Math.sin(x * freq + ph + f * 0.06) * (0.6 + 0.4 * Math.sin(x * 0.005 + ph * 1.7));
      s += `${x === 0 ? "M" : "L"}${x},${y.toFixed(1)} `;
    }
    return s;
  };
  const draw = interpolate(f, [6, 46], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: soft });
  return (
    <AbsoluteFill style={sai(f, d)}>
      <div style={{ position: "absolute", left: 80, right: 80, top: m.top ?? 1040, ...entra(f, 0, 20) }}>
        <Glass style={{ padding: "30px 40px 24px" }}>
          <div style={T({ fontSize: 40, fontWeight: 600, color: BR_, textShadow: SH })}>{m.titulo} <span style={{ color: AMA, fontWeight: 800 }}>{m.destaque}</span></div>
          <svg width={W} height={H} style={{ marginTop: 6, overflow: "visible" }}>
            <defs><clipPath id="rev"><rect x={0} y={-20} width={W * draw} height={H + 40} /></clipPath></defs>
            <g clipPath="url(#rev)">
              <path d={onda(58, 0.016, 0)} stroke={AMA} strokeWidth={5} fill="none" strokeLinecap="round" />
              <path d={onda(44, 0.022, 2.2)} stroke={BR_} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.85} />
            </g>
          </svg>
          <div style={T({ display: "flex", gap: 34, fontSize: 28, fontWeight: 600, color: BR_ })}>
            <span><span style={{ color: AMA }}>━</span> {m.legenda[0]}</span><span><span style={{ opacity: 0.85 }}>━</span> {m.legenda[1]}</span>
            <span style={{ marginLeft: "auto", fontSize: 20, fontWeight: 500, opacity: 0.7, alignSelf: "center" }}>ilustrativo</span>
          </div>
        </Glass>
      </div>
    </AbsoluteFill>
  );
};

const MOTION: Record<string, React.FC<{ m: any; d: number }>> = {
  titulo_lateral: TituloLateral, cartao: Cartao, stat: Stat, numero: Numero, comparacao: Comparacao, chips: Chips, pares: Pares, imagem: Imagem, ondas: Ondas,
};

// ---------- legenda: branca, palavra falada em amarelo ----------
type Wd = { t: string; i: number; f: number };
type Page = { start: number; end: number; words: Wd[] };
const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const page = (captionsData as Page[]).find((p) => t >= p.start && t < p.end);
  if (!page) return null;
  const pin = interpolate(t, [page.start, page.start + 0.16], [0, 1], { extrapolateRight: "clamp", easing: soft });
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: ((C.legenda_janelas || []).find((j: any) => t >= j.t0 && t < j.t1 && j.top)?.top) ?? C.legenda_top ?? 292,
        left: 60 + Math.max(0, ((C.legenda_janelas || []).find((j: any) => t >= j.t0 && t < j.t1 && j.dx)?.dx) ?? 0),
        right: 60 + Math.max(0, -(((C.legenda_janelas || []).find((j: any) => t >= j.t0 && t < j.t1 && j.dx)?.dx) ?? 0)), textAlign: "center", fontFamily: FONT, fontWeight: 700, fontSize: 62,
        lineHeight: 1.12, letterSpacing: -0.3, opacity: pin, transform: `translateY(${(1 - pin) * 10}px)` }}>
        {page.words.map((w, k) => {
          const cur = t >= w.i - 0.03 && t < w.f + 0.08;
          const dito = t >= w.i - 0.03;
          return <span key={k} style={{ display: "inline-block", margin: "0 13px", color: cur ? AMA : BR_, opacity: dito ? 1 : 0.6, textShadow: SH_FORTE }}>{w.t}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};

const G = (t0: number, t1: number, el: React.ReactNode, key: string) => (
  <Sequence key={key} from={s2f(t0)} durationInFrames={Math.max(1, s2f(t1 - t0))}>{el}</Sequence>
);

export const Gyo: React.FC = () => {
  useFont();
  const { durationInFrames } = useVideoConfig();
  const end = durationInFrames / FPS;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Base />
      {C.broll.map((b: any, i: number) => G(b.t0, Math.min(b.t1, end), <BRollClip b={b} />, "b" + i))}
      {C.motion.map((m: any, i: number) => {
        const Comp = MOTION[m.tipo];
        const t1 = Math.min(m.t1, end);
        return Comp ? G(m.t0, t1, <Comp m={m} d={s2f(t1 - m.t0) + (m.t1 >= end ? 20 : 0)} />, "m" + i) : null;
      })}
      <Captions />
      <Audio src={staticFile("base.mp4")} />
      <Audio src={staticFile(C.musica)} volume={(fr) => interpolate(fr, [0, 30, durationInFrames - 45, durationInFrames], [0, C.musica_vol ?? 0.1, C.musica_vol ?? 0.1, 0], { extrapolateRight: "clamp" })} />
      {C.sfx.map(([src, t, v]: [string, number, number], i: number) => (
        <Sequence key={"s" + i} from={Math.max(0, s2f(t))} durationInFrames={75}><Audio src={staticFile(src)} volume={v} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
