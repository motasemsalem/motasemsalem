import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, easeOut, ramp } from "../cues";
import { bodyFont, BRAND, headingFont } from "../theme";
import track from "./mistakes-track.json";
import V from "./mistakes-voice.json";

// «الحمام ده فيه ٥ غلطات»: shots and the marks' positions from scripts/film/mistakes.py, sound from scripts/film/mistakes_sound.py. 24 fps; one bar of the score per reveal.
export const FIVE_MISTAKES_FRAMES = 531;
const AT = [187, 242, 298, 353, 409, 464];
const FIXED = 44; // frames into a reveal when the right way is in place
const GREEN = "#1fbf75";
const RED = "#ff3b46";
const REVEALS = [
  { id: "door", wrong: "الباب بيخبط في الوحدة", right: "يفتح لبرّه", rx: 150, ry: 185 },
  { id: "socket", wrong: "الفيشة جنب الدش", right: "بعيد عن المياه", rx: 96, ry: 96 },
  { id: "water", wrong: "المياه بعيد عن الصفاية", right: "الميول على الصفاية", rx: 330, ry: 175 },
  { id: "tap", wrong: "الخلاط مش في النص", right: "في نص الحوض", rx: 120, ry: 170 },
  { id: "mirror", wrong: "المراية عالية", right: "على مستوى عينك", rx: 240, ry: 330 },
] as const;
const SHOTS: [string, number, number][] = [["wide", 0, AT[0]], ...REVEALS.map((r, i) => [r.id, AT[i], AT[i + 1]] as [string, number, number]), ["last", AT[5], FIVE_MISTAKES_FRAMES]];
const AR = "٠١٢٣٤٥";

const Mark: React.FC<{ color: string; ok: boolean; size: number; k: number }> = ({ color, ok, size, k }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ transform: `scale(${k})`, flex: "none" }}>
    <circle cx="50" cy="50" r="48" fill={color} />
    <path d={ok ? "M28 52 L44 68 L73 34" : "M33 33 L67 67 M67 33 L33 67"} stroke="white" strokeWidth="11" strokeLinecap="round" strokeLinejoin="round" fill="none" />
  </svg>
);

// A pencil ring drawn by hand round the mistake; it lets go as the thing is put right.
const Ring: React.FC<{ x: number; y: number; rx: number; ry: number; f: number; from: number }> = ({ x, y, rx, ry, f, from }) => {
  const k = ramp(f, from, from + 9, easeInOut);
  const out = ramp(f, 29, 35);
  const pts = Array.from({ length: 73 }, (_, i) => {
    const a = -2.2 + (i / 72) * Math.PI * 2.16;
    const w = 1 + 0.035 * Math.sin(a * 2 + 1) + (i / 72) * 0.07;
    return `${x + Math.cos(a) * rx * w},${y + Math.sin(a) * ry * w}`;
  });
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: 1 - out }}>
      <polyline points={pts.join(" ")} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} fill="none" stroke={RED} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" opacity={k > 0 ? 1 : 0} />
    </svg>
  );
};

const Reveal: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const r = REVEALS[i];
  const rows = track[r.id];
  const [x, y] = rows[Math.min(f, rows.length - 1)];
  const up = ramp(f, 0, 9, easeOut);
  const ok = ramp(f, FIXED - 6, FIXED + 2, backOut);
  return (
    <AbsoluteFill>
      <Ring x={x} y={y} rx={r.rx} ry={r.ry} f={f} from={i === 0 ? 11 : 6} />
      <div dir="rtl" style={{ position: "absolute", top: 250, left: 60, right: 60, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 24, background: BRAND.navy, borderRadius: 34, padding: "20px 38px 24px 28px", transform: `translateY(${(1 - up) * -60}px)`, opacity: up }}>
          <div style={{ width: 92, height: 92, borderRadius: 26, background: BRAND.red, color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: 62, lineHeight: "92px", textAlign: "center", flex: "none" }}>{AR[i + 1]}</div>
          <div style={{ color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: 60, lineHeight: 1.4, whiteSpace: "nowrap" }}>{r.wrong}</div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 20, background: "white", borderRadius: 30, padding: "14px 34px 16px 22px", transform: `scale(${0.7 + 0.3 * ok})`, opacity: Math.min(1, ok * 1.5) }}>
          <Mark color={GREEN} ok size={62} k={ok} />
          <div style={{ color: BRAND.navy, fontFamily: headingFont, fontWeight: 700, fontSize: 50, lineHeight: 1.4 }}>{r.right}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const TIMER = [83, AT[0]];

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const out = 1 - ramp(f, AT[0] - 6, AT[0]);
  const ask = ramp(f, V.many[0] - 3, V.many[0] + 9, easeOut);
  const t = interpolate(f, TIMER, [0, 5], clamp);
  const n = Math.max(1, 5 - Math.floor(t));
  const pulse = 1 - (t % 1);
  const on = ramp(f, TIMER[0] - 8, TIMER[0], backOut);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <div dir="rtl" style={{ position: "absolute", top: 210, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
        <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "18px 48px 26px", fontSize: 88, lineHeight: 1.4 }}>
          فيه <span style={{ color: RED }}>٥ غلطات</span> هنا
        </div>
        <div style={{ marginTop: 16 }}>
          <span style={{ display: "inline-block", background: "white", color: BRAND.navy, borderRadius: 30, padding: "8px 38px 16px", fontSize: 62, lineHeight: 1.4, opacity: ask * (1 - ramp(f, 84, 92)), transform: `translateY(${(1 - ask) * -30}px)` }}>هتلاقي كام؟</span>
        </div>
      </div>
      <div style={{ position: "absolute", left: 445, top: 1330, width: 190, height: 190, transform: `scale(${on * (1 + 0.05 * pulse ** 4)})` }}>
        <svg width={190} height={190} viewBox="0 0 190 190">
          <circle cx="95" cy="95" r="92" fill={BRAND.navy} />
          <circle cx="95" cy="95" r="78" fill="none" stroke="white" strokeOpacity={0.2} strokeWidth={12} />
          <circle cx="95" cy="95" r="78" fill="none" stroke={BRAND.red} strokeWidth={12} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={t / 5} transform="rotate(-90 95 95)" />
        </svg>
        <div style={{ position: "absolute", inset: 0, textAlign: "center", lineHeight: "182px", color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: 96 }}>{AR[n]}</div>
      </div>
    </AbsoluteFill>
  );
};

const Close: React.FC = () => {
  const f = useCurrentFrame() + AT[5];
  const a = ramp(f, V.found[0] - 3, V.found[0] + 8, easeOut);
  const b = ramp(f, V.write[0] - 3, V.write[0] + 9, easeOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 210, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
      <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "18px 52px 28px", fontSize: 104, lineHeight: 1.4, opacity: a, transform: `translateY(${(1 - a) * -40}px)` }}>لقيت كام؟</div>
      <div style={{ marginTop: 18, opacity: b, transform: `translateY(${(1 - b) * -30}px)` }}>
        <span style={{ display: "inline-block", background: BRAND.red, color: "white", borderRadius: 30, padding: "10px 40px 18px", fontSize: 62, lineHeight: 1.4 }}>اكتبها في كومنت</span>
      </div>
      <div dir="rtl" style={{ marginTop: 24, display: "flex", justifyContent: "center", gap: 14, fontFamily: bodyFont }}>
        {[1, 2, 3, 4, 5].map((n) => <Mark key={n} color={GREEN} ok size={56} k={ramp(f, AT[5] + 4 + n * 3, AT[5] + 12 + n * 3, backOut)} />)}
      </div>
    </div>
  );
};

const talk = Object.values(V) as [number, number][];
const music = (n: number) => {
  const near = Math.min(...talk.map(([a, b]) => (n < a ? a - n : n > b ? n - b : 0)));
  return interpolate(near, [2, 10], [0.28, 0.6], clamp);
};

export const FiveMistakes: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {SHOTS.map(([n, a, b]) => (
        <Sequence key={n} from={a} durationInFrames={b - a} layout="none">
          <Video src={staticFile(`reels/mistakes/${n}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
        </Sequence>
      ))}
      {f < AT[0] ? <Hook /> : null}
      {REVEALS.map((r, i) => <Sequence key={r.id} from={AT[i]} durationInFrames={AT[i + 1] - AT[i]} layout="none"><Reveal i={i} /></Sequence>)}
      <Sequence from={AT[5]} layout="none"><Close /></Sequence>
      <div style={{ position: "absolute", top: 70, left: 0, right: 0, textAlign: "center" }}>
        <span style={{ display: "inline-block", background: "white", borderRadius: 26, padding: "14px 24px 8px" }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 88 }} /></span>
      </div>
      <Audio src={staticFile("music/five-mistakes/score.mp3")} volume={music} />
      <Audio src={staticFile("music/five-mistakes/foley.mp3")} volume={1.5} />
      <Audio src={staticFile("music/five-mistakes/voice.mp3")} />
    </AbsoluteFill>
  );
};
