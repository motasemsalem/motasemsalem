import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { clamp, easeInOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import { Big, Logo, Tag } from "./ReelParts";

// «عرض السعر أبو سطر واحد»: shots from scripts/film/quote.py, sound from scripts/film/reel_sound.py. 24 fps. The voice starts at 0.30 s.
export const ITEMIZED_FRAMES = 640;
const SHOTS: [string, number, number][] = [["one", 0, 193], ["items", 193, 354], ["measure", 354, 428], ["doc", 428, 523], ["end", 523, ITEMIZED_FRAMES]];
const RED = "#ff3b46";

// Centimetres read off the tape as it runs (same path as Measure.at in quote.py).
const Reading: React.FC<{ f: number }> = ({ f }) => {
  const cm = Math.round(21 + 245 * interpolate(f / 24, [0.15, 2.45], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) }));
  return (
    <div style={{ position: "absolute", top: 1290, left: 0, right: 0, textAlign: "center", opacity: ramp(f, 2, 10, easeInOut) }}>
      <span dir="rtl" style={{ display: "inline-block", minWidth: 430, background: BRAND.navy, color: "white", borderRadius: 34, padding: "12px 46px 24px", fontFamily: headingFont, fontWeight: 800, fontSize: 92, lineHeight: 1.4 }}>
        {cm.toLocaleString("ar-EG", { useGrouping: false })} <span style={{ fontSize: 58 }}>سم</span>
      </span>
    </div>
  );
};

export const ItemizedQuote: React.FC<{ score: boolean }> = ({ score }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {SHOTS.map(([n, a, b]) => (
        <Sequence key={n} from={a} durationInFrames={b - a} layout="none">
          <Video src={staticFile(`reels/quote/${n}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
        </Sequence>
      ))}
      {f < 106 ? <Big f={f} first="عرض تشطيب" second="سطر واحد؟" at={38} from={-1} /> : null}
      {f >= 106 && f < 193 ? <Tag f={f - 106} text="مش هتعرف دافع في إيه" says="ولا إيه اللي مش داخل" at={48} color={RED} /> : null}
      {f >= 193 && f < 272 ? <Tag f={f - 193} text="اطلب مقايسة" says="كل بند بكميته" at={31} /> : null}
      {f >= 272 && f < 316 ? <Tag f={f - 272} text="الخامة" says="بالماركة والموديل" at={8} /> : null}
      {f >= 316 && f < 354 ? <Tag f={f - 316} text="والمصنعية" says="بند لوحدها" at={8} /> : null}
      {f >= 354 && f < 428 ? <><Tag f={f - 354} text="الكميات تتقاس في الموقع" says="مش بالتقريب" at={41} /><Reading f={f - 354} /></> : null}
      {f >= 428 && f < 523 ? <Tag f={f - 428} text="المقايسة بند بند" says="قبل ما تمضي" at={62} /> : null}
      {f >= 523 ? <Big f={f - 523} first="ابعتلنا كلمة «معاينة»" second="والمهندس يجيلك" at={45} size={80} /> : null}
      <Logo />
      {score ? <Audio src={staticFile("music/itemized-quote/score.mp3")} volume={0.4} /> : null}
      <Audio src={staticFile("music/itemized-quote/foley.mp3")} />
      <Audio src={staticFile("music/itemized-quote/voice.mp3")} />
    </AbsoluteFill>
  );
};
