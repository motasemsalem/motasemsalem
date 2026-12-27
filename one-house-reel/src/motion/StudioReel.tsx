import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { backOut, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import films from "./studios.json";

// The kitchen, wardrobe and whole-home studios, filmed tap by tap on the real site (scripts/studio-guide/studios.js) and cut to the voice (edit.py).
type Box = number[];
type Shot = { id: string; at: number; n: number; rate: number; box: Box | null; path: Box | null; cut: boolean };
type Film = { url: string; short?: string; hook: string[]; open: string; openN: number; hookEnd: number; site: number | null; page: number; order: [number, Box]; card: number; end: number; shots: Shot[]; steps: [number, string][]; zooms: number[][] };
export type StudioName = "kitchen" | "wardrobe" | "home";
const FILMS = films as unknown as Record<StudioName, Film>;
const V0 = 0.3, F = (s: number) => Math.round((s + V0) * 24);
export const studioFrames = (n: StudioName) => F(FILMS[n].end);

const W = 800, K = W / 390, BAR = 92, X0 = 140, Y0 = 318, H = 720 * K, NUM = "١٢٣٤٥٦٧٨";
const soft = (k: number) => { const q = Math.min(1, Math.max(0, k)); return q * q * (3 - 2 * q); };

const Finger: React.FC<{ x: number; y: number; tap: number; down: number; k: number }> = ({ x, y, tap, down, k }) => (
  <div style={{ position: "absolute", left: x - 85, top: y - 85, width: 170, height: 170, opacity: k }}>
    <div style={{ position: "absolute", inset: 0, borderRadius: 90, border: `9px solid ${BRAND.red}`, opacity: tap > 0 && tap < 1 ? 1 - tap : 0, transform: `scale(${0.5 + tap * 1.1})` }} />
    <div style={{ position: "absolute", inset: 42, borderRadius: 60, background: "rgba(225,7,26,.88)", border: "7px solid white", boxSizing: "border-box", boxShadow: "0 12px 34px rgba(0,0,0,.45)", transform: `scale(${1 - 0.24 * Math.max(down, Math.sin(Math.PI * Math.min(1, Math.max(0, (tap + 0.25) * 1.6))))})` }} />
  </div>
);

export const StudioReel: React.FC<{ film: StudioName; sound: boolean }> = ({ film, sound }) => {
  const f = useCurrentFrame(), M = FILMS[film], HOOK = F(M.hookEnd), CARD = F(M.card), PAGE = M.site === null ? 0 : F(M.page), SITE = M.site === null ? 0 : F(M.site);
  const src = (id: string, i: number | string) => staticFile(`reels/st-${film}/${id}/${typeof i === "number" ? String(i).padStart(3, "0") : i}.jpg`);
  const shots = M.shots.map((s) => ({ ...s, f: F(s.at) }));
  const i = shots.filter((s) => f >= s.f).length - 1, cur = shots[i], next = shots[i + 1];
  const last = (s: (typeof shots)[number]) => src(s.id, Math.min(s.n - 1, Math.max(0, Math.floor((f - s.f) * s.rate))));
  // the picture on the phone, the one it replaces, and how far the change has gone
  let a: string, b: string | undefined, k = 1, slide = 0;
  if (!cur) {
    const opening = src(M.open, Math.min(M.openN - 1, Math.floor((f * (M.openN - 1)) / Math.max(1, HOOK - 6))));
    a = f < Math.max(HOOK, PAGE) && M.site !== null ? opening : M.site === null ? opening : src("open", 0);
    if (next && !next.cut && f >= next.f - 8 && f >= PAGE) { b = a; a = src(next.id, "pre"); k = ramp(f, next.f - 8, next.f - 5); }
  } else {
    a = last(cur);
    if (cur.cut && f < cur.f + 9) { b = i ? src(shots[i - 1].id, shots[i - 1].n - 1) : src(M.open, M.openN - 1); slide = 1 - ramp(f, cur.f, cur.f + 9, easeInOut); }
    if (next && !next.cut) { const lead = Math.min(10, Math.floor((next.f - cur.f) / 2)); if (f >= next.f - lead) { b = a; a = src(next.id, "pre"); k = ramp(f, next.f - lead, next.f - lead + 3); } }
  }
  // the finger: rests where it last touched, leaves in time for the next touch, and follows a drag
  const marks = [...shots.filter((s) => s.box || s.path).map((s) => ({ at: s.f, len: s.path ? (s.n - 6) / s.rate : 0, p0: s.path ? [s.path[0], s.path[1]] : [s.box![0] + s.box![2] / 2, s.box![1] + s.box![3] / 2], p1: s.path ? [s.path[2], s.path[3]] : null })), { at: F(M.order[0]), len: 0, p0: [M.order[1][0] + M.order[1][2] / 2, M.order[1][1] + M.order[1][3] / 2], p1: null as number[] | null }];
  const mi = marks.findIndex((m) => f < m.at + Math.max(7, m.len + 3)), m = marks[mi < 0 ? marks.length - 1 : mi], p = marks[Math.max(0, (mi < 0 ? marks.length : mi) - 1)];
  const from = p === m ? [m.p0[0] + 60, m.p0[1] + 90] : p.p1 ?? p.p0, free = m.at - (p === m ? 0 : p.at + p.len), gap = Math.max(4, Math.min(14, free - 6)), go = ramp(f, m.at - gap - 1, m.at - 1, easeInOut), d = m.p1 ? soft((f - m.at + 1) / Math.max(1, m.len)) : 0;
  const px = m.p1 && f >= m.at ? m.p0[0] + (m.p1[0] - m.p0[0]) * d : from[0] + (m.p0[0] - from[0]) * go, py = m.p1 && f >= m.at ? m.p0[1] + (m.p1[1] - m.p0[1]) * d : from[1] + (m.p0[1] - from[1]) * go;
  const seen = f >= CARD || f < F(M.shots[0].at) - 14 ? 0 : Math.max(p === m ? 0 : 1 - ramp(f, p.at + p.len + 8, p.at + p.len + 13), ramp(f, m.at - gap - 4, m.at - gap));
  let z = 1 + 0.008 * Math.sin(f / 34), oy = 45;
  for (const [t0, t1, amt, at] of M.zooms) { const q = ramp(f, F(t0), F(t0) + 16, easeInOut) * (1 - ramp(f, F(t1) - 4, F(t1) + 9, easeInOut)); if (q > 0) { z += amt * q; oy = at; } }
  const typed = M.site === null ? 0 : Math.floor(ramp(f, SITE, PAGE - 4, (x) => x) * M.url.length), load = M.site !== null && f >= HOOK && f < PAGE, card = ramp(f, CARD, CARD + 12, easeOut), hook = 1 - ramp(f, HOOK - 5, HOOK);
  const si = M.steps.filter((s) => f >= F(s[0])).length - 1, st = si >= 0 && f < CARD ? M.steps[si] : null, sk = st ? ramp(f, F(st[0]), F(st[0]) + 9, backOut) : 0;
  const pic = (u: string, o = 1, x = 0) => <Img src={u} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o, transform: x ? `translateX(${x * W}px)` : undefined }} />;
  return (
    <AbsoluteFill style={{ background: "#0a1730", overflow: "hidden" }}>
      <Img src={a} style={{ position: "absolute", width: 2700, height: 2700 * (720 / 390), left: -900, top: -560, filter: "blur(38px) brightness(.62) saturate(1.25)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(#081329d9, #08132955 30%, #08132930 70%, #081329cc)" }} />
      <div style={{ position: "absolute", left: X0, top: Y0, width: W, height: BAR + H, transform: `translateY(${(1 - ramp(f, 0, 12, backOut)) * 300}px) scale(${z})`, transformOrigin: `50% ${oy}%` }}>
        <div style={{ position: "absolute", inset: -22, borderRadius: 98, background: "linear-gradient(135deg,#5a5f67,#17191d 30%,#0c0d0f 70%,#454a51)", boxShadow: "0 60px 140px rgba(0,0,0,.65), 0 0 0 3px #747a82 inset" }} />
        <div style={{ position: "absolute", inset: 0, borderRadius: 78, overflow: "hidden", background: "white" }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: BAR, height: H, background: "#eef1f5", overflow: "hidden" }}>
            {load ? null : <>{b ? pic(b, 1, slide ? -(1 - slide) : 0) : null}{pic(a, slide ? 1 : k, slide)}</>}
            {M.site !== null && f >= PAGE && f < PAGE + 6 ? <div style={{ position: "absolute", inset: 0, background: "#eef1f5", opacity: 1 - ramp(f, PAGE, PAGE + 6) }} /> : null}
          </div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: BAR, background: "#e6eaf0" }}>
            <div style={{ position: "absolute", left: 46, right: 46, top: 17, height: 60, borderRadius: 32, background: "white", textAlign: "center", direction: "ltr", fontFamily: "Arial, sans-serif", fontSize: M.url.length > 36 ? 28 : 32, lineHeight: "60px", color: "#1a2436", boxShadow: load ? `0 0 0 5px ${BRAND.red}` : undefined }}>{load ? M.url.slice(0, typed) + (f % 12 < 7 ? "|" : "") : M.url}</div>
          </div>
        </div>
        <Finger x={px * K} y={BAR + py * K} tap={(f - m.at) / 9} down={m.p1 && f >= m.at - 1 && f <= m.at + m.len ? 1 : 0} k={seen} />
      </div>
      {st && hook <= 0 ? <div dir="rtl" key={si} style={{ position: "absolute", top: 118, left: 0, right: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 26, fontFamily: headingFont, fontWeight: 900, color: "white", opacity: Math.min(1, sk * 1.5), transform: `translateY(${(1 - sk) * 44}px) scale(${0.9 + 0.1 * sk})` }}>
        <span style={{ width: 118, height: 118, borderRadius: 60, background: BRAND.red, display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: 78, lineHeight: 1, paddingBottom: 6, boxSizing: "border-box" }}>{NUM[si]}</span>
        <span style={{ fontSize: st[1].length > 12 ? 88 : 100, whiteSpace: "nowrap", lineHeight: 1.4, textShadow: "0 8px 30px rgba(0,0,0,.5)" }}>{st[1]}</span>
      </div> : null}
      {hook > 0 ? <AbsoluteFill style={{ opacity: hook }}><div dir="rtl" style={{ position: "absolute", top: 58, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", fontSize: 84, lineHeight: 1.28, textShadow: "0 8px 30px rgba(0,0,0,.55)", transform: `scale(${0.9 + 0.1 * ramp(f, 0, 9, backOut)})` }}>{M.hook[0]}<br />{M.hook[1]}</div></AbsoluteFill> : null}
      {load ? <div dir="rtl" style={{ position: "absolute", top: 130, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", fontSize: 100, lineHeight: 1.4, opacity: ramp(f, HOOK, HOOK + 5) }}>افتح اللينك</div> : null}
      {card > 0 ? <AbsoluteFill style={{ background: `rgba(8,19,41,${0.86 * card})` }}>
        <div dir="rtl" style={{ position: "absolute", top: 560, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", opacity: card, transform: `translateY(${(1 - card) * 60}px)` }}>
          <div style={{ fontSize: 142, lineHeight: 1.3 }}>جرّبه دلوقتي</div>
          <div style={{ marginTop: 34, display: "inline-block", direction: "ltr", background: BRAND.red, borderRadius: 60, padding: "22px 46px 24px", fontSize: (M.short ?? M.url).length > 28 ? 44 : 50, fontWeight: 700, whiteSpace: "nowrap" }}>{M.short ?? M.url}</div>
        </div>
        <div style={{ position: "absolute", top: 1080, left: 0, right: 0, textAlign: "center", opacity: ramp(f, CARD + 8, CARD + 16) }}><span style={{ display: "inline-block", background: "white", borderRadius: 40, padding: "26px 44px 18px" }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 190 }} /></span></div>
      </AbsoluteFill> : null}
      {sound ? <Audio src={staticFile(`music/st-${film}/mix.wav`)} /> : null}
    </AbsoluteFill>
  );
};
