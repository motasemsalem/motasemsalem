import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import { Logo, Tag } from "./ReelParts";

// «أوضة واحدة و٤ إضاءات»: shots from scripts/film/lights.py, sound from scripts/film/reel_sound.py. 24 fps. The voice starts at 0.30 s.
export const FOUR_LIGHTS_FRAMES = 488;
const AT = [105, 170, 242, 310, 372];
const AR = ["١", "٢", "٣", "٤"];
const LOOKS = [
  { name: "لمبة واحدة في النص", says: "الأوضة باهتة" },
  { name: "إضاءة مخفية في السقف", says: "السقف بيعلى" },
  { name: "سبوتات على الحيطة", says: "الخشب بينطق" },
  { name: "أباجورة جنب الكنبة", says: "بقت بيت" },
];
const SAYS = [146, 212, 280, 352]; // frame where the voice reaches each verdict
const still = (i: number) => staticFile(`reels/lights/${i + 1}.jpg`);

// The four looks flick past while the voice says that only the light changes.
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const i = Math.min(3, Math.floor(f / 25));
  const only = ramp(f, 64, 74, backOut);
  return (
    <AbsoluteFill>
      <Img src={still(i)} style={{ width: 1080, height: 1920, transform: `scale(${1 + f * 0.0007})` }} />
      <div dir="rtl" style={{ position: "absolute", top: 220, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
        <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "18px 50px 28px", fontSize: 96, lineHeight: 1.4 }}>نفس الأوضة</div>
        <div style={{ marginTop: 16 }}>
          <span style={{ display: "inline-block", background: BRAND.red, color: "white", borderRadius: 30, padding: "10px 40px 18px", fontSize: 62, lineHeight: 1.4, opacity: Math.min(1, only), transform: `scale(${0.7 + 0.3 * only})` }}>الفرق في الإضاءة بس</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Look: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Video src={staticFile(`reels/lights/${i + 1}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
      <Tag f={f} n={AR[i]} text={LOOKS[i].name} says={LOOKS[i].says} at={SAYS[i] - AT[i]} />
    </AbsoluteFill>
  );
};

const Close: React.FC = () => {
  const f = useCurrentFrame();
  const ask = ramp(f, 2, 12, easeOut);
  const write = ramp(f, 44, 54, backOut);
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {LOOKS.map((l, i) => {
        const k = ramp(f, i * 3, 10 + i * 3, easeOut);
        const col = i % 2 ? 0 : 1; // right to left
        return (
          <div key={l.name} style={{ position: "absolute", left: 60 + col * 490, top: 560 + Math.floor(i / 2) * 520, width: 470, height: 500, borderRadius: 34, overflow: "hidden", opacity: k, transform: `scale(${0.9 + 0.1 * k})` }}>
            <Img src={still(i)} style={{ position: "absolute", width: 560, left: -45, top: -290 }} />
            <div style={{ position: "absolute", top: 20, right: 20, width: 104, height: 104, borderRadius: 28, background: BRAND.red, color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: 70, lineHeight: "102px", textAlign: "center" }}>{AR[i]}</div>
          </div>
        );
      })}
      <div dir="rtl" style={{ position: "absolute", top: 230, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800, color: "white" }}>
        <div style={{ fontSize: 76, lineHeight: 1.4, opacity: ask, transform: `translateY(${(1 - ask) * 30}px)` }}>إضاءة أوضتك أنهي رقم؟</div>
        <span style={{ display: "inline-block", marginTop: 14, background: "white", color: BRAND.navy, borderRadius: 30, padding: "8px 40px 16px", fontSize: 58, lineHeight: 1.4, opacity: Math.min(1, write), transform: `scale(${0.7 + 0.3 * write})` }}>اكتبها في كومنت</span>
      </div>
    </AbsoluteFill>
  );
};

export const FourLights: React.FC<{ score: boolean }> = ({ score }) => (
  <AbsoluteFill style={{ background: BRAND.navy }}>
    <Sequence durationInFrames={AT[0]} layout="none"><Hook /></Sequence>
    {LOOKS.map((l, i) => <Sequence key={l.name} from={AT[i]} durationInFrames={AT[i + 1] - AT[i]} layout="none"><Look i={i} /></Sequence>)}
    <Sequence from={AT[4]} layout="none"><Close /></Sequence>
    <Logo />
    {score ? <Audio src={staticFile("music/four-lights/score.mp3")} volume={0.4} /> : null}
    <Audio src={staticFile("music/four-lights/foley.mp3")} />
    <Audio src={staticFile("music/four-lights/voice.mp3")} />
  </AbsoluteFill>
);
