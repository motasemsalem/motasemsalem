import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { backOut, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";

// «إزاي تصمّم وحدتك»: the real unit studio, filmed tap by tap (scripts/studio-guide/capture.js) and timed to the voice.
const V0 = 0.3, F = (s: number) => Math.round((s + V0) * 24);
export const GUIDE_FRAMES = F(28.6);
type Box = [number, number, number, number];
// where the finger lands in the page (390 x 720), when, how many frames were filmed after it, and how fast they play
const TAPS: { id: string; at: number; n: number; box: Box; rate?: number }[] = [
  { id: "idea", at: F(5.2), n: 14, box: [138, 524, 114, 124] }, { id: "next1", at: F(6.5), n: 10, box: [16, 658, 162, 52] }, { id: "w80", at: F(7.8), n: 14, box: [235, 453, 68, 42] },
  { id: "next2", at: F(9.2), n: 8, box: [16, 658, 160, 52] }, { id: "front", at: F(10.6), n: 12, box: [16, 537, 175, 76] }, { id: "next3", at: F(11.05), n: 8, box: [16, 658, 150, 52] }, { id: "color", at: F(11.5), n: 12, box: [302, 507, 72, 73] },
  { id: "next4", at: F(11.9), n: 8, box: [16, 658, 154, 52] }, { id: "basin", at: F(12.3), n: 12, box: [89, 453, 67, 84] }, { id: "next5", at: F(12.7), n: 8, box: [16, 658, 156, 52] }, { id: "metal", at: F(13.15), n: 10, box: [159, 453, 72, 73] },
  { id: "doors", at: F(15.35), n: 26, box: [12, 70, 76, 44] }, { id: "shut", at: F(16.6), n: 44, box: [12, 70, 76, 44] }, { id: "cam", at: F(18.35), n: 46, box: [112, 335, 166, 46], rate: 0.62 }, { id: "fix", at: F(22.35), n: 20, box: [90, 640, 210, 54] },
];
const BACK = F(23.9), ORDER = F(24.55), CARD = F(25.35), SITE = F(2.35), PAGE = F(3.15), HOOK = F(2.0);
const STEPS: { from: number; to: number; n: string; t: string }[] = [
  { from: F(3.3), to: F(6.4), n: "١", t: "اختار فكرة" }, { from: F(6.6), to: F(9.15), n: "٢", t: "حدّد المقاس" }, { from: F(9.35), to: F(13.7), n: "٣", t: "غيّر كل حاجة" }, { from: F(13.85), to: F(17.7), n: "٤", t: "افتحها من جوّه" }, { from: F(17.9), to: F(23.85), n: "٥", t: "شوفها في حمامك" }, { from: F(23.95), to: CARD, n: "٦", t: "اطلبها" },
];
const src = (id: string, i: number | string) => staticFile(`reels/guide/${id}/${typeof i === "number" ? String(i).padStart(3, "0") : i}.jpg`);

/** The picture on the phone at a given frame, and the one before it while they change over. */
const screen = (f: number): { a: string; b?: string; k: number } => {
  if (f < HOOK) return { a: src("fix", 19), k: 1 };
  if (f >= BACK) return { a: src("shut", 43), b: src("fix", 19), k: ramp(f, BACK, BACK + 4) };
  const i = TAPS.filter((t) => f >= t.at).length - 1, t = TAPS[i], next = TAPS[i + 1];
  const last = t ? src(t.id, Math.min(t.n - 1, Math.floor((f - t.at) * (t.rate ?? 1)))) : src("open", 0);
  if (next) { const lead = Math.min(next.id === "cam" ? 3 : 12, Math.floor((next.at - (t ? t.at : 0)) / 2)); if (f >= next.at - lead) return { a: src(next.id, "pre"), b: last, k: ramp(f, next.at - lead, next.at - lead + 3) }; }
  return { a: last, k: 1 };
};

const W = 800, K = W / 390, BAR = 92, X0 = 140, Y0 = 318, H = 720 * K;
const Finger: React.FC<{ x: number; y: number; tap: number; k: number }> = ({ x, y, tap, k }) => (
  <div style={{ position: "absolute", left: x - 85, top: y - 85, width: 170, height: 170, opacity: k }}>
    <div style={{ position: "absolute", inset: 0, borderRadius: 90, border: `9px solid ${BRAND.red}`, opacity: tap > 0 && tap < 1 ? 1 - tap : 0, transform: `scale(${0.5 + tap * 1.1})` }} />
    <div style={{ position: "absolute", inset: 42, borderRadius: 60, background: "rgba(225,7,26,.88)", border: "7px solid white", boxSizing: "border-box", boxShadow: "0 12px 34px rgba(0,0,0,.45)", transform: `scale(${1 - 0.24 * Math.sin(Math.PI * Math.min(1, Math.max(0, (tap + 0.25) * 1.6)))})` }} />
  </div>
);

export const StudioGuide: React.FC<{ sound: boolean }> = ({ sound }) => {
  const f = useCurrentFrame(), s = screen(f), url = "onehouse-eg.web.app/studio/unit";
  const marks = [...TAPS.map((t) => ({ at: t.at, box: t.box })), { at: ORDER, box: [16, 658, 156, 52] as Box }];
  const mi = marks.findIndex((m) => f < m.at + 7), m = marks[mi < 0 ? marks.length - 1 : mi], p = marks[Math.max(0, (mi < 0 ? marks.length : mi) - 1)];
  const c = (q: { box: Box }) => [(q.box[0] + q.box[2] / 2) * K, BAR + (q.box[1] + q.box[3] / 2) * K], [ax, ay] = c(p), [bx, by] = c(m), gap = Math.max(4, Math.min(16, m.at - p.at - 9)), go = ramp(f, m.at - gap - 2, m.at - 2, easeInOut);
  const hold = m.at - p.at > 40 && f > p.at + 12 && f < m.at - 16 && mi > 0, fx = ax + (bx - ax) * go, fy = ay + (by - ay) * go;
  const showF = f < PAGE + 14 || f >= CARD ? 0 : hold ? 0 : 1;
  // the frame leans towards what is being said
  const near = ramp(f, F(5.4), F(6.2), easeInOut) * (1 - ramp(f, CARD - 6, CARD + 6, easeInOut)), cam = ramp(f, F(18.5), F(19.2), easeInOut) * (1 - ramp(f, BACK - 4, BACK + 6, easeInOut)), open = ramp(f, F(15.2), F(15.9), easeInOut) * (1 - ramp(f, F(16.6), F(17.4), easeInOut));
  const z = 1 + 0.03 * near + 0.05 * open + 0.05 * cam + 0.006 * Math.sin(f / 30), oy = 45 - 22 * open + 8 * cam, shake = cam * (1 - ramp(f, F(21.6), F(22.2)));
  const typed = Math.floor(ramp(f, SITE, PAGE - 5, (x) => x) * url.length), load = f >= HOOK && f < PAGE, page = f >= PAGE || f < HOOK, card = ramp(f, CARD, CARD + 12, easeOut), hook = 1 - ramp(f, HOOK - 4, HOOK + 2);
  const st = STEPS.find((q) => f >= q.from && f < q.to), sk = st ? ramp(f, st.from, st.from + 9, backOut) : 0, price = f < TAPS[0].at + 4 && f >= HOOK;
  const pic = (u: string, o = 1) => <Img src={u} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }} />;
  return (
    <AbsoluteFill style={{ background: "#0a1730", overflow: "hidden" }}>
      <Img src={s.a} style={{ position: "absolute", width: 2700, height: 2700 * (720 / 390), left: -900, top: -560, filter: "blur(38px) brightness(.62) saturate(1.25)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(#081329d9, #08132955 30%, #08132930 70%, #081329cc)" }} />
      <div style={{ position: "absolute", left: X0, top: Y0, width: W, height: BAR + H, transform: `translate(${shake * 7 * Math.sin(f / 4.1)}px, ${shake * 9 * Math.cos(f / 5.3) + (1 - ramp(f, 0, 12, backOut)) * 300}px) scale(${z}) rotate(${shake * 0.5 * Math.sin(f / 7)}deg)`, transformOrigin: `50% ${oy}%` }}>
        <div style={{ position: "absolute", inset: -22, borderRadius: 98, background: "linear-gradient(135deg,#5a5f67,#17191d 30%,#0c0d0f 70%,#454a51)", boxShadow: "0 60px 140px rgba(0,0,0,.65), 0 0 0 3px #747a82 inset" }} />
        <div style={{ position: "absolute", inset: 0, borderRadius: 78, overflow: "hidden", background: "white" }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: BAR, height: H, background: "#eef1f5" }}>
            {page ? <>{s.b ? pic(s.b) : null}{pic(s.a, s.k)}{price ? <div style={{ position: "absolute", left: 186 * K, top: 652 * K, width: 200 * K, height: 64 * K, background: "white" }} /> : null}</> : null}
            {f >= PAGE && f < PAGE + 6 ? <div style={{ position: "absolute", inset: 0, background: "#eef1f5", opacity: 1 - ramp(f, PAGE, PAGE + 6) }} /> : null}
          </div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: BAR, background: "#e6eaf0" }}>
            <div style={{ position: "absolute", left: 46, right: 46, top: 17, height: 60, borderRadius: 32, background: "white", textAlign: "center", direction: "ltr", fontFamily: "Arial, sans-serif", fontSize: 32, lineHeight: "60px", color: "#1a2436", boxShadow: load ? `0 0 0 5px ${BRAND.red}` : undefined }}>{load ? url.slice(0, typed) + (f % 12 < 7 ? "|" : "") : url}</div>
          </div>
        </div>
        <Finger x={fx} y={fy} tap={(f - m.at) / 9} k={showF} />
      </div>
      {st ? <div dir="rtl" key={st.n} style={{ position: "absolute", top: 118, left: 0, right: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 26, fontFamily: headingFont, fontWeight: 900, color: "white", opacity: Math.min(1, sk * 1.5), transform: `translateY(${(1 - sk) * 44}px) scale(${0.9 + 0.1 * sk})` }}>
        <span style={{ width: 118, height: 118, borderRadius: 60, background: BRAND.red, display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: 78, lineHeight: 1, paddingBottom: 6, boxSizing: "border-box" }}>{st.n}</span>
        <span style={{ fontSize: st.t.length > 13 ? 88 : 100, whiteSpace: "nowrap", lineHeight: 1.4, textShadow: "0 8px 30px rgba(0,0,0,.5)" }}>{st.t}</span>
      </div> : null}
      {hook > 0 ? <AbsoluteFill style={{ opacity: hook }}><div dir="rtl" style={{ position: "absolute", top: 58, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", fontSize: 84, lineHeight: 1.28, textShadow: "0 8px 30px rgba(0,0,0,.55)", transform: `scale(${0.9 + 0.1 * ramp(f, 0, 9, backOut)})` }}>صمّم وحدة حمامك<br />من موبايلك</div></AbsoluteFill> : null}
      {f >= HOOK && f < STEPS[0].from ? <div dir="rtl" style={{ position: "absolute", top: 130, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", fontSize: 100, lineHeight: 1.4, opacity: ramp(f, HOOK, HOOK + 5) }}>افتح اللينك</div> : null}
      {card > 0 ? <AbsoluteFill style={{ background: `rgba(8,19,41,${0.86 * card})` }}>
        <div dir="rtl" style={{ position: "absolute", top: 560, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", opacity: card, transform: `translateY(${(1 - card) * 60}px)` }}>
          <div style={{ fontSize: 142, lineHeight: 1.3 }}>جرّبه دلوقتي</div>
          <div style={{ marginTop: 34, display: "inline-block", direction: "ltr", background: BRAND.red, borderRadius: 60, padding: "22px 46px 24px", fontSize: 50, fontWeight: 700 }}>{url}</div>
        </div>
        <div style={{ position: "absolute", top: 1080, left: 0, right: 0, textAlign: "center", opacity: ramp(f, CARD + 8, CARD + 16) }}><span style={{ display: "inline-block", background: "white", borderRadius: 40, padding: "26px 44px 18px" }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 190 }} /></span></div>
      </AbsoluteFill> : null}
      {sound ? <Audio src={staticFile("music/guide/mix.wav")} /> : null}
    </AbsoluteFill>
  );
};
