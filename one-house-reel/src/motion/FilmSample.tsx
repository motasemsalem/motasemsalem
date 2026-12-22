import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, pop } from "../cues";
import { bodyFont, BRAND, headingFont } from "../theme";

// Look test for the 3D company film: a plan drawn in the website's studio grows off the phone, then the flat goes from bare brick to handover (frames from scripts/film). 30 fps over 24 fps renders.
export const FILM_SAMPLE_FRAMES = 405;
const CUT = 150;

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

const SFX: [string, number, number][] = [["pop", 27, 0.35], ["pop", 36, 0.35], ["pop", 45, 0.35], ["swoosh", 58, 0.4], ["whoosh", 100, 0.6], ["whoosh", CUT + 30, 0.4], ["swoosh", CUT + 52, 0.5], ["whoosh", CUT + 90, 0.5], ["swoosh", CUT + 105, 0.4], ["impact", CUT + 160, 0.4], ["pop", CUT + 170, 0.4], ["pop", CUT + 176, 0.35], ["chime", CUT + 188, 0.5]];

export const FilmSample: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {f < CUT ? <Video src={staticFile("reels/film-plan.mp4")} muted style={{ width: 1080, height: 1920 }} /> : null}
      <Sequence from={CUT} layout="none"><Video src={staticFile("reels/film-room.mp4")} muted style={{ width: 1080, height: 1920 }} /></Sequence>
      <AbsoluteFill style={{ background: "linear-gradient(rgba(2,13,28,0.72), rgba(2,13,28,0) 38%)" }} />
      <Img src={staticFile("brand/logo-white.png")} style={{ position: "absolute", top: 112, right: 60, height: 92 }} />
      <Title from={6} to={CUT - 20} top="استوديو التصميم على موقعنا" big="ارسم" accent="شقتك" />
      <Title from={CUT + 6} to={CUT + 76} top="وإحنا ننفّذها" big="من" accent="الطوب" />
      <Title from={CUT + 84} to={CUT + 158} top="كل تفصيلة في مكانها" big="بنبني" accent="ونشطّب" />
      <Title from={CUT + 168} to={CUT + 400} top="وتستلمها" big="على" accent="المفتاح" />
      <Audio src={staticFile("music/finishing-score.mp3")} volume={(k) => interpolate(k, [0, 6, 378, 404], [0, 0.7, 0.7, 0], clamp)} />
      {SFX.map(([n, at, v], i) => <Sequence key={i} from={at} layout="none"><Audio src={staticFile(`sfx/${n}.wav`)} volume={v} /></Sequence>)}
      <AbsoluteFill style={{ background: BRAND.navy, opacity: 1 - pop(f, 0, 4) }} />
    </AbsoluteFill>
  );
};
