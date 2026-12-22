import { Audio } from "@remotion/media";
import { AbsoluteFill, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, pop } from "../cues";
import { bodyFont, BRAND, headingFont } from "../theme";
import V from "./voice.json";

// "خط واحد": one red line draws a house, the house gets built and finished, and the line ends as the logo.
// Everything is drawn in code. Every scene is timed to a phrase of the owner's voice (voice.json, from scripts/motion-voice.py).
export const T = {
  line: 0,
  flip: V.diff[0] - 2,
  footings: V.below[0] + 16,
  columns: V.columns[0] - 4,
  slabs: V.slabs[0] - 4,
  review: V.review[0],
  bricks: V.then[0] - 8,
  electric: V.electric[0] - 7,
  plumbing: V.plumbing[0] - 6,
  tiles: V.tiles[0] - 6,
  paint: V.paint[0] - 6,
  facade: V.first[0] - 2,
  steps: V.team[0] - 8,
  logo: V.brand[0] - 14,
  end: 1110,
};
export const MOTION_FRAMES = T.end;

const W = 1080;
const H = 1920;
const CONCRETE = "#c8c6c1";
const CONCRETE_DARK = "#a5a39e";
const BRICK = ["#c9714d", "#bd6543", "#d17c58"];
const PLASTER = "#f1ece2";
const WARM = "#ffd27a";

// House geometry, in world units (same as screen pixels at zoom 1).
const L = 190;
const R = 890;
const GROUND = 1330;
const MID = 1080; // top of the first slab
const TOP = 830; // top of the roof slab
const SLAB = 22;
const COLS = [L, 416, 634, R - 30];
const COLW = 30;

const mix = (a: number, b: number, p: number) => a + (b - a) * p;
const seg = (f: number, a: number, b: number, inn = 8, out = 8) => pop(f, a, inn) * (1 - pop(f, b - out, out, easeInOut));

const Draw: React.FC<{ d: string; p: number; color: string; w?: number; cap?: "round" | "butt" }> = ({ d, p, color, w = 5, cap = "round" }) =>
  p <= 0 ? null : <path d={d} pathLength={1} fill="none" stroke={color} strokeWidth={w} strokeLinecap={cap} strokeLinejoin="round" strokeDasharray="1 1" strokeDashoffset={1 - p} />;

// ---------- type ----------

const Headline: React.FC<{ lines: string[]; accent?: string; from: number; to: number; color: string; size?: number; top?: number; gap?: number }> = ({ lines, accent, from, to, color, size = 104, top = 280, gap = 4 }) => {
  const f = useCurrentFrame();
  if (f < from || f > to) return null;
  const out = pop(f, to - 8, 8, easeInOut);
  let n = 0;
  return (
    <div dir="rtl" style={{ position: "absolute", top, left: 70, right: 70, textAlign: "center", fontFamily: headingFont, fontWeight: 800, fontSize: size, lineHeight: 1.32, color, opacity: 1 - out, transform: `translateY(${-40 * out}px)` }}>
      {lines.map((line, i) => (
        <div key={i}>
          {line.split(" ").map((w, j) => {
            const p = pop(f, from + n++ * gap, 14);
            return (
              <span key={j} style={{ display: "inline-block", overflow: "hidden", verticalAlign: "top", padding: "0.1em 0.12em 0.34em", margin: "-0.1em 0 -0.34em" }}>
                <span style={{ display: "inline-block", transform: `translateY(${(1 - p) * 145}%)`, color: accent?.split(" ").includes(w) ? BRAND.red : undefined }}>{w}</span>
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

// The drawing-sheet header that stays on screen: the logo, and which sheet of the drawing set we are on.
const SHEETS: { at: number; n: string; name: string }[] = [
  { at: T.line, n: "01", name: "الرسمة" },
  { at: T.footings, n: "02", name: "الإنشاءات" },
  { at: T.electric, n: "03", name: "التشطيب" },
  { at: T.steps, n: "04", name: "طريقة الشغل" },
];
const SheetHeader: React.FC<{ dark: boolean; index: number }> = ({ dark, index }) => {
  const f = useCurrentFrame();
  const s = SHEETS[index];
  const c = dark ? "white" : BRAND.navy;
  const p = pop(f, s.at + 2, 14);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 118, left: 60, right: 60, height: 96, display: "flex", alignItems: "center", justifyContent: "space-between", borderBottom: `3px solid ${dark ? "rgba(95,168,255,0.35)" : "rgba(6,36,72,0.2)"}`, paddingBottom: 18 }}>
      <Img src={staticFile(`brand/logo-${dark ? "white" : "color"}.png`)} style={{ height: 88 }} />
      <div style={{ display: "flex", alignItems: "center", gap: 18, overflow: "hidden" }}>
        <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 36, color: c, transform: `translateY(${(1 - p) * 60}px)` }}>{s.name}</div>
        <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 34, color: "white", background: BRAND.red, padding: "6px 16px", transform: `translateY(${(1 - p) * 80}px)` }}>{s.n}</div>
      </div>
    </div>
  );
};

const Grid: React.FC<{ color: string; bg: string; shift?: number }> = ({ color, bg, shift = 0 }) => (
  <AbsoluteFill
    style={{
      backgroundColor: bg,
      backgroundImage: `linear-gradient(${color} 2px, transparent 2px), linear-gradient(90deg, ${color} 2px, transparent 2px)`,
      backgroundSize: "90px 90px",
      backgroundPosition: `${shift}px ${shift}px`,
    }}
  />
);

// Scene change shaped like the logo's roof: the next scene rises under a red gable.
const RoofReveal: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const p = pop(f, at, 26, easeInOut);
  const apex = mix(H + 160, -900, p);
  const slope = 620;
  const poly = (o: number) => `polygon(50% ${apex + o}px, 100% ${apex + o + slope}px, 100% 100%, 0% 100%, 0% ${apex + o + slope}px)`;
  if (p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  return (
    <>
      <AbsoluteFill style={{ background: BRAND.red, clipPath: poly(-150) }} />
      <AbsoluteFill style={{ background: "white", clipPath: poly(-26) }} />
      <AbsoluteFill style={{ clipPath: poly(0) }}>{children}</AbsoluteFill>
    </>
  );
};

// ---------- the house ----------

const OUTLINE = `M-40 ${GROUND} H${L} V${TOP} H${R} V${GROUND} H1120`;
const DETAIL = [
  `M${L} ${MID} H${R}`,
  ...COLS.slice(1, 3).map((x) => `M${x + 15} ${GROUND} V${TOP}`),
  `M250 1180 h130 v90 h-130 z`,
  `M700 1180 h130 v90 h-130 z`,
  `M250 900 h130 v110 h-130 z`,
  `M700 900 h130 v110 h-130 z`,
  `M475 900 h130 v110 h-130 z`,
  `M480 ${GROUND} V1160 H600 V${GROUND}`,
];

const LineArt: React.FC<{ dark: boolean }> = ({ dark }) => {
  const f = useCurrentFrame();
  const c = dark ? BRAND.blueprint : BRAND.navy;
  const p = pop(f, 6, 58, easeInOut);
  // Where the pen tip is, along the outline's five straight pieces.
  const pts: [number, number][] = [[-40, GROUND], [L, GROUND], [L, TOP], [R, TOP], [R, GROUND], [1120, GROUND]];
  const lens = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]));
  let d = p * lens.reduce((a, b) => a + b, 0);
  let tip = pts[5];
  for (let i = 0; i < lens.length; i++) {
    if (d <= lens[i]) {
      tip = [mix(pts[i][0], pts[i + 1][0], d / lens[i]), mix(pts[i][1], pts[i + 1][1], d / lens[i])];
      break;
    }
    d -= lens[i];
  }
  const dim = pop(f, 62, 18);
  return (
    <g>
      {DETAIL.map((q, i) => (
        <Draw key={i} d={q} p={pop(f, 48 + i * 4, 22, easeInOut)} color={c} w={4} />
      ))}
      <g opacity={dim} stroke={dark ? BRAND.blueprint : BRAND.steel} strokeWidth={3} fill="none">
        <path d={`M${mix(540, L, dim)} 770 H${mix(540, R, dim)} M${L} 752 v36 M${R} 752 v36`} />
        <path d={`M965 ${mix(1080, TOP, dim)} V${mix(1080, GROUND, dim)} M947 ${TOP} h36 M947 ${GROUND} h36`} />
      </g>
      <Draw d={OUTLINE} p={p} color={BRAND.red} w={11} />
      {p > 0 && p < 1 ? (
        <>
          <circle cx={tip[0]} cy={tip[1]} r={34} fill={BRAND.red} opacity={0.18} />
          <circle cx={tip[0]} cy={tip[1]} r={14} fill={BRAND.red} />
        </>
      ) : null}
    </g>
  );
};

const Structure: React.FC = () => {
  const f = useCurrentFrame();
  const dig = pop(f, T.footings, 22, easeInOut);
  return (
    <g>
      {/* soil, cut through */}
      <g opacity={dig}>
        <rect x={-600} y={GROUND} width={2300} height={900} fill="#0a2f5c" />
        {Array.from({ length: 60 }, (_, i) => (
          <path key={i} d={`M${-560 + i * 38} ${GROUND + 6} l-24 30`} stroke="rgba(95,168,255,0.45)" strokeWidth={3} />
        ))}
      </g>
      {COLS.map((x, i) => {
        const p = pop(f, T.footings + 14 + i * 7, 16, backOut);
        const w = 130 * p;
        return (
          <g key={i}>
            <rect x={x + 15 - w / 2} y={1440} width={w} height={50} fill={CONCRETE} />
            <rect x={x + 15 - w / 2} y={1478} width={w} height={12} fill={CONCRETE_DARK} />
            <rect x={x} y={1440 - 110 * pop(f, T.footings + 30 + i * 7, 14)} width={COLW} height={110 * pop(f, T.footings + 30 + i * 7, 14)} fill={CONCRETE} />
          </g>
        );
      })}
      {/* columns: steel first, then the pour climbs over it */}
      {[
        { y: GROUND, h: GROUND - MID, at: T.columns },
        { y: MID, h: MID - TOP, at: T.slabs + 16 },
      ].map((fl, k) =>
        COLS.map((x, i) => {
          const s = pop(f, fl.at + i * 3, 10);
          const c = pop(f, fl.at + 9 + i * 3, 17, easeInOut);
          return (
            <g key={`${k}-${i}`}>
              {s > 0 && c < 1 ? (
                <g stroke={BRAND.blueprint} strokeWidth={3}>
                  {[6, 15, 24].map((o) => (
                    <path key={o} d={`M${x + o} ${fl.y} V${fl.y - fl.h * s}`} />
                  ))}
                  {Array.from({ length: 11 }, (_, j) => (j / 11 < s ? <path key={j} d={`M${x + 2} ${fl.y - 10 - j * 22} h26`} strokeWidth={2.5} /> : null))}
                </g>
              ) : null}
              <rect x={x} y={fl.y - fl.h * c} width={COLW} height={fl.h * c} fill={CONCRETE} />
              <rect x={x + 21} y={fl.y - fl.h * c} width={9} height={fl.h * c} fill={CONCRETE_DARK} />
            </g>
          );
        }),
      )}
      {[
        { y: MID, at: T.slabs },
        { y: TOP, at: T.slabs + 38 },
      ].map((s, i) => {
        const p = pop(f, s.at, 24, easeInOut);
        return p > 0 ? (
          <g key={i}>
            <rect x={L - 14} y={s.y} width={(R - L + 28) * p} height={SLAB} fill={CONCRETE} />
            <rect x={L - 14} y={s.y + SLAB - 7} width={(R - L + 28) * p} height={7} fill={CONCRETE_DARK} />
          </g>
        ) : null;
      })}
    </g>
  );
};

// The engineer signs off the footings, the columns and the slab, in that order.
const Review: React.FC = () => {
  const f = useCurrentFrame();
  const out = pop(f, T.bricks, 10, easeInOut);
  const y = interpolate(f, [T.review, T.review + 40], [1500, TOP - 20], { ...clamp, easing: easeInOut });
  return (
    <g opacity={1 - out}>
      <rect x={L - 60} y={y} width={R - L + 120} height={90} fill="url(#scan)" />
      <path d={`M${L - 60} ${y} H${R + 60}`} stroke={BRAND.blueprint} strokeWidth={6} />
      {[1465, 1205, 841].map((cy, i) => {
        const at = T.review + 6 + i * 14;
        return (
          <g key={cy} transform={`translate(540 ${cy}) scale(${pop(f, at, 12, backOut)})`}>
            <circle r={50} fill={BRAND.red} stroke="white" strokeWidth={6} />
            <g transform="translate(-27 -27)"><Draw d="M10 28 L23 41 L45 14" p={pop(f, at + 4, 10)} color="white" w={9} /></g>
          </g>
        );
      })}
      <defs><linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={BRAND.blueprint} stopOpacity="0.45" /><stop offset="1" stopColor={BRAND.blueprint} stopOpacity="0" /></linearGradient></defs>
    </g>
  );
};

// Four rooms, 2 x 2, behind the columns.
const ROOM_SPEED = 1.45;
const ROOM = { w: 320, h: 228 };
const ROOMS = {
  electric: { x: 220, y: TOP + SLAB },
  paint: { x: 540, y: TOP + SLAB },
  plumbing: { x: 220, y: MID + SLAB },
  tiles: { x: 540, y: MID + SLAB },
};
type RoomId = keyof typeof ROOMS;

const Bricks: React.FC<{ id: RoomId; delay: number }> = ({ id, delay }) => {
  const f = useCurrentFrame();
  const { x, y } = ROOMS[id];
  return (
    <g>
      {Array.from({ length: 12 }, (_, row) =>
        Array.from({ length: 9 }, (_, c) => {
          const p = pop(f, T.bricks + delay + row * 1.6 + c * 0.7, 8);
          if (p <= 0) return null;
          const bx = x + c * 40 - (row % 2) * 20;
          const l = Math.max(bx, x);
          const r = Math.min(bx + 38, x + ROOM.w);
          return r > l ? <rect key={`${row}-${c}`} x={l} y={y + ROOM.h - (row + 1) * 19 - (1 - p) * 40} width={r - l} height={17} fill={BRICK[(row * 7 + c * 3) % 3]} opacity={p} /> : null;
        }),
      )}
    </g>
  );
};

const Electric: React.FC = () => {
  const { x, y } = ROOMS.electric;
  const a = T.electric;
  const f = a + (useCurrentFrame() - a) * ROOM_SPEED;
  const plaster = pop(f, a + 30, 16, easeInOut);
  const on = pop(f, a + 42, 5);
  const bulb = y + 62;
  return (
    <g>
      <g clipPath="url(#clip-electric)">
        <Draw d={`M${x + 24} ${y + 190} V${y + 22} H${x + 160} V${y + 44}`} p={pop(f, a + 8, 20, easeInOut)} color={WARM} w={7} />
        <Draw d={`M${x + 160} ${y + 22} H${x + 286} V${y + 160}`} p={pop(f, a + 16, 18, easeInOut)} color={WARM} w={7} />
        {[[x + 24, y + 190], [x + 286, y + 160]].map(([cx, cy], i) => (
          <rect key={i} x={cx - 13} y={cy - 13} width={26} height={26} rx={4} fill={BRAND.navy} stroke={WARM} strokeWidth={4} opacity={pop(f, a + 24 + i * 3, 6)} />
        ))}
        <rect x={x} y={y} width={ROOM.w * plaster} height={ROOM.h} fill={PLASTER} />
        <g opacity={on}>
          <path d={`M${x + 160} ${bulb} L${x + 10} ${y + ROOM.h} H${x + 310} Z`} fill={WARM} opacity={0.4} />
          <circle cx={x + 160} cy={bulb} r={46} fill={WARM} opacity={0.35} />
        </g>
      </g>
      <g opacity={pop(f, a + 36, 6)}>
        <path d={`M${x + 160} ${y} V${bulb - 18}`} stroke={BRAND.navy} strokeWidth={4} />
        <path d={`M${x + 136} ${bulb} a24 22 0 0 1 48 0 z`} fill={BRAND.navy} />
        <circle cx={x + 160} cy={bulb + 3} r={10} fill={on > 0 ? "#fff3cf" : "#8892a0"} />
        <rect x={x + 278} y={y + 148} width={18} height={26} rx={3} fill="white" stroke={BRAND.steel} strokeWidth={2} />
        {/* sofa */}
        <g clipPath="url(#clip-electric)"><g transform={`translate(0 ${(1 - pop(f, a + 48, 14, backOut)) * 90})`}>
          <rect x={x + 70} y={y + 152} width={180} height={50} rx={14} fill={BRAND.navy} />
          <rect x={x + 54} y={y + 172} width={212} height={42} rx={12} fill="#0d3a72" />
          <path d={`M${x + 76} ${y + 214} v14 M${x + 244} ${y + 214} v14`} stroke={BRAND.navy} strokeWidth={7} />
        </g></g>
      </g>
    </g>
  );
};

const Plumbing: React.FC = () => {
  const { x, y } = ROOMS.plumbing;
  const a = T.plumbing;
  const f = a + (useCurrentFrame() - a) * ROOM_SPEED;
  const wall = pop(f, a + 32, 16, easeInOut);
  const drop = (f - a) % 16;
  return (
    <g clipPath="url(#clip-plumbing)">
      <Draw d={`M${x} ${y + 200} H${x + 74} V${y + 96}`} p={pop(f, a + 8, 20, easeInOut)} color={BRAND.blueprint} w={9} />
      <Draw d={`M${x} ${y + 180} H${x + 94} V${y + 96}`} p={pop(f, a + 11, 20, easeInOut)} color={BRAND.redGlow} w={9} />
      <Draw d={`M${x + 74} ${y + 200} H${x + 250} V${y + 40}`} p={pop(f, a + 18, 20, easeInOut)} color={BRAND.blueprint} w={9} />
      <g clipPath="url(#bath-wipe)">
        <rect x={x} y={y} width={ROOM.w} height={ROOM.h} fill="#dfeaf6" />
        {Array.from({ length: 7 }, (_, i) => <path key={i} d={`M${x + i * 54} ${y} v${ROOM.h}`} stroke="white" strokeWidth={4} />)}
        {Array.from({ length: 5 }, (_, i) => <path key={i} d={`M${x} ${y + i * 54} h${ROOM.w}`} stroke="white" strokeWidth={4} />)}
      </g>
      <defs><clipPath id="bath-wipe"><rect x={x} y={y + ROOM.h * (1 - wall)} width={ROOM.w} height={ROOM.h} /></clipPath></defs>
      {/* vanity and mirror */}
      <g transform={`translate(0 ${(1 - pop(f, a + 40, 14, backOut)) * 260})`}>
        <circle cx={x + 84} cy={y + 60} r={38} fill="white" stroke={BRAND.navy} strokeWidth={6} />
        <path d={`M${x + 34} ${y + 122} h100 q-6 26 -50 26 t-50 -26z`} fill="white" stroke={BRAND.steel} strokeWidth={2} />
        <rect x={x + 28} y={y + 142} width={112} height={54} rx={4} fill={BRAND.navy} />
        <path d={`M${x + 72} ${y + 168} h24`} stroke={WARM} strokeWidth={5} strokeLinecap="round" />
      </g>
      {/* shower */}
      <g opacity={pop(f, a + 42, 8)}>
        <path d={`M${x + 250} ${y + 150} V${y + 34} h-30`} stroke={BRAND.navy} strokeWidth={7} fill="none" />
        <path d={`M${x + 194} ${y + 44} h52 l-10 -12 h-32z`} fill={BRAND.navy} />
        {f > a + 46 ? [0, 1, 2, 3].map((k) => [0, 1, 2].map((j) => <path key={`${k}${j}`} d={`M${x + 202 + k * 12} ${y + 54 + ((drop * 7 + j * 50 + k * 14) % 150)} v18`} stroke={BRAND.blueprint} strokeWidth={5} strokeLinecap="round" />)) : null}
        <path d={`M${x + 176} ${y + 216} h124`} stroke={BRAND.steel} strokeWidth={14} strokeLinecap="round" />
      </g>
    </g>
  );
};

const Tiles: React.FC = () => {
  const { x, y } = ROOMS.tiles;
  const a = T.tiles;
  const f = a + (useCurrentFrame() - a) * ROOM_SPEED;
  return (
    <g clipPath="url(#clip-tiles)">
      <rect x={x} y={y} width={ROOM.w} height={ROOM.h} fill={PLASTER} opacity={pop(f, a, 10)} />
      {Array.from({ length: 5 }, (_, r) =>
        Array.from({ length: 8 }, (_, c) => {
          const p = pop(f, a + 8 + r * 3 + c * 2, 11, backOut);
          if (p <= 0) return null;
          const s = 38 * p;
          return <rect key={`${r}${c}`} x={x + c * 40 + 20 - s / 2} y={y + ROOM.h - 28 - r * 40 - s / 2} width={s} height={s} rx={2} fill={(r + c) % 2 ? "#ffffff" : "#c9dcf2"} transform={`rotate(${(1 - p) * 60} ${x + c * 40 + 20} ${y + ROOM.h - 28 - r * 40})`} />;
        }),
      )}
      {/* kitchen units */}
      <g transform={`translate(0 ${(1 - pop(f, a + 38, 14, backOut)) * 130})`}>
        <rect x={x + 26} y={y + 150} width={270} height={80} fill={BRAND.navy} />
        <rect x={x + 18} y={y + 138} width={286} height={14} rx={3} fill="white" />
        {[1, 2].map((k) => <path key={k} d={`M${x + 26 + k * 90} ${y + 152} v80`} stroke={BRAND.blueprint} strokeWidth={2} opacity={0.6} />)}
        {[0, 1, 2].map((k) => <path key={k} d={`M${x + 60 + k * 90} ${y + 170} h24`} stroke={WARM} strokeWidth={5} strokeLinecap="round" />)}
      </g>
      <g transform={`translate(0 ${-(1 - pop(f, a + 42, 14, backOut)) * 110})`}>
        <rect x={x + 26} y={y} width={90} height={62} fill="#0d3a72" />
        <rect x={x + 206} y={y} width={90} height={62} fill="#0d3a72" />
        <path d={`M${x + 136} ${y} h50 l18 56 h-86z`} fill={BRAND.steel} />
      </g>
    </g>
  );
};

const Paint: React.FC = () => {
  const { x, y } = ROOMS.paint;
  const a = T.paint;
  const f = a + (useCurrentFrame() - a) * ROOM_SPEED;
  // The roller goes down, across, up: four passes.
  const pass = interpolate(f, [a + 6, a + 42], [0, 4], { ...clamp });
  const n = Math.min(3, Math.floor(pass));
  const q = easeInOut(Math.min(1, pass - n));
  const strip = ROOM.w / 4;
  const ry = n % 2 ? mix(y + ROOM.h, y, q) : mix(y, y + ROOM.h, q);
  const color = "#3f7fc4";
  return (
    <g clipPath="url(#clip-paint)">
      <rect x={x} y={y} width={ROOM.w} height={ROOM.h} fill={PLASTER} opacity={pop(f, a - 4, 8)} />
      {[0, 1, 2, 3].map((i) => {
        if (pass < i) return null;
        const full = pass >= i + 1;
        const top = full ? y : i % 2 ? ry : y;
        const h = full ? ROOM.h : i % 2 ? y + ROOM.h - ry : ry - y;
        return <rect key={i} x={x + i * strip - 1} y={top} width={strip + 2} height={h} fill={color} />;
      })}
      {pass > 0 && pass < 4 ? (
        <g transform={`translate(${x + n * strip + strip / 2} ${ry})`}>
          <path d="M0 0 v36 h30 v60" stroke={BRAND.navy} strokeWidth={6} fill="none" />
          <rect x={22} y={84} width={16} height={56} rx={6} fill={BRAND.red} />
          <rect x={-40} y={-15} width={80} height={30} rx={8} fill="white" stroke={BRAND.navy} strokeWidth={4} />
        </g>
      ) : null}
      {/* bed and picture */}
      <g transform={`translate(0 ${(1 - pop(f, a + 42, 14, backOut)) * 130})`}>
        <rect x={x + 60} y={y + 120} width={200} height={70} rx={10} fill={BRAND.navy} />
        <rect x={x + 50} y={y + 168} width={220} height={46} rx={10} fill="white" />
        <rect x={x + 78} y={y + 148} width={70} height={28} rx={10} fill="#dfeaf6" />
        <rect x={x + 172} y={y + 148} width={70} height={28} rx={10} fill="#dfeaf6" />
        <path d={`M${x + 50} ${y + 194} h220`} stroke={BRAND.red} strokeWidth={10} />
      </g>
      <g transform={`rotate(${(1 - pop(f, a + 48, 14, backOut)) * -30} ${x + 160} ${y + 20})`} opacity={pop(f, a + 48, 5)}>
        <rect x={x + 112} y={y + 28} width={96} height={64} fill="white" stroke={BRAND.navy} strokeWidth={5} />
        <path d={`M${x + 124} ${y + 80} l24 -28 l16 16 l12 -10 l20 22z`} fill={BRAND.red} />
      </g>
    </g>
  );
};

const Facade: React.FC = () => {
  const f = useCurrentFrame();
  const a = T.facade;
  const p = pop(f, a + 12, 26, easeInOut);
  if (p <= 0) return null;
  const y = mix(GROUND, TOP - 34, p);
  const win = (x: number, yy: number, w: number, h: number, i: number) => {
    const lit = pop(f, a + 40 + i * 4, 6);
    return (
      <g key={`${x}-${yy}`}>
        <rect x={x - 8} y={yy - 8} width={w + 16} height={h + 16} fill="white" />
        <rect x={x} y={yy} width={w} height={h} fill="#17365f" />
        <rect x={x} y={yy} width={w} height={h} fill={WARM} opacity={lit} />
        <path d={`M${x + w / 2} ${yy} v${h}`} stroke="white" strokeWidth={6} />
      </g>
    );
  };
  return (
    <g>
      <defs><clipPath id="facade"><rect x={0} y={y} width={W} height={GROUND - y} /></clipPath></defs>
      <g clipPath="url(#facade)">
        <rect x={L - 14} y={TOP - 34} width={R - L + 28} height={GROUND - TOP + 34} fill="#ece5d8" />
        <rect x={430} y={TOP - 34} width={220} height={GROUND - TOP + 34} fill={BRAND.navy} />
        <rect x={L - 26} y={TOP - 34} width={R - L + 52} height={26} fill="white" />
        <rect x={L - 14} y={MID - 4} width={R - L + 28} height={18} fill="white" />
        {win(238, 896, 144, 120, 0)}
        {win(698, 896, 144, 120, 1)}
        {win(480, 896, 120, 120, 2)}
        {win(238, 1150, 144, 104, 3)}
        {win(698, 1150, 144, 104, 4)}
        <rect x={478} y={1156} width={124} height={GROUND - 1156} fill={BRAND.red} />
        <circle cx={582} cy={1246} r={7} fill={WARM} />
        {[222, 682].map((x) => (
          <g key={x} stroke={BRAND.navy} strokeWidth={5}>
            <path d={`M${x} 1000 h176`} />
            {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M${x + i * 16} 1000 v46`} strokeWidth={3.5} />)}
            <path d={`M${x - 4} 1048 h184`} strokeWidth={9} />
          </g>
        ))}
      </g>
      {p < 1 ? <path d={`M${L - 40} ${y} H${R + 40}`} stroke={BRAND.red} strokeWidth={9} /> : null}
      {/* palms */}
      {[92, 990].map((x, i) => {
        const g = pop(f, a + 34 + i * 5, 18, backOut);
        return (
          <g key={x} transform={`translate(${x} ${GROUND}) scale(${g})`}>
            <path d="M0 0 Q8 -110 -2 -230" stroke="#8a6b4c" strokeWidth={14} fill="none" strokeLinecap="round" />
            {[-160, -125, -90, -55, -20].map((r) => (
              <path key={r} d="M0 0 Q46 -34 92 6 Q46 -12 0 0z" fill="#3b8a5f" transform={`translate(-2 -230) rotate(${r + Math.sin(f / 18 + i) * 3})`} />
            ))}
            {[200, 20].map((r) => <path key={r} d="M0 0 Q40 -20 78 30 Q40 0 0 0z" fill="#2f7450" transform={`translate(-2 -230) scale(${r === 200 ? -1 : 1} 1) rotate(20)`} />)}
          </g>
        );
      })}
    </g>
  );
};

// Camera: [frame, world x, world y, zoom]; the world point sits at the middle of the picture area.
const CAM: [number, number, number, number][] = [
  [0, 540, 1050, 1],
  [T.footings - 6, 540, 1050, 1],
  [T.footings + 18, 540, 1200, 1.15],
  [T.columns - 6, 540, 1200, 1.15],
  [T.columns + 16, 540, 1170, 1.14],
  [T.slabs, 540, 1165, 1.15],
  [T.slabs + 34, 540, 1070, 1.05],
  [T.electric - 12, 540, 1070, 1.05],
  [T.electric + 8, 380, 966, 2.65],
  [T.plumbing - 8, 380, 966, 2.72],
  [T.plumbing + 8, 380, 1216, 2.65],
  [T.tiles - 8, 380, 1216, 2.72],
  [T.tiles + 8, 700, 1216, 2.65],
  [T.paint - 8, 700, 1216, 2.72],
  [T.paint + 8, 700, 966, 2.65],
  [T.facade - 4, 700, 966, 2.72],
  [T.facade + 20, 540, 1050, 1],
  [T.steps + 30, 540, 1040, 1.06],
];
const useCam = () => {
  const f = useCurrentFrame();
  const at = (k: 1 | 2 | 3) => interpolate(f, CAM.map((c) => c[0]), CAM.map((c) => c[k]), { ...clamp, easing: Easing.bezier(0.6, 0, 0.2, 1) });
  return `translate(540 1010) scale(${at(3)}) translate(${-at(1)} ${-at(2)})`;
};

const World: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute" }}>
    <defs>
      {(Object.keys(ROOMS) as RoomId[]).map((id) => (
        <clipPath key={id} id={`clip-${id}`}><rect x={ROOMS[id].x} y={ROOMS[id].y} width={ROOM.w} height={ROOM.h} /></clipPath>
      ))}
    </defs>
    <g transform={useCam()}>{children}</g>
  </svg>
);

// Leader label: a dot on the work, a line, and the name of the stage.
const Tag: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const f = useCurrentFrame();
  if (f < from || f > to) return null;
  const p = pop(f, from, 12, backOut);
  const out = pop(f, to - 7, 7, easeInOut);
  const tick = pop(f, from + 14, 9, backOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 292, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: 1 - out, transform: `translateY(${-30 * out}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 30, transform: `scale(${mix(0.7, 1, p)})`, opacity: Math.min(1, p) }}>
        <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 138, lineHeight: 1.3, color: "white", textShadow: "0 6px 30px rgba(2,13,28,0.6)" }}>{text}</div>
        <div style={{ width: 92, height: 92, borderRadius: 46, background: BRAND.red, transform: `scale(${tick})`, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <svg width={54} height={54} viewBox="0 0 54 54"><Draw d="M10 28 L23 41 L45 14" p={pop(f, from + 17, 8)} color="white" w={9} /></svg>
        </div>
      </div>
    </div>
  );
};

const HouseScene: React.FC = () => {
  const f = useCurrentFrame();
  const flip = pop(f, T.flip, 26, easeInOut);
  const dusk = pop(f, T.facade + 10, 30);
  const r = flip * 1500;
  return (
    <AbsoluteFill>
      {flip < 1 ? (
        <>
          <Grid bg={BRAND.paper} color="rgba(6,36,72,0.07)" />
          <World><LineArt dark={false} /></World>
          <SheetHeader dark={false} index={0} />
          <Headline lines={["كل بيت", "بيبدأ بخط"]} accent="بخط" from={V.line[0]} gap={13} to={T.flip + 26} color={BRAND.navy} size={128} />
          <AbsoluteFill style={{ background: BRAND.red, clipPath: `circle(${r * 1.06 + (flip > 0 ? 26 : 0)}px at 540px 1080px)` }} />
        </>
      ) : null}
      <AbsoluteFill style={{ clipPath: flip < 1 ? `circle(${r}px at 540px 1080px)` : undefined }}>
        <Grid bg={BRAND.navy} color="rgba(95,168,255,0.12)" />
        <AbsoluteFill style={{ opacity: dusk, background: "linear-gradient(#0b3a75 0%, #3f7fc4 45%, #ffd9a0 70%, #ffd9a0 100%)" }} />
        {dusk > 0 ? <div style={{ position: "absolute", left: 740, top: mix(900, 590, dusk), width: 170, height: 170, borderRadius: 85, background: "#fff1cc", opacity: dusk, boxShadow: "0 0 120px 40px rgba(255,241,204,0.5)" }} /> : null}
        <World>
          {f < T.electric ? <g opacity={1 - pop(f, T.bricks, 24)}><LineArt dark /></g> : null}
          {f >= T.footings ? <Structure /> : null}
          {f >= T.review && f < T.electric ? <Review /> : null}
          {f >= T.bricks ? (["plumbing", "tiles", "electric", "paint"] as RoomId[]).map((id, i) => <Bricks key={id} id={id} delay={i * 4} />) : null}
          {f >= T.electric ? <Electric /> : null}
          {f >= T.plumbing ? <Plumbing /> : null}
          {f >= T.tiles ? <Tiles /> : null}
          {f >= T.paint ? <Paint /> : null}
          {f >= T.bricks ? <rect x={533} y={TOP + SLAB} width={14} height={(GROUND - TOP - SLAB) * pop(f, T.bricks + 10, 24)} fill={CONCRETE_DARK} /> : null}
          {f >= T.bricks ? <rect x={L} y={MID} width={R - L} height={SLAB} fill={CONCRETE} /> : null}
          {f >= T.facade ? <Facade /> : null}
        </World>
        {/* keeps the headline readable over the zoomed rooms */}
        <AbsoluteFill style={{ opacity: seg(f, T.electric - 6, T.facade + 10, 12, 14), background: "linear-gradient(rgba(6,36,72,1) 0%, rgba(6,36,72,1) 24%, rgba(6,36,72,0) 33%)" }} />
        <SheetHeader dark index={f < T.footings ? 0 : f < T.electric ? 1 : 2} />
        <Headline lines={["والفرق في", "اللي بينفّذه"]} accent="بينفّذه" from={V.diff[0]} gap={11} to={V.below[0] - 2} color="white" size={128} />
        <Headline lines={["بنبدأ من تحت"]} accent="تحت" from={V.below[0]} gap={13} to={V.footings[0] - 3} color="white" size={108} top={300} />
        <Tag from={V.footings[0] - 3} to={T.columns} text="الأساسات" />
        <Tag from={T.columns + 1} to={T.slabs} text="الأعمدة" />
        <Tag from={T.slabs + 1} to={T.review - 2} text="الأسقف" />
        <Headline lines={["المهندس بيراجع", "كل مرحلة"]} accent="بيراجع" from={T.review} gap={10} to={V.then[0] - 2} color="white" size={96} />
        <Headline lines={["وبعدها", "التشطيب"]} accent="التشطيب" from={V.then[0]} gap={22} to={T.electric + 1} color="white" size={128} />
        <Tag from={T.electric + 4} to={T.plumbing} text="الكهربا" />
        <Tag from={T.plumbing + 4} to={T.tiles} text="السباكة" />
        <Tag from={T.tiles + 4} to={T.paint} text="السيراميك" />
        <Tag from={T.paint + 4} to={T.facade + 2} text="الدهان" />
        <Headline lines={["من أول خط", "لحد المفتاح"]} accent="" from={V.first[0]} gap={13} to={T.steps + 40} color="white" size={128} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- how we work ----------

const ICONS: Record<string, string[]> = {
  visit: ["M30 8 a22 22 0 1 0 0.1 0z", "M46 46 L70 70"],
  plan: ["M10 12 h60 v56 h-60z", "M10 34 h28 v34", "M52 12 v24 h18"],
  build: ["M8 68 h64", "M12 68 v-18 h26 v18", "M42 68 v-18 h26 v18", "M27 50 v-18 h26 v18", "M40 8 v14"],
  key: ["M24 12 a16 16 0 1 0 0.1 0z", "M36 40 L68 70", "M56 59 l10 -10"],
};
const STEPS = [
  { icon: "visit", title: "معاينة", sub: "المهندس يشوف المكان" },
  { icon: "plan", title: "رسمة ومقايسة", sub: "كل بند مكتوب" },
  { icon: "build", title: "تنفيذ", sub: "إشراف على كل مرحلة" },
  { icon: "key", title: "تسليم", sub: "وتستلم المفتاح" },
];
const STEP_AT = [V.s1[0], V.s2[0], V.s3[0], V.s4[0]].map((x) => x - 4);
const Steps: React.FC = () => {
  const f = useCurrentFrame();
  const a = T.steps + 22;
  const ys = [740, 945, 1150, 1355];
  const X = 880;
  return (
    <AbsoluteFill>
      <Grid bg={BRAND.paper} color="rgba(6,36,72,0.07)" />
      <SheetHeader dark={false} index={3} />
      <Headline lines={["فريق واحد", "في ٤ خطوات"]} accent="واحد" from={a - 12} gap={8} to={T.end} color={BRAND.navy} size={112} top={272} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <path d={`M${X} 690 V1960`} stroke="rgba(6,36,72,0.12)" strokeWidth={10} />
        <Draw d={`M${X} 690 V1960`} p={interpolate(f, [a + 20, ...STEP_AT, T.logo + 4], [0, 0.04, 0.2, 0.36, 0.52, 1], { ...clamp })} color={BRAND.red} w={12} />
      </svg>
      {STEPS.map((s, i) => {
        const at = STEP_AT[i];
        const p = pop(f, at, 14, backOut);
        const t = pop(f, at + 4, 16);
        return (
          <div key={i}>
            <div style={{ position: "absolute", left: X - 78, top: ys[i] - 78, width: 156, height: 156, borderRadius: 78, background: BRAND.navy, border: `8px solid ${BRAND.paper}`, boxSizing: "border-box", transform: `scale(${p})`, display: "flex", alignItems: "center", justifyContent: "center" }}>
              <svg width={80} height={80} viewBox="0 0 80 80">{ICONS[s.icon].map((d, k) => <Draw key={k} d={d} p={pop(f, at + 6 + k * 3, 14)} color="white" w={6} />)}</svg>
            </div>
            <div dir="rtl" style={{ position: "absolute", right: W - X + 112, top: ys[i] - 78, height: 156, display: "flex", flexDirection: "column", justifyContent: "center", opacity: t, transform: `translateX(${(1 - t) * -90}px)` }}>
              <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 76, lineHeight: 1.3, color: BRAND.navy, whiteSpace: "nowrap" }}>{s.title}</div>
              <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 42, lineHeight: 1.4, color: BRAND.dim, whiteSpace: "nowrap" }}>{s.sub}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- logo ----------

// Traced from public/brand/logo-white.png (1578 wide), so the red line can draw it before the artwork takes over.
const LOGO = {
  red: [
    "M196 394 L472 84 Q476 79 484 78 L914 1 L928 0 L1028 112 L990 121 L925 49 L620 390 Q616 394 612 393 Q400 345 196 394 Z",
    "M638 399 L855 155 L862 151 L1088 100 L1377 426 L1350 435 L1088 140 L820 438 Z",
  ],
  white: [
    "M832 446 L1088 160 L1340 442 L1300 456 L1088 220 L876 455 Z",
    "M12 505 C240 350 480 350 800 430 C1080 505 1270 520 1530 362 C1330 560 1130 590 800 515 C480 440 260 420 16 510 Z",
    "M195 493 C420 465 570 490 700 525 C960 600 1180 620 1392 526 C1200 670 1010 660 680 572 C500 520 370 502 196 501 Z",
  ],
};
const Logo: React.FC = () => {
  const f = useCurrentFrame();
  const a = T.logo;
  const art = pop(f, a + 42, 8);
  const hit = pop(f, a + 42, 20);
  const LW = 800;
  const k = LW / 1578;
  const out = 1 - art;
  const c0 = V.book[0];
  const cta = pop(f, c0, 16, backOut);
  const msg = pop(f, c0 + 42, 14);
  const pulse = f > c0 + 20 ? 1 + 0.025 * Math.sin((f - c0 - 20) / 6) : 1;
  return (
    <AbsoluteFill>
      <Grid bg={BRAND.navy} color="rgba(95,168,255,0.10)" shift={(f - a) * 0.4} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 38%, rgba(95,168,255,${0.28 * hit}), rgba(2,13,28,0.55) 70%)` }} />
      {hit > 0 && hit < 1 ? <div style={{ position: "absolute", left: 540 - 900 * hit, top: 700 - 900 * hit, width: 1800 * hit, height: 1800 * hit, borderRadius: "50%", border: `${14 * (1 - hit)}px solid ${BRAND.red}`, opacity: 1 - hit }} /> : null}
      <div style={{ position: "absolute", left: (W - LW) / 2, top: 450, width: LW, height: 920 * k, transform: `scale(${1 + 0.07 * (hit > 0 ? 1 - hit : 0)})` }}>
        <svg width={LW} height={920 * k} viewBox="0 0 1578 920" style={{ position: "absolute", overflow: "visible", opacity: out }}>
          {LOGO.red.map((d, i) => <Draw key={i} d={d} p={pop(f, a + 10 + i * 8, 30, easeInOut)} color={BRAND.red} w={9} />)}
          {LOGO.white.map((d, i) => <Draw key={i} d={d} p={pop(f, a + 16 + i * 6, 28, easeInOut)} color="white" w={9} />)}
        </svg>
        <Img src={staticFile("brand/logo-white.png")} style={{ position: "absolute", width: LW, opacity: art }} />
      </div>
      <Headline lines={["اتبنى صح", "من أول طوبة"]} accent="صح" from={V.built[0]} gap={9} to={T.end + 30} color="white" size={112} top={980} />
      <div dir="rtl" style={{ position: "absolute", top: 1330, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 26, opacity: Math.min(1, cta) }}>
        <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 58, color: "white", background: BRAND.red, padding: "24px 56px", transform: `scale(${mix(0.6, 1, cta) * pulse})` }}>احجز معاينتك المجانية</div>
        <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 54, color: "white", opacity: msg, transform: `translateY(${(1 - msg) * 30}px)` }}>ابعتلنا رسالة</div>
        <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 38, color: "#c9d6e8" }}>ون هاوس للمقاولات والتشطيبات</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- sound ----------

const SFX: [string, number, number][] = [
  ["swoosh", 6, 0.5],
  ["whoosh", T.flip, 0.7],
  ...COLS.map((_, i): [string, number, number] => ["hammer", T.footings + 16 + i * 7, 0.45]),
  ["swoosh", T.columns + 12, 0.45],
  ["impact", T.slabs + 14, 0.35],
  ["impact", T.slabs + 52, 0.35],
  ...[0, 1, 2].map((i): [string, number, number] => ["stamp", T.review + 6 + i * 14, 0.4]),
  ["whoosh", T.electric - 8, 0.45],
  ["blip", T.electric + 46, 0.6],
  ["whoosh", T.plumbing - 6, 0.45],
  ["whoosh", T.tiles - 6, 0.45],
  ...[0, 1, 2, 3, 4, 5].map((i): [string, number, number] => ["pop", T.tiles + 10 + i * 4, 0.35]),
  ["whoosh", T.paint - 6, 0.45],
  ["whoosh", T.facade, 0.5],
  ["chime", T.facade + 42, 0.4],
  ["whoosh", T.steps, 0.7],
  ...STEPS.map((_, i): [string, number, number] => ["pop", STEP_AT[i], 0.6]),
  ["whoosh", T.logo, 0.7],
  ["stamp", T.logo + 42, 0.7],
  ["pop", V.book[0], 0.6],
];
// Music sits low under the voice and lifts in the gaps longer than half a second.
const SPOKEN = Object.values(V) as number[][];
const musicAt = (k: number) => 0.42 - 0.28 * Math.max(...SPOKEN.map(([a, b]) => interpolate(k, [a - 8, a, b + 4, b + 16], [0, 1, 1, 0], clamp)));
const FINAL_HIT = 94.2; // the track's last hit, in seconds; it lands on the logo

export const BrandMotion: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {f < T.steps + 26 ? <HouseScene /> : null}
      {f < T.logo + 26 ? <RoofReveal at={T.steps}><Steps /></RoofReveal> : null}
      <RoofReveal at={T.logo}><Logo /></RoofReveal>
      <Audio src={staticFile("music/epical-drums-01.mp3")} trimBefore={Math.round(FINAL_HIT * 30) - (T.logo + 42)} volume={(k) => musicAt(k) * interpolate(k, [0, 12, T.end - 40, T.end], [0, 1, 1, 0], clamp)} />
      <Audio src={staticFile("voiceover/brand-motion/timed.mp3")} />
      {SFX.map(([name, at, volume], i) => (
        <Sequence key={i} from={at} layout="none"><Audio src={staticFile(`sfx/${name}.wav`)} volume={volume * 0.6} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
