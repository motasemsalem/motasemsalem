import { Video } from "@remotion/media";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";

// «نفس البيت»: a glowing line passes over one house and changes the whole world round it; the red window never changes.
// The three filmed worlds come from scripts/film/same.py. Every cue is counted in beats, so the cut can follow any track: change BEAT.
const BEAT = 15.36; // the track: 93.75 to the minute, first beat at .187 s
const b = (n: number) => Math.round(n * BEAT);
const CUT = { bands: b(2), draw: b(5), frame: b(10), pipes: b(16), done: b(22), grid: b(28), end: b(35), out: b(41) };
export const SAME_FRAMES = CUT.out;
const WIPE = b(1);
// where the picture jumps close on the beat, in screen pixels
const CLOSE: Record<string, [number, number][]> = { draw: [[720, 1120]], frame: [[380, 1470], [800, 1130]], pipes: [[330, 760], [640, 1010]], done: [[300, 1120], [820, 1130]] };

// ---------- the same camera as Blender's: 74 mm at y -9.5, height .72 ----------
type P3 = [number, number, number];
const at = ([x, y, z]: P3): [number, number] => { const s = (74 / 36) * 1920 / (y + 9.5); return [540 + x * s, 960 - (z - 0.72) * s]; };
const path = (pts: P3[], close = false) => pts.map((p, i) => `${i ? "L" : "M"}${at(p).map((v) => v.toFixed(1)).join(" ")}`).join("") + (close ? "Z" : "");
const BIG = { x0: -0.92, x1: 0.52, y0: 0, y1: 1.35, w: 0.94, r: 0.72 }, SMALL = { x0: -0.02, x1: 0.94, y0: -0.52, y1: 0.75, w: 0.7, r: 0.48 };
const gable = (h: typeof BIG, y: number, o = 0): P3[] => { const c = (h.x0 + h.x1) / 2; return [[h.x0 - o, y, 0], [h.x0 - o, y, h.w], [c, y, h.w + h.r + o], [h.x1 + o, y, h.w], [h.x1 + o, y, 0]]; };
const box = (x: number, z: number, w: number, h: number, y: number): P3[] => [[x - w / 2, y, z - h / 2], [x + w / 2, y, z - h / 2], [x + w / 2, y, z + h / 2], [x - w / 2, y, z + h / 2]];
const eaves = (h: typeof BIG, y: number): P3[] => { const c = (h.x0 + h.x1) / 2, k = 0.09, d = (k * h.r) / ((h.x1 - h.x0) / 2); return [[h.x0 - k, y, h.w - d], [c, y, h.w + h.r + 0.045], [h.x1 + k, y, h.w - d]]; };

const RedWindow: React.FC<{ k?: number }> = ({ k = 1 }) => {
  const y = -0.55, r = at([0.46, y, 0.4]);
  return (
    <g transform={`translate(${r[0]} ${r[1]}) scale(${k}) translate(${-r[0]} ${-r[1]})`} fill="none" stroke={BRAND.red}>
      <path d={path(box(0.46, 0.4, 0.434, 0.374, y), true)} strokeWidth={15} strokeLinejoin="round" />
      <path d={path([[0.46, y, 0.22], [0.46, y, 0.58]]) + path([[0.25, y, 0.4], [0.67, y, 0.4]])} strokeWidth={11} />
    </g>
  );
};

// ---------- the engineer's table ----------
const TOOL = { pencil: [832, 208], compass: [520, 780], square: [884, 884], ruler: [1352, 208], mug: [650, 650], rolls: [988, 312], eraser: [312, 208], tape: [624, 624] } as const;
// (px, py) is the point of the picture that sits at (x, y); it also turns about it
const Tool: React.FC<{ n: keyof typeof TOOL; x: number; y: number; k: number; rot?: number; px?: number; py?: number; lift?: number }> = ({ n, x, y, k, rot = 0, px = 0.5, py = 0.5, lift = 1 }) => {
  const [w, h] = [TOOL[n][0] * k, TOOL[n][1] * k];
  return <Img src={staticFile(`reels/same/tools/${n}.png`)} style={{ position: "absolute", left: x - w * px, top: y - h * py, width: w, height: h, transformOrigin: `${px * 100}% ${py * 100}%`, transform: `rotate(${rot}deg)`, filter: `drop-shadow(${10 * lift}px ${16 * lift}px ${11 * lift}px rgba(8,10,20,.5))` }} />;
};
const PLAN = "M0 0H300V210H0ZM120 0V90M120 130V210M0 120H70M100 120H120M200 0V60M200 95V130H300M200 130V210M120 90H150M180 90H200";
const FURN = "M14 14H70V54H14ZM14 34H70M20 140H60V196H20ZM140 150H186V196H140ZM216 12H288V40H216ZM222 150H290V170H222ZM140 20a18 18 0 1 0 36 0a18 18 0 1 0 -36 0M120 130A40 40 0 0 1 160 90M70 120A30 30 0 0 1 100 90";
const Sheet: React.FC<{ x: number; y: number; w: number; h: number; rot: number; blue?: boolean; children: React.ReactNode }> = ({ x, y, w, h, rot, blue, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, transform: `rotate(${rot}deg)`, background: blue ? "#1557a8" : "#f4efe2", boxShadow: "8px 14px 26px rgba(8,10,20,.45)" }}>
    <svg width={w} height={h} fill="none" stroke={blue ? "white" : "#24406e"} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round"><rect x={16} y={16} width={w - 32} height={h - 32} strokeWidth={2} />{children}</svg>
  </div>
);
// the pencil goes where the lines are being drawn
const TIP: [number, number, number][] = [[-4, 1180, 1400], [4, 158, 1270], [9, 158, 870], [14, 456, 545], [19, 700, 800], [24, 750, 770], [29, 940, 960], [33, 300, 1240], [38, 420, 760], [43, 620, 1500], [50, 940, 1560], [58, 905, 1420]];
const Desk: React.FC<{ t: number; children: React.ReactNode }> = ({ t, children }) => {
  const tip = (i: 1 | 2) => { const n = TIP.findIndex((q) => q[0] > t); if (n < 0) return TIP[TIP.length - 1][i]; if (n === 0) return TIP[0][i]; const a = TIP[Math.max(0, n - 1)], c = TIP[n]; return a[i] + (c[i] - a[i]) * ramp(t, a[0], c[0], easeInOut); };
  const busy = t < 56 ? 1 : 0, turn = ramp(t, 16, 40, easeInOut) * 360, away = ramp(t, 44, 54, easeInOut), into = (a: number) => 1 - ramp(t, a, a + 12, backOut);
  return (
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile("reels/same/wood.jpg")})`, backgroundSize: "1100px" }}>
      <Sheet x={-90} y={-150} w={620} h={470} rot={-7}><g transform="translate(130 160) scale(1.25)"><path d={PLAN} strokeWidth={6} /><path d={FURN} strokeWidth={2} /></g></Sheet>
      <Sheet x={560} y={-120} w={640} h={430} rot={5} blue><g transform="translate(90 150)"><path d="M0 220L190 40L380 220ZM60 220V163M130 220V97M190 220V40M250 220V97M320 220V163M60 163L130 220M130 97L190 220L250 97M250 220L320 163" /></g></Sheet>
      <Sheet x={-70} y={1610} w={560} h={420} rot={6} blue><g transform="translate(90 70)">{Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${i * 48} ${200 - i * 24}h48v-24`} />)}<path d="M0 224L384 32" strokeWidth={2} strokeDasharray="10 8" /></g></Sheet>
      <Sheet x={520} y={1640} w={640} h={420} rot={-4}><g transform="translate(110 60) scale(1.15)"><path d={PLAN} strokeWidth={6} /><path d={FURN} strokeWidth={2} /></g></Sheet>
      <div style={{ position: "absolute", left: 24, top: 218, width: 1032, height: 1470, overflow: "hidden", boxShadow: "14px 22px 40px rgba(6,8,18,.55)" }}><div style={{ position: "absolute", left: -24, top: -218, width: 1080, height: 1920 }}>{children}</div></div>
      <Tool n="rolls" x={210 - 500 * into(2)} y={96} k={0.62} rot={-9} />
      <Tool n="mug" x={918} y={112 - 420 * into(5)} k={0.46} rot={35} />
      <Tool n="ruler" x={430 - 1100 * into(10)} y={1716} k={0.66} rot={-1.5} />
      <Tool n="square" x={36 - 620 * into(22)} y={1700} k={0.42} px={0} py={1} rot={-3 + 14 * into(22)} />
      <Tool n="tape" x={968} y={1760 + 420 * into(14)} k={0.46} rot={24} />
      <Tool n="eraser" x={790} y={1772 + 300 * into(18)} k={0.42} rot={-18} />
      <Tool n="compass" x={888 + 260 * away} y={640 - 120 * away} k={0.34} px={0.19} py={0.914} rot={turn - 62 * away} lift={1.3} />
      <Tool n="pencil" x={tip(1) + busy * 7 * Math.sin(t * 2.7)} y={tip(2) + busy * 6 * Math.cos(t * 3.1)} k={0.62} px={0.031} rot={-52 + 5 * Math.sin(t * 0.35) * busy} lift={0.7 + 0.5 * busy} />
    </AbsoluteFill>
  );
};

// ---------- the drawing ----------
const Drawing: React.FC<{ t: number }> = ({ t }) => {
  const pen = (d: string, a: number, n = 16, w = 3.5, o = 1, dash?: string) => {
    const k = ramp(t, a, a + n, easeInOut);
    return k <= 0 ? null : dash ? <path key={d + a} d={d} strokeWidth={w} opacity={o * k} strokeDasharray={dash} /> : <path key={d + a} d={d} pathLength={1} strokeWidth={w} opacity={o} strokeDasharray="1 1" strokeDashoffset={1 - k} />;
  };
  const sw = -0.1, G = (x: number, z: number) => at([x, sw, z]);
  const dim = (x0: number, z0: number, x1: number, z1: number, label: string, a: number) => {
    const [p, q] = [G(x0, z0), G(x1, z1)], k = ramp(t, a, a + 12, easeOut), m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], up = Math.abs(p[0] - q[0]) < 1;
    const e = [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k], tick = (c: number[]) => `M${c[0] - 9} ${c[1] + 9}L${c[0] + 9} ${c[1] - 9}`;
    return <g key={label + a} opacity={0.9}><path d={`M${p[0]} ${p[1]}L${e[0]} ${e[1]}${tick(p)}${tick(e)}`} strokeWidth={2.5} /><text x={m[0]} y={m[1] - 12} transform={up ? `rotate(-90 ${m[0]} ${m[1]})` : undefined} textAnchor="middle" fontSize={28} fill="white" stroke="none" opacity={k} fontFamily={headingFont} fontWeight={600}>{label}</text></g>;
  };
  const axis = (x: number, name: string, a: number) => { const p = G(x, -0.86), k = ramp(t, a, a + 9, backOut); return <g key={name}><path d={`M${p[0]} ${p[1] - 32}L${G(x, 0.02).join(" ")}`} strokeWidth={2} strokeDasharray="22 8 4 8" opacity={0.55 * Math.min(1, k)} /><circle cx={p[0]} cy={p[1]} r={32 * k} strokeWidth={3} fill="#0d4a94" /><text x={p[0]} y={p[1] + 12} textAnchor="middle" fontSize={34 * k} fill="white" stroke="none" fontFamily={headingFont} fontWeight={700}>{name}</text></g>; };
  const hatch = Array.from({ length: 30 }, (_, i) => { const x = -1.3 + i * 0.09; return `M${G(x, 0).join(" ")}L${G(x - 0.05, -0.07).join(" ")}`; }).join("");
  const rows = (h: typeof BIG) => Array.from({ length: 7 }, (_, i) => { const c = (h.x0 + h.x1) / 2, q = (i + 1) / 8, hw = ((h.x1 - h.x0) / 2) * q, z = h.w + h.r * (1 - q); return path([[c - hw, h.y0, z], [c + hw, h.y0, z]]); }).join("");
  return (
    <Desk t={t}><AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #1259ae, #0a3a78 75%)" }}>
      <svg width={1080} height={1920} fill="none" stroke="white" strokeLinecap="round" strokeLinejoin="round">
        <g opacity={0.16}>{Array.from({ length: 28 }, (_, i) => <path key={i} d={`M${i * 40} 0V1920`} strokeWidth={i % 5 ? 1 : 2.5} />)}{Array.from({ length: 49 }, (_, i) => <path key={i} d={`M0 ${i * 40}H1080`} strokeWidth={i % 5 ? 1 : 2.5} />)}</g>
        {pen(`M0 ${G(0, 0)[1]}H1080`, 0, 12, 5)}{pen(hatch, 6, 14, 2.5, 0.6)}
        {[BIG, SMALL].map((h, i) => <g key={i}>
          {i ? <path d={path(gable(h, h.y0), true)} fill="#0f4f9e" stroke="none" opacity={ramp(t, 14, 24)} /> : null}
          {pen(path(gable(h, h.y1), true), 20 + i * 4, 14, 2, 0.4, "10 9")}
          {pen(path(gable(h, h.y0)), 4 + i * 7, 18, 5)}{pen(path(eaves(h, h.y0 - 0.085)), 14 + i * 7, 14, 5)}{pen(rows(h), 26 + i * 4, 18, 1.6, 0.4)}
        </g>)}
        {pen(path(box(-0.54, 0.4, 0.34, 0.66, -0.03), true), 26, 12, 4)}{pen(path(box(-0.54, 0.4, 0.27, 0.58, -0.03), true), 30, 12, 2)}{pen(path([[-0.71, -0.03, 0.07], [-0.37, -0.03, 0.4], [-0.71, -0.03, 0.73]]), 34, 10, 1.8, 0.6, "9 8")}
        {pen(path(box(-0.2, 1.18, 0.25, 0.25, -0.03), true) + path([[-0.2, -0.03, 1.06], [-0.2, -0.03, 1.3]]) + path([[-0.32, -0.03, 1.18], [-0.08, -0.03, 1.18]]), 30, 14, 3.5)}{pen(path(box(0.46, 0.885, 0.2, 0.2, -0.55), true) + path([[0.46, -0.55, 0.79], [0.46, -0.55, 0.98]]) + path([[0.36, -0.55, 0.885], [0.56, -0.55, 0.885]]), 34, 14, 3)}
        {[-0.88, -0.2, 0.36, 0.9].map((x, i) => <g key={x}>{pen(path([[x - 0.045, sw, 0], [x - 0.045, sw, -0.42], [x - 0.19, sw, -0.42], [x - 0.19, sw, -0.56], [x + 0.19, sw, -0.56], [x + 0.19, sw, -0.42], [x + 0.045, sw, -0.42], [x + 0.045, sw, 0]]), 24 + i * 3, 14, 3, 0.85)}</g>)}
        {axis(-0.88, "أ", 32)}{axis(-0.2, "ب", 35)}{axis(0.36, "ج", 38)}{axis(0.9, "د", 41)}
        {dim(-1.12, 0, -1.12, 1.66, "٦٫٦٠", 36)}{dim(-0.88, -0.7, -0.2, -0.7, "٢٫٧٠", 40)}{dim(-0.2, -0.7, 0.36, -0.7, "٢٫٢٠", 43)}{dim(0.36, -0.7, 0.9, -0.7, "٢٫١٥", 46)}
        <rect x={44} y={238} width={992} height={1430} strokeWidth={3} opacity={0.7} />
        <g transform="translate(66 560) scale(.72)">{pen(PLAN, 10, 22, 6, 0.9)}{pen(FURN, 24, 20, 2.5, 0.7)}</g>
        {pen("M996 640A108 108 0 1 1 780 640A108 108 0 1 1 996 640", 16, 24, 4)}{pen("M800 700L888 590L976 700M888 590V730M836 655H940M888 655L850 640M888 655L926 640", 36, 12, 4)}{pen("M800 712L742 800", 40, 8, 2.5, 0.8, "8 7")}
        {[[88, 1.25], [1000, 1]].map(([x, k], i) => <g key={x} transform={`translate(${x} 1266) scale(${k})`}>{pen("M0 0V-120M0 -60L-22 -88M0 -78L20 -104", 28 + i * 4, 10, 3, 0.8)}{pen("M-8 -92C-52 -96 -54 -150 -26 -160C-30 -204 34 -208 32 -164C60 -150 48 -94 8 -92Z", 30 + i * 4, 14, 3, 0.8)}</g>)}
        {pen("M60 1540H330M60 1580H330M60 1620H330M60 1500H330V1650H60ZM150 1500V1650M240 1500V1650", 40, 14, 2.5, 0.55)}
        <RedWindow k={ramp(t, 8, 20, backOut)} />
      </svg>
    </AbsoluteFill></Desk>
  );
};

// ---------- the plain shape everything starts from ----------
const Flat: React.FC<{ t: number }> = ({ t }) => {
  const k = ramp(t, 0, 10, backOut), g = ramp(t, 9, 16, backOut);
  return (
    <AbsoluteFill style={{ background: "#050507" }}>
      <svg width={1080} height={1920}>
        <defs><radialGradient id="fl" cx=".5" cy="0" r=".5" gradientTransform="matrix(1 0 0 2 0 0)"><stop offset="0" stopColor="#e1071a" stopOpacity=".42" /><stop offset="1" stopColor="#e1071a" stopOpacity="0" /></radialGradient></defs>
        <g transform={`translate(540 1286) scale(${k} ${k}) translate(-540 -1286)`}>
          <path d={path(gable(BIG, 0), true)} fill="#f4efe6" /><path d={path(eaves(BIG, -0.09))} fill="none" stroke="#f4efe6" strokeWidth={26} />
          <path d={path(gable(SMALL, -0.52), true)} fill="white" /><path d={path(eaves(SMALL, -0.6))} fill="none" stroke="#050507" strokeWidth={44} /><path d={path(eaves(SMALL, -0.6))} fill="none" stroke="white" strokeWidth={26} />
          <RedWindow k={g} />
        </g>
        <rect x={0} y={1290} width={1080} height={190} fill="url(#fl)" opacity={g} />
      </svg>
    </AbsoluteFill>
  );
};

type World = "flat" | "draw" | "frame" | "pipes" | "done";
const Film: React.FC<{ id: "frame" | "pipes" | "done" }> = ({ id }) => {
  const v = <Video src={staticFile(`reels/same/${id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />;
  return <AbsoluteFill>{v}{id === "pipes" ? <AbsoluteFill style={{ filter: "blur(22px) brightness(1.5)", mixBlendMode: "screen", opacity: 0.75 }}>{v}</AbsoluteFill> : null}</AbsoluteFill>;
};
const Still: React.FC<{ id: World }> = ({ id }) => id === "flat" ? <Flat t={99} /> : id === "draw" ? <Drawing t={99} /> : (
  <AbsoluteFill><Img src={staticFile(`reels/same/${id}.jpg`)} style={{ width: 1080, height: 1920 }} />{id === "pipes" ? <Img src={staticFile("reels/same/pipes.jpg")} style={{ position: "absolute", width: 1080, height: 1920, filter: "blur(22px) brightness(1.5)", mixBlendMode: "screen", opacity: 0.75 }} /> : null}</AbsoluteFill>
);

const COLOR: Record<World, string> = { flat: "#ff5a4a", draw: "#8fd0ff", frame: "#ffb36b", pipes: "#2fd0ff", done: "#ffe08a" };
const NAME: Partial<Record<World, string>> = { draw: "الرسم", frame: "الهيكل", pipes: "التأسيس", done: "التشطيب" };
const ICON: Record<World, React.ReactNode> = {
  flat: null,
  draw: <path d="M-16 16L-12 4L10 -18L18 -10L-4 12ZM-12 4L-4 12" />,
  frame: <path d="M-20 -14H20V14H-20ZM-20 0H20M0 -14V0M-10 0V14M10 0V14" />,
  pipes: <path d="M-7 -20C-20 -2 -20 4 -14 10A11 11 0 0 0 3 6C5 0 0 -8 -7 -20ZM14 -18L6 0H15L9 18" />,
  done: <path d="M-18 -16H14V-4H-18ZM14 -10H20V4H0V10M-4 10H4V20H-4Z" />,
};

// The line leans, and leans more the faster it goes. x is where it crosses the middle of the frame.
const edge = (x: number, lean: number) => { const n = 24; return Array.from({ length: n + 1 }, (_, i) => { const y = (i / n) * 1920, q = y / 1920 - 0.5; return [x + lean * q + Math.sin(y / 260 + x / 90) * 5, y]; }); };
const Line: React.FC<{ x: number; lean: number; id: World; f: number; low?: number }> = ({ x, lean, id, f, low = 0 }) => {
  const e = edge(x, lean), d = "M" + e.map((p) => p.map((v) => v.toFixed(1)).join(" ")).join("L"), c = COLOR[id], hy = 1400 + low, hx = x + lean * (hy / 1920 - 0.5);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }} fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={d} stroke={c} strokeWidth={60} opacity={0.35} style={{ filter: "blur(26px)" }} /><path d={d} stroke={c} strokeWidth={16} opacity={0.85} style={{ filter: "blur(5px)" }} /><path d={d} stroke="white" strokeWidth={5} />
      {Array.from({ length: 22 }, (_, i) => { const q = (i * 0.618 + f * 0.013 * (1 + (i % 3))) % 1, a = (f * 0.09 + i * 0.37) % 1, dir = i % 2 ? 1 : -1; const y = q * 1920; return <circle key={i} cx={x + lean * (y / 1920 - 0.5) + dir * a * 90} cy={y - a * 40} r={(1 - a) * 5 + 1} fill={i % 3 ? c : "white"} opacity={1 - a} />; })}
      <g transform={`translate(${hx} ${hy})`}><circle r={52} fill={c} opacity={0.5} style={{ filter: "blur(16px)" }} /><circle r={42} fill={BRAND.navy} stroke="white" strokeWidth={5} /><g stroke="white" strokeWidth={4.5}>{ICON[id]}</g></g>
      <path transform={`translate(${hx + 26} ${hy + 30}) scale(2.1)`} d="M0 0V24L6 18.5L10 28L14.5 26L10.5 17H18Z" fill="white" stroke="#111" strokeWidth={1.6} />
    </svg>
  );
};
const clip = (x0: number, l0: number, x1: number, l1: number) => `polygon(${[...edge(x0, l0), ...edge(x1, l1).reverse()].map(([x, y]) => `${x.toFixed(1)}px ${y.toFixed(1)}px`).join(",")})`;

const Label: React.FC<{ text: string; from: number }> = ({ text, from }) => {
  const f = useCurrentFrame() - from, k = ramp(f, 0, 9, backOut);
  return f < 0 ? null : <div style={{ position: "absolute", top: 268, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, fontSize: 168, lineHeight: 1.3, color: "white", textShadow: "0 6px 0 #0a1f44, 0 0 34px rgba(5,12,34,.85), 0 10px 30px rgba(5,12,34,.7)", WebkitTextStroke: "14px #0a1f44", paintOrder: "stroke fill", transform: `translateY(${(1 - k) * 60}px) scale(${0.86 + 0.14 * k})`, opacity: Math.min(1, k * 1.4) }}>{text}</div>;
};

export const SameHouse: React.FC<{ fx: boolean; track: boolean }> = ({ fx, track }) => {
  const f = useCurrentFrame();
  const shots: { id: World; from: number; to: number; el: React.ReactNode }[] = [
    { id: "draw", from: CUT.draw, to: CUT.frame + WIPE, el: <Drawing t={f - CUT.draw - 6} /> },
    { id: "frame", from: CUT.frame, to: CUT.pipes + WIPE, el: <Film id="frame" /> },
    { id: "pipes", from: CUT.pipes, to: CUT.done + WIPE, el: <Film id="pipes" /> },
    { id: "done", from: CUT.done, to: CUT.grid, el: <Film id="done" /> },
  ];
  const push = (from: number, to: number) => 1 + 0.055 * ramp(f, from, to, (x) => x);
  const beatIn = (from: number) => { const n = Math.floor((f - from + 0.5) / BEAT); return { n, k: ramp(f - from - b(n), 0, 6, easeOut) }; };
  const kick = (from: number) => { const q = beatIn(from); return q.n >= 2 ? 0.05 * (1 - q.k) : 0; };
  const jump = (id: World, from: number) => { const q = beatIn(from), c = CLOSE[id]?.[q.n - 3]; return c && f < from + b(3 + CLOSE[id].length) ? { transform: `scale(${1.95 + 0.14 * (1 - q.k) + 0.05 * ((f - from) / BEAT - q.n)})`, transformOrigin: `${c[0]}px ${c[1]}px` } : undefined; };
  // four lines cross the plain house and show what is coming
  const bands: World[] = ["draw", "frame", "pipes", "done"];
  const bx = bands.map((_, i) => { const a = CUT.bands + i * 5, p = ramp(f, a, a + b(2), easeInOut); return i % 2 ? 1080 + 190 - p * 1460 : -190 + p * 1460; });
  const order = bands.map((id, i) => ({ id, x: bx[i], i })).sort((p, q) => p.x - q.x);
  const wipe = shots.find((s) => f >= s.from && f < s.from + WIPE), wi = wipe ? shots.indexOf(wipe) : 0, dir = wi % 2 ? -1 : 1;
  const wp = wipe ? ramp(f, wipe.from, wipe.from + WIPE, easeInOut) : 0, wx = dir > 0 ? -180 + wp * 1440 : 1260 - wp * 1440, lean = 330 * Math.sin(Math.PI * wp) * dir;
  const g = f - CUT.grid, beat = Math.floor(g / BEAT), e = f - CUT.end;
  return (
    <AbsoluteFill style={{ background: "#050507", overflow: "hidden" }}>
      {f < CUT.draw + WIPE ? <AbsoluteFill><Flat t={f} /></AbsoluteFill> : null}
      {f >= CUT.bands && f < CUT.draw ? <>
        {order.map((o, i) => { const next = order[i + 1]; return next ? <AbsoluteFill key={o.id} style={{ clipPath: clip(o.x, 60, next.x, -60) }}><Still id={bands[(i + 1) % 4]} /></AbsoluteFill> : null; })}
        {order.map((o) => <Line key={o.id} x={o.x} lean={o.i % 2 ? -60 : 60} id={o.id} f={f} low={o.i * 60 - 90} />)}
      </> : null}
      {shots.map((s) => f >= s.from && f < s.to ? (
        <AbsoluteFill key={s.id} style={{ clipPath: wipe?.id === s.id ? (dir > 0 ? clip(-900, 0, wx, lean) : clip(wx, lean, 1980, 0)) : undefined }}>
          <AbsoluteFill style={jump(s.id, s.from) ?? { transform: `scale(${push(s.from, s.to) + kick(s.from)})`, transformOrigin: "50% 58%" }}>{s.id === "draw" ? s.el : <Sequence from={s.from} durationInFrames={s.to - s.from} layout="none">{s.el}</Sequence>}</AbsoluteFill>
          {jump(s.id, s.from) ? null : <Label text={NAME[s.id] ?? ""} from={s.from + b(1)} />}
        </AbsoluteFill>
      ) : null)}
      {wipe ? <Line x={wx} lean={lean} id={wipe.id} f={f} /> : null}
      {g >= 0 && e < 0 ? bands.map((_, i) => {
        const id = bands[(i + beat) % 4], k = ramp(g - b(beat), 0, 5, easeOut), zoom = ramp(g, 0, 6, easeOut);
        return <div key={i} style={{ position: "absolute", left: (i % 2) * 540, top: Math.floor(i / 2) * 960, width: 540, height: 960, overflow: "hidden", outline: "4px solid #050507" }}><div style={{ position: "absolute", width: 1080, height: 1920, transformOrigin: "0 0", transform: `scale(${0.5 * (1.12 - 0.12 * k) * (0.9 + 0.1 * zoom)})` }}><Still id={id} /></div></div>;
      }) : null}
      {e >= 0 ? <AbsoluteFill>
        <AbsoluteFill style={{ transform: `translateY(${70 * ramp(e, 0, 14, easeOut)}px) scale(${1.18 - 0.14 * ramp(e, 0, 14, easeOut) + 0.03 * ramp(e, 14, 90, (x) => x)})`, transformOrigin: "50% 62%" }}><Still id="done" /></AbsoluteFill>
        <div dir="rtl" style={{ position: "absolute", top: 170, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white", paintOrder: "stroke fill", textShadow: "0 8px 30px rgba(20,16,60,.55)" }}>
          <div style={{ fontSize: 72, lineHeight: 1.25, opacity: ramp(e, 3, 10), transform: `translateY(${(1 - ramp(e, 3, 12, easeOut)) * 40}px)` }}>كل ده…</div>
          <div style={{ fontSize: 150, lineHeight: 1.2, color: BRAND.red, WebkitTextStroke: "16px white", opacity: ramp(e, b(1), b(1) + 4), transform: `scale(${1.5 - 0.5 * ramp(e, b(1), b(1) + 9, backOut)})` }}>بيت واحد</div>
        </div>
        <div style={{ position: "absolute", top: 1420, left: 0, right: 0, textAlign: "center", opacity: ramp(e, b(2), b(2) + 6), transform: `translateY(${(1 - ramp(e, b(2), b(2) + 10, backOut)) * 70}px)` }}><span style={{ display: "inline-block", background: "white", borderRadius: 40, padding: "26px 44px 18px" }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 190 }} /></span></div>
      </AbsoluteFill> : null}
      {track ? <Audio src={staticFile("music/same/track.mp3")} startFrom={Math.round(0.187 * 24)} volume={(n) => 0.9 * (1 - ramp(n, CUT.out - 26, CUT.out - 1))} /> : null}
      {fx ? <Audio src={staticFile("music/same/fx.mp3")} volume={track ? 0.55 : 1} /> : null}
    </AbsoluteFill>
  );
};
