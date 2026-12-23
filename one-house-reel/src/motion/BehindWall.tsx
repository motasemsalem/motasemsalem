import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import { Logo, Tag } from "./ReelParts";
import { interpolate } from "remotion";

// «الحيطة دي وراها إيه؟»: shots from scripts/film/wall.py, sound from scripts/film/reel_sound.py. 24 fps. The voice starts at 0.30 s.
export const BEHIND_WALL_FRAMES = 482;
const SHOTS: [string, number, number][] = [["open", 0, 152], ["close", 152, 213], ["nail", 213, 295], ["phone", 295, 404], ["half", 404, BEHIND_WALL_FRAMES]];
const LINES = [
  { text: "مواسير مياه", from: 63, to: 92, color: "#1f9d5a" },
  { text: "خراطيم كهربا", from: 92, to: 121, color: "#e8861c" },
  { text: "مواسير تكييف", from: 121, to: 152, color: "#7d868d" },
];

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const ask = ramp(f, 34, 44, backOut);
  const out = 1 - ramp(f, 57, 63);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 220, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800, opacity: out }}>
      <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "14px 50px 24px", fontSize: 88, lineHeight: 1.4 }}>الحيطة دي…</div>
      <div style={{ marginTop: 14 }}>
        <span style={{ display: "inline-block", background: BRAND.red, color: "white", borderRadius: 32, padding: "8px 44px 18px", fontSize: 80, lineHeight: 1.4, opacity: Math.min(1, ask), transform: `scale(${0.7 + 0.3 * ask})` }}>وراها إيه؟</span>
      </div>
    </div>
  );
};

const Line: React.FC<{ text: string; color: string }> = ({ text, color }) => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, 8, backOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 1330, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
      <span style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 36, borderBottom: `14px solid ${color}`, padding: "18px 56px 24px", fontSize: 84, lineHeight: 1.4, opacity: Math.min(1, k), transform: `scale(${0.75 + 0.25 * k})` }}>{text}</span>
    </div>
  );
};

// Recording marks that ride on the phone's screen; same path as phone_at() in wall.py.
const Rec: React.FC = () => {
  const f = useCurrentFrame();
  const u = f / 24;
  const smooth = (x: number) => easeInOut(Math.min(1, Math.max(0, x)));
  const s = Math.min(1, Math.max(0, (u - 1.5) / 1.8));
  const a = s * s * (3 - 2 * s);
  const x = 540 + (-0.04 + 0.052 * a + 0.003 * Math.sin(u * 1.7)) * 6582;
  const y = 1039 - 0.002 * Math.sin(u * 2.3) * 6582;
  const on = smooth((u - 0.7) / 0.25);
  const sec = Math.floor(u);
  return (
    <div style={{ position: "absolute", left: x - 205, top: y - 488, width: 410, height: 976, opacity: on }}>
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 14, fontFamily: headingFont, fontWeight: 700, fontSize: 36, color: "white", textShadow: "0 2px 10px #000a" }}>
        <span style={{ width: 26, height: 26, borderRadius: 13, background: "#ff2d3a", opacity: u % 1 < 0.6 ? 1 : 0.25 }} />
        00:0{sec}
      </div>
      <div style={{ position: "absolute", bottom: 26, left: 155, width: 100, height: 100, borderRadius: 50, border: "7px solid white", boxSizing: "border-box", padding: 19 }}>
        <div style={{ width: 48, height: 48, borderRadius: 11, background: "#ff2d3a" }} />
      </div>
    </div>
  );
};

const Close: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 2, 12, easeOut);
  const b = ramp(f, 24, 34, backOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 225, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
      <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "14px 52px 26px", fontSize: 84, lineHeight: 1.4, opacity: a, transform: `translateY(${(1 - a) * -40}px)` }}>ابعت الفيديو ده</div>
      <div style={{ marginTop: 14 }}>
        <span style={{ display: "inline-block", background: BRAND.red, color: "white", borderRadius: 32, padding: "8px 42px 18px", fontSize: 66, lineHeight: 1.4, opacity: Math.min(1, b), transform: `scale(${0.7 + 0.3 * b})` }}>لحد بيشطّب دلوقتي</span>
      </div>
    </div>
  );
};

export const BehindWall: React.FC<{ score: boolean }> = ({ score }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {SHOTS.map(([n, a, b]) => (
        <Sequence key={n} from={a} durationInFrames={b - a} layout="none">
          <Video src={staticFile(`reels/wall/${n}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
        </Sequence>
      ))}
      {f < 63 ? <Hook /> : null}
      {LINES.map((l) => <Sequence key={l.text} from={l.from} durationInFrames={l.to - l.from} layout="none"><Line text={l.text} color={l.color} /></Sequence>)}
      <Sequence from={152} durationInFrames={61} layout="none"><Tag f={f - 152} text="بعد المحارة" says="كل ده بيختفي" at={29} /></Sequence>
      <Sequence from={213} durationInFrames={82} layout="none"><Tag f={f - 213} text="أول مسمار هتدقه…" says="ييجي في ماسورة!" at={46} color="#ff3b46" /></Sequence>
      <Sequence from={295} durationInFrames={109} layout="none">
        <Rec />
        <Tag f={f - 295} text={f < 343 ? "قبل المحارة" : "صوّر كل حيطة"} says="وجنبها متر" at={81} />
      </Sequence>
      <Sequence from={404} layout="none"><Close /></Sequence>
      <Logo />
      {score ? <Audio src={staticFile("music/behind-the-wall/score.mp3")} volume={(n) => interpolate(n, [0, 460, 482], [0.4, 0.4, 0.6], clamp)} /> : null}
      <Audio src={staticFile("music/behind-the-wall/foley.mp3")} />
      <Audio src={staticFile("music/behind-the-wall/voice.mp3")} />
    </AbsoluteFill>
  );
};
