import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import { Logo, Tag } from "./ReelParts";

// «كبّر الأوضة من غير هدّ»: shots from scripts/film/small.py, sound from scripts/film/reel_sound.py. 24 fps. The voice starts at 0.30 s.
export const SMALL_ROOM_FRAMES = 474;
const MOVES = [
  { id: "curtain", from: 109, to: 187, at: 155, text: "ستارة من السقف للأرض", says: "الحيطة بتعلى" },
  { id: "legs", from: 187, to: 256, at: 220, text: "فرش رجليه باينة", says: "الأرض بتوسع" },
  { id: "mirror", from: 256, to: 325, at: 291, text: "مراية قدام الشباك", says: "النور بيزيد" },
  { id: "colour", from: 325, to: 408, at: 370, text: "لون واحد للحيطة والسقف", says: "الحدود بتختفي" },
];
const AR = ["١", "٢", "٣", "٤"];

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const b = ramp(f, 46, 56, backOut);
  return (
    <AbsoluteFill>
      <Video src={staticFile("reels/small/hook.mp4")} muted style={{ width: 1080, height: 1920 }} />
      <div dir="rtl" style={{ position: "absolute", top: 220, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
        <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "14px 50px 26px", fontSize: 88, lineHeight: 1.4 }}>كبّر الأوضة</div>
        <div style={{ marginTop: 14 }}>
          <span style={{ display: "inline-block", background: BRAND.red, color: "white", borderRadius: 32, padding: "8px 44px 18px", fontSize: 72, lineHeight: 1.4, opacity: Math.min(1, b), transform: `scale(${0.7 + 0.3 * b})` }}>من غير ما تهدّ حيطة</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Label: React.FC<{ text: string; side: "left" | "right"; k: number; red?: boolean }> = ({ text, side, k, red }) => (
  <div style={{ position: "absolute", top: 1480, [side]: 60, background: red ? BRAND.red : BRAND.navy, color: "white", borderRadius: 28, padding: "8px 40px 18px", fontFamily: headingFont, fontWeight: 800, fontSize: 62, lineHeight: 1.4, opacity: k }}>{text}</div>
);

// The same view before and after, wiped by a line that crosses the room and settles in the middle.
const Close: React.FC = () => {
  const f = useCurrentFrame();
  const x = interpolate(f, [2, 24, 44], [1080, 170, 540], { ...clamp, easing: easeInOut });
  const a = ramp(f, 2, 12, easeOut);
  const b = ramp(f, 24, 34, backOut);
  return (
    <AbsoluteFill>
      <Img src={staticFile("reels/small/after.jpg")} style={{ position: "absolute", width: 1080, height: 1920 }} />
      <Img src={staticFile("reels/small/before.jpg")} style={{ position: "absolute", width: 1080, height: 1920, clipPath: `inset(0 ${1080 - x}px 0 0)` }} />
      <div style={{ position: "absolute", left: x - 5, top: 0, width: 10, height: 1920, background: "white" }} />
      <Label text="قبل" side="left" k={ramp(f, 34, 42)} />
      <Label text="بعد" side="right" k={ramp(f, 10, 18)} red />
      <div dir="rtl" style={{ position: "absolute", top: 225, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
        <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "14px 52px 26px", fontSize: 88, lineHeight: 1.4, opacity: a, transform: `translateY(${(1 - a) * -40}px)` }}>احفظ الفيديو</div>
        <div style={{ marginTop: 14 }}>
          <span style={{ display: "inline-block", background: "white", color: BRAND.navy, borderRadius: 32, padding: "8px 42px 18px", fontSize: 66, lineHeight: 1.4, opacity: Math.min(1, b), transform: `scale(${0.7 + 0.3 * b})` }}>هتحتاجه</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Move: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const m = MOVES[i];
  return (
    <AbsoluteFill>
      <Video src={staticFile(`reels/small/${m.id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
      <Tag f={f} n={AR[i]} text={m.text} says={m.says} at={m.at - m.from} />
    </AbsoluteFill>
  );
};

export const SmallRoom: React.FC<{ score: boolean }> = ({ score }) => (
  <AbsoluteFill style={{ background: BRAND.navy }}>
    <Sequence durationInFrames={109} layout="none"><Hook /></Sequence>
    {MOVES.map((m, i) => <Sequence key={m.id} from={m.from} durationInFrames={m.to - m.from} layout="none"><Move i={i} /></Sequence>)}
    <Sequence from={408} layout="none"><Close /></Sequence>
    <Logo />
    {score ? <Audio src={staticFile("music/small-room/score.mp3")} volume={0.4} /> : null}
    <Audio src={staticFile("music/small-room/foley.mp3")} />
    <Audio src={staticFile("music/small-room/voice.mp3")} />
  </AbsoluteFill>
);
