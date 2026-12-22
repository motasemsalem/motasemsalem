import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, pop } from "../cues";
import { bodyFont, BRAND, headingFont } from "../theme";

// Look test for Beeto, the mascot (3D from scripts/mascot). 30 fps over 24 fps renders.
export const BEETO_SAMPLE_FRAMES = 240;
const CUT = 99;

const Title: React.FC<{ from: number; to: number; top: string; big: string; accent?: string }> = ({ from, to, top, big, accent }) => {
  const f = useCurrentFrame();
  if (f < from || f > to) return null;
  const a = pop(f, from, 14, backOut);
  const b = pop(f, from + 6, 14, backOut);
  const out = pop(f, to - 8, 8, easeInOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 262, left: 0, right: 0, textAlign: "center", color: "white", opacity: 1 - out }}>
      <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 52, lineHeight: 1.4, opacity: Math.min(1, a), transform: `translateY(${(1 - a) * 30}px)` }}>{top}</div>
      <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 132, lineHeight: 1.3, transform: `scale(${0.6 + 0.4 * b})`, opacity: Math.min(1, b) }}>
        {big} {accent ? <span style={{ background: BRAND.red, padding: "0 0.18em 0.06em" }}>{accent}</span> : null}
      </div>
    </div>
  );
};

const SFX: [string, number, number][] = [["whoosh", 0, 0.6], ["impact", 11, 0.45], ["pop", 30, 0.6], ["whoosh", CUT - 6, 0.5], ["pop", CUT + 12, 0.5], ["swoosh", CUT + 42, 0.8], ["chime", CUT + 94, 0.5]];

export const BeetoSample: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      <Video src={staticFile("reels/beeto-sample.mp4")} muted style={{ width: 1080, height: 1920 }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(2,13,28,0.45), rgba(2,13,28,0) 32%)" }} />
      <Img src={staticFile("brand/logo-white.png")} style={{ position: "absolute", top: 112, right: 60, height: 92 }} />
      <Title from={30} to={CUT} top="أهلاً، أنا" big="بيتو" />
      <Title from={CUT + 8} to={CUT + 200} top="من مصنع ون هاوس" big="وحدات" accent="بورديوم" />
      <Audio src={staticFile("music/finishing-score.mp3")} volume={(k) => interpolate(k, [0, 6, 215, 240], [0, 0.6, 0.6, 0], clamp)} />
      {SFX.map(([n, at, v], i) => <Sequence key={i} from={at} layout="none"><Audio src={staticFile(`sfx/${n}.wav`)} volume={v} /></Sequence>)}
      <AbsoluteFill style={{ background: BRAND.navy, opacity: 1 - pop(f, 0, 4) }} />
    </AbsoluteFill>
  );
};
