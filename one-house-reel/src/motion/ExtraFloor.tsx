import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { BRAND } from "../theme";
import { Big, Logo, Tag } from "./ReelParts";

// «قبل ما تعلّي دور»: shots from scripts/film/floor.py, sound from scripts/film/reel_sound.py. 24 fps. The voice starts at 0.30 s.
export const EXTRA_FLOOR_FRAMES = 704;
const RED = "#ff3b46";
const SHOTS: { id: string; from: number; to: number; tag?: { text: string; says?: string; at?: number; color?: string } }[] = [
  { id: "hook", from: 0, to: 89 },
  { id: "base", from: 89, to: 209, tag: { text: "البيت متصمم على عدد أدوار", says: "الأساس والأعمدة محسوبين", at: 62 } },
  { id: "crack", from: 209, to: 283, tag: { text: "دور زيادة من غير حساب", says: "شروخ في الأعمدة", at: 38, color: RED } },
  { id: "sink", from: 283, to: 322, tag: { text: "دور زيادة من غير حساب", says: "هبوط في الأساس", at: 3, color: RED } },
  { id: "paper", from: 322, to: 392, tag: { text: "الصح: مهندس إنشائي", says: "يراجع الرسومات", at: 40 } },
  { id: "check", from: 392, to: 492, tag: { text: "ويكشف على البيت", says: "يستحمل ولا محتاج تدعيم؟", at: 32 } },
  { id: "right", from: 492, to: 584, tag: { text: "التعلية بتبدأ بالحساب", says: "مش بالطوب", at: 70 } },
  { id: "end", from: 584, to: EXTRA_FLOOR_FRAMES },
];

export const ExtraFloor: React.FC<{ score: boolean }> = ({ score }) => {
  const f = useCurrentFrame();
  const s = SHOTS.find((q) => f < q.to) ?? SHOTS[SHOTS.length - 1];
  const u = f - s.from;
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {SHOTS.map((q) => (
        <Sequence key={q.id} from={q.from} durationInFrames={q.to - q.from} layout="none">
          <Video src={staticFile(`reels/floor/${q.id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
        </Sequence>
      ))}
      {s.id === "hook" ? <Big f={u} first="ناوي تعلّي دور؟" second="استنى قبل أول طوبة" at={48} from={-1} /> : null}
      {s.tag ? <Tag f={s.id === "sink" ? u + 20 : u} {...s.tag} at={s.id === "sink" ? 22 : s.tag.at} /> : null}
      {s.id === "end" ? <Big f={u} first="ابعتلنا كلمة «معاينة»" second="والمهندس يجيلك" at={49} size={80} /> : null}
      <Logo />
      {score ? <Audio src={staticFile("music/extra-floor/score.mp3")} volume={0.4} /> : null}
      <Audio src={staticFile("music/extra-floor/foley.mp3")} />
      <Audio src={staticFile("music/extra-floor/voice.mp3")} />
    </AbsoluteFill>
  );
};
