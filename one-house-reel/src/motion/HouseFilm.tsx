import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { clamp, easeInOut, easeOut, ramp } from "../cues";
import { bodyFont, BRAND, headingFont } from "../theme";
import V from "./film-voice.json";

// The 3D company film: shots from scripts/film/shots.py (24 fps), played at 24 fps so no frame repeats; titles and sound timed to the owner's voice (film-voice.json, from scripts/film/voice.py).
export const HOUSE_FILM_FPS = 24;
export const HOUSE_FILM_FRAMES = 900;
// Times below are in 30ths of a second, like the voice cues; the film itself runs at 24.
const K = 30 / HOUSE_FILM_FPS;
const LENGTH = HOUSE_FILM_FRAMES * K;
const frame = (t: number) => Math.round(t / K);
const useTime = () => useCurrentFrame() * K;
const s = (t: number) => Math.round(t * 30);
const SHOTS: [string, number, number][] = [
  ["hook", 0, 2.9], ["phone", 2.9, 9], ["house", 9, 14.6], ["flat", 14.6, 20.9], ["corner", 20.9, 22], ["table", 22, 23], ["unit", 23, 28.8], ["model", 28.8, 32.8],
];
const END = s(32.8);

type Line = { text: string; at: number; accent?: boolean };
// A small line, then big lines that slide up out of a mask as they are said.
const Title: React.FC<{ to: number; small?: Line; lines: Line[]; size?: number }> = ({ to, small, lines, size = 118 }) => {
  const f = useTime();
  const first = Math.min(...lines.map((l) => l.at), small?.at ?? 1e9);
  if (f < first || f >= to) return null;
  const out = ramp(f, to - 8, to, easeInOut);
  const up = (at: number) => ramp(f, at - 3, at + 13, easeOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 236, right: 72, left: 72, color: "white", opacity: 1 - out, transform: `translateY(${-24 * out}px)` }}>
      <div style={{ position: "absolute", right: 0, top: 14, width: 9, height: `calc((100% - 34px) * ${ramp(f, first, first + 16, easeOut)})`, background: BRAND.red }} />
      <div style={{ paddingRight: 38 }}>
        {small ? <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 50, lineHeight: 1.45, opacity: up(small.at) }}>{small.text}</div> : null}
        {lines.map((l) => (
          <div key={l.text} style={{ overflow: "hidden", marginBlock: "-0.06em" }}>
            <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: size, lineHeight: 1.42, transform: `translateY(${(1 - up(l.at)) * 105}%)`, color: l.accent ? "#ff4353" : "white", textShadow: "0 4px 30px rgba(2,13,28,.45)" }}>{l.text}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

const talk = Object.values(V) as [number, number][];
const music = (n: number) => {
  const f = n * K;
  const near = Math.min(...talk.map(([a, b]) => (f < a ? a - f : f > b ? f - b : 0)));
  return interpolate(near, [4, 16], [0.2, 0.42], clamp) * interpolate(f, [0, 8, LENGTH - 45, LENGTH], [0, 1, 1, 0], clamp);
};

const SFX: [string, number, number][] = [
  ["whoosh", s(2.8), 0.4], ["pop", s(4.62), 0.4], ["swoosh", s(5.35), 0.35], ["pop", s(6.6), 0.25], ["pop", s(6.85), 0.25], ["whoosh", s(8), 0.45],
  ["impact", s(9.5), 0.3], ["impact", s(10.25), 0.25], ["impact", s(11), 0.25], ["impact", s(11.7), 0.25], ["swoosh", s(12.2), 0.3], ["chime", s(13.3), 0.3],
  ["swoosh", s(16.3), 0.3], ["whoosh", s(17.4), 0.35], ["swoosh", s(18.3), 0.3], ["impact", s(19.4), 0.22], ["chime", s(20.15), 0.35], ["whoosh", s(20.85), 0.3], ["whoosh", s(21.95), 0.3],
  ["whoosh", s(22.95), 0.4], ["pop", s(24.2), 0.25], ["pop", s(24.5), 0.25], ["pop", s(24.9), 0.25], ["swoosh", s(25.4), 0.25], ["chime", s(26.5), 0.3], ["swoosh", s(27.1), 0.35], ["swoosh", s(27.95), 0.35],
  ["whoosh", s(28.7), 0.35], ["impact", END, 0.45], ["chime", END + 8, 0.35],
];

const EndCard: React.FC = () => {
  const f = useTime() - END;
  const logo = ramp(f, 0, 18, easeOut);
  const row = (at: number) => ({ transform: `translateY(${(1 - ramp(f + END, at - 3, at + 13, easeOut)) * 105}%)` });
  return (
    <AbsoluteFill>
      <Img src={staticFile("film/house-end.jpg")} style={{ width: 1080, height: 1920, transform: `scale(${1.03 + f * 0.0005})`, transformOrigin: "55% 60%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(4,20,44,.93) 0%, rgba(4,20,44,.86) 34%, rgba(4,20,44,.12) 62%, rgba(4,20,44,.35) 100%)" }} />
      <Img src={staticFile("brand/logo-white.png")} style={{ position: "absolute", top: 214, left: 300, width: 480, opacity: logo, transform: `scale(${0.94 + 0.06 * logo})` }} />
      <div dir="rtl" style={{ position: "absolute", top: 520, left: 0, right: 0, textAlign: "center", color: "white", fontFamily: headingFont, fontWeight: 800 }}>
        <div style={{ overflow: "hidden" }}><div style={{ fontSize: 124, lineHeight: 1.42, ...row(V.yours[0]) }}>ارسم <span style={{ color: "#ff4353" }}>شقتك</span></div></div>
        <div style={{ overflow: "hidden" }}><div style={{ fontSize: 76, lineHeight: 1.5, ...row(V.rest[0]) }}>وسيب الباقي علينا</div></div>
      </div>
    </AbsoluteFill>
  );
};

export const HouseFilm: React.FC = () => {
  const f = useTime();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {SHOTS.map(([n, a, b]) => (
        <Sequence key={n} from={frame(s(a))} durationInFrames={frame(s(b)) - frame(s(a))} layout="none">
          <Video src={staticFile(`reels/film/${n}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
        </Sequence>
      ))}
      {f < END ? <AbsoluteFill style={{ background: "linear-gradient(rgba(4,20,44,.82) 0%, rgba(4,20,44,.6) 26%, rgba(4,20,44,0) 46%)" }} /> : null}
      {f < END ? <Img src={staticFile("brand/logo-white.png")} style={{ position: "absolute", top: 104, left: 72, height: 84, opacity: ramp(f, 0, 12) }} /> : null}
      <Title to={s(2.9)} lines={[{ text: "عندك شقة؟", at: V.ask[0] }, { text: "تبدأ منين؟", at: V.where[0] + 12, accent: true }]} />
      <Title to={s(5)} small={{ text: "على موقعنا", at: V.open[0] + 26 }} lines={[{ text: "استوديو التصميم", at: V.open[0] }]} size={90} />
      <Title to={s(9)} small={{ text: "ارسم مخطط شقتك", at: V.draw[0] }} lines={[{ text: "في دقيقة", at: V.draw[0] + 30, accent: true }, { text: "وابعته لمهندس", at: V.send[0] }]} size={104} />
      <Title to={s(14.6)} small={{ text: "إحنا ون هاوس", at: V.we[0] }} lines={[{ text: "من الطوب", at: V.brick[0] + 18 }, { text: "للمفتاح", at: V.key[0] + 14, accent: true }]} />
      <Title to={s(16.6)} lines={[{ text: "بنبني", at: V.build[0] }, { text: "وبنشطّب", at: V.finish[0], accent: true }]} />
      <Title to={s(20.9)} lines={[{ text: "محارة", at: V.plaster[0] }, { text: "أرضيات", at: V.floors[0] }, { text: "إضاءة", at: V.light[0], accent: true }]} size={96} />
      <Title to={s(23)} small={{ text: "كل تفصيلة", at: V.every[0] }} lines={[{ text: "في مكانها", at: V.every[0] + 22 }]} />
      <Title to={s(28.8)} small={{ text: "من مصنعنا", at: V.factory[0] + 8 }} lines={[{ text: "وحدات حمام", at: V.units[0] + 14 }, { text: "بورديوم", at: V.units[0] + 40, accent: true }]} size={108} />
      <Title to={END} small={{ text: "فريق واحد", at: V.team[0] }} lines={[{ text: "من أول خط", at: V.line[0] }, { text: "لآخر لمسة", at: V.touch[0], accent: true }]} />
      {f >= END ? <EndCard /> : null}
      <AbsoluteFill style={{ background: BRAND.navy, opacity: 1 - ramp(f, 0, 6) }} />
      <Audio src={staticFile("music/finishing-score.mp3")} volume={music} />
      <Audio src={staticFile("voiceover/one-house-film/timed.mp3")} />
      {SFX.map(([n, at, v], i) => <Sequence key={i} from={frame(at)} layout="none"><Audio src={staticFile(`sfx/${n}.wav`)} volume={v * 0.55} /></Sequence>)}
    </AbsoluteFill>
  );
};
