import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import { Logo } from "./ReelParts";

// «أوضة بتطلع من الأرض»: shots from scripts/film/build.py, sound from scripts/film/reel_sound.py. 24 fps. Labels stay small and low: the picture is the point.
const SHOTS: { id: string; len: number; name?: string }[] = [
  { id: "hook", len: 86 },
  { id: "dig", len: 103, name: "التخطيط والحفر" },
  { id: "mesh", len: 101, name: "حديد القاعدة" },
  { id: "cage", len: 101, name: "أسياخ العمود والكانات" },
  { id: "pour", len: 106, name: "صب القاعدة" },
  { id: "fill", len: 77, name: "العزل والردم" },
  { id: "form", len: 110, name: "شدة العمود" },
  { id: "roof", len: 120, name: "شدة السقف والصب" },
  { id: "brick", len: 120, name: "المباني" },
  { id: "wall", len: 86, name: "المباني" },
  { id: "pipes", len: 96, name: "مواسير الكهربا" },
  { id: "plaster", len: 120, name: "الطرطشة والمحارة" },
  { id: "paint", len: 101, name: "الدهان" },
  { id: "end", len: 110 },
];
export const ONE_ROOM_FRAMES = SHOTS.reduce((a, s) => a + s.len, 0);

const Name: React.FC<{ n: number; text: string }> = ({ n, text }) => {
  const k = ramp(useCurrentFrame(), 3, 14, easeOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 1430, right: 70, display: "flex", alignItems: "center", gap: 22, opacity: k, transform: `translateX(${(1 - k) * 50}px)`, fontFamily: headingFont, fontWeight: 800 }}>
      <div style={{ background: BRAND.red, color: "white", borderRadius: 22, width: 84, height: 84, fontSize: 50, lineHeight: "82px", textAlign: "center" }}>{n.toLocaleString("ar-EG")}</div>
      <div style={{ background: BRAND.navy, color: "white", borderRadius: 26, padding: "8px 34px 16px", fontSize: 52, lineHeight: 1.4, whiteSpace: "nowrap" }}>{text}</div>
    </div>
  );
};

const Title: React.FC<{ lines: string[]; from: number }> = ({ lines, from }) => {
  const f = useCurrentFrame();
  return (
    <div dir="rtl" style={{ position: "absolute", top: 222, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
      {lines.map((t, i) => {
        const k = from < 0 && i === 0 ? 1 : ramp(f, Math.max(0, from) + i * 34, Math.max(0, from) + 10 + i * 34, easeOut);
        return <div key={t} style={{ marginBottom: 14, opacity: k, transform: `translateY(${(1 - k) * -30}px)` }}><span style={{ display: "inline-block", background: i ? BRAND.red : BRAND.navy, color: "white", borderRadius: 34, padding: "10px 46px 20px", fontSize: i ? 66 : 84, lineHeight: 1.4 }}>{t}</span></div>;
      })}
    </div>
  );
};

export const OneRoom: React.FC<{ score: boolean }> = ({ score }) => {
  let at = 0, n = 0, last = "";
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {SHOTS.map((s) => {
        const from = at; at += s.len;
        if (s.name && s.name !== last) { n += 1; last = s.name; }
        return (
          <Sequence key={s.id} from={from} durationInFrames={s.len} layout="none">
            <Video src={staticFile(`reels/room/${s.id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
            {s.id === "hook" ? <Title lines={["أوضة واحدة", "بتطلع من الأرض إزاي؟"]} from={-1} /> : null}
            {s.id === "end" ? <Title lines={["أوضة عادية", "وراها كل ده"]} from={4} /> : null}
            {s.name ? <Name n={n} text={s.name} /> : null}
          </Sequence>
        );
      })}
      <Logo />
      {score ? <Audio src={staticFile("music/one-room/score.mp3")} volume={0.35} /> : null}
      <Audio src={staticFile("music/one-room/foley.mp3")} />
      <Audio src={staticFile("music/one-room/voice.mp3")} />
    </AbsoluteFill>
  );
};
