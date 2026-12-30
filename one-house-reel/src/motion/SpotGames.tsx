import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { backOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import order from "./order-track.json";
import { Logo } from "./ReelParts";
import { AR, Ask, GREEN, Mark, Pill, RED, Shot, Sound, Stack, Timer } from "./SpotMistake";

// Three more games: «صح ولا غلط؟», «خمّن المرحلة», «رتّب الخطوات». Shots come from scripts/film/{verdict,guess,order}.py, sound from scripts/film/spot_sound.py. 24 fps, a beat every 12 frames.

const Film: React.FC<{ film: string; children: React.ReactNode }> = ({ film, children }) => (
  <AbsoluteFill style={{ background: BRAND.navy }}>{children}<Logo /><Sound film={film} /></AbsoluteFill>
);
const Clip: React.FC<{ film: string; id: string; from: number; n?: number; children?: React.ReactNode }> = ({ film, id, from, n, children }) => (
  <Sequence from={from} durationInFrames={n} layout="none"><AbsoluteFill><Shot film={film} id={id} /></AbsoluteFill>{children}</Sequence>
);
const Badge: React.FC<{ children: React.ReactNode; size: number; bg?: string }> = ({ children, size, bg = BRAND.red }) => (
  <span style={{ display: "block", width: size, height: size, borderRadius: size * 0.3, background: bg, color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: size * 0.66, lineHeight: `${size * 0.93}px`, textAlign: "center", flex: "none" }}>{children}</span>
);

// ---- 1: true or false ----
const CLAIMS = [
  { id: "beam", claim: "الخرسانة تكفي من غير حديد", ok: false, why: "بتتكسر فجأة", fix: "الحديد هو اللي بيمسكها" },
  { id: "brick", claim: "المية بتطلع لفوق جوه الطوب", ok: true, why: "الطوب بيشربها زي السفنجة", fix: "علشان كده بنعزل من تحت" },
  { id: "tiles", claim: "البلاط من غير فواصل أحسن", ok: false, why: "بيتمدد في الحر ويرفع", fix: "سيب فاصل بين البلاط" },
];
const VR = 204;
export const SPOT_VERDICT_FRAMES = VR * 3 + 72;

const Claim: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  return (
    <>
      <Stack>
        <Pill k={i ? ramp(f, 0, 9, easeOut) : 1} size={74}><span><span style={{ color: "#4be3a0" }}>صح</span> ولا <span style={{ color: RED }}>غلط</span>؟</span></Pill>
        <Pill k={ramp(f, 9, 19, backOut)} bg="white" color={BRAND.navy} size={62} pop>{CLAIMS[i].claim}</Pill>
      </Stack>
      <div dir="rtl" style={{ position: "absolute", top: 1330, left: 90, right: 90, fontFamily: headingFont, fontWeight: 800, display: "flex", justifyContent: "space-between" }}>
        {[true, false].map((ok) => (
          <div key={String(ok)} style={{ transform: `scale(${ramp(f, 14, 24, backOut) * (1 + 0.03 * Math.sin(f / 4 + (ok ? 0 : Math.PI)))})` }}>
            <Pill k={1} bg={ok ? GREEN : BRAND.red} size={84}>{ok ? "صح" : "غلط"}</Pill>
          </div>
        ))}
      </div>
      <Timer f={f} from={24} n={3} top={1310} />
    </>
  );
};

const Verdict: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const c = CLAIMS[i];
  return (
    <Stack>
      <div style={{ transform: `scale(${1 + 1.2 * (1 - ramp(f, 0, 6, easeOut))}) rotate(${-4 * ramp(f, 0, 6)}deg)` }}><Pill k={ramp(f, 0, 3)} bg={c.ok ? GREEN : BRAND.red} size={112}><Mark ok={c.ok} size={104} k={1} />{c.ok ? "صح" : "غلط"}</Pill></div>
      <Pill k={ramp(f, 16, 25, easeOut)} size={58}>{c.why}</Pill>
    </Stack>
  );
};
const Lesson: React.FC<{ i: number }> = ({ i }) => <Stack><Pill k={ramp(useCurrentFrame(), 2, 11, backOut)} bg="white" color={BRAND.navy} size={62} pop><Mark ok size={70} k={1} />{CLAIMS[i].fix}</Pill></Stack>;

export const SpotVerdict: React.FC = () => (
  <Film film="verdict">
    {CLAIMS.map((c, i) => (
      <Sequence key={c.id} from={i * VR} layout="none">
        <Clip film="verdict" id={c.id} from={0} n={96}><Claim i={i} /></Clip>
        <Clip film="verdict" id={`${c.id}_r`} from={96} n={60}><Verdict i={i} /></Clip>
        <Clip film="verdict" id={`${c.id}_ok`} from={156} n={i < 2 ? 48 : 120}><Sequence durationInFrames={48} layout="none"><Lesson i={i} /></Sequence></Clip>
      </Sequence>
    ))}
    <Sequence from={VR * 3} layout="none"><Ask first="جبت كام من ٣؟" /></Sequence>
  </Film>
);

// ---- 2: name the stage from a close-up ----
const STAGES = [
  { id: "foam", ask: "الرغوة دي بتعمل إيه؟", name: "تركيب الشباك", why: "بتسد الفراغ حوالين الحلق" },
  { id: "torch", ask: "والنار دي في أنهي مرحلة؟", name: "عزل السطح", why: "الرول بيلزق بالنار" },
  { id: "dabs", ask: "والعلامات دي على الحيطة؟", name: "المحارة", why: "بتظبط استواء الحيطة" },
];
export const SPOT_GUESS_FRAMES = 192 * 3 + 72;

const Riddle: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  return (
    <>
      <Stack>
        <Pill k={i ? ramp(f, 0, 9, easeOut) : 1} size={i ? 66 : 88}><span>خمّن <span style={{ color: RED }}>المرحلة</span></span><Badge size={i ? 88 : 108}>{AR[i + 1]}</Badge></Pill>
        <Pill k={ramp(f, 10, 20, backOut)} bg="white" color={BRAND.navy} size={60} pop>{STAGES[i].ask}</Pill>
      </Stack>
      <Timer f={f} from={24} n={3} top={1330} />
    </>
  );
};
const Answer: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  return (
    <Stack>
      <Pill k={ramp(f, 9, 18, backOut)} bg={GREEN} size={88} pop><Mark ok size={92} k={ramp(f, 14, 22, backOut)} />{STAGES[i].name}</Pill>
      <Pill k={ramp(f, 34, 43, easeOut)} size={58}>{STAGES[i].why}</Pill>
    </Stack>
  );
};
export const SpotGuess: React.FC = () => (
  <Film film="guess">
    {STAGES.map((s, i) => (
      <Sequence key={s.id} from={i * 192} durationInFrames={192} layout="none">
        <Clip film="guess" id={s.id} from={0} n={96}><Riddle i={i} /></Clip>
        <Clip film="guess" id={`${s.id}_r`} from={96}><Answer i={i} /></Clip>
      </Sequence>
    ))}
    <Clip film="guess" id="dabs_e" from={192 * 3}><Ask first="عرفت كام من ٣؟" /></Clip>
  </Film>
);

// ---- 3: put the steps in order ----
const LETTERS = ["أ", "ب", "ج", "د"];
const STEPS = [
  { id: "one", at: 1, name: "الشاسيه الحديد", why: "ده اللي شايل الكرسي" },
  { id: "two", at: 3, name: "اللوح", why: "بيقفل على الشاسيه" },
  { id: "three", at: 0, name: "السيراميك", why: "" },
  { id: "four", at: 2, name: "الكرسي", why: "" },
];
export const SPOT_ORDER_FRAMES = 48 + 168 + 72 * 4 + 108;

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Stack top={196}>
        <Pill k={1} size={88}><span>رتّب <span style={{ color: RED }}>الخطوات</span></span></Pill>
        <Pill k={ramp(f, 16, 26, backOut)} bg="white" color={BRAND.navy} size={54} pop>كرسي معلّق في ٤ مكعبات</Pill>
      </Stack>
      {LETTERS.map((l, i) => {
        const [x, y] = order.look[String(i) as "0"][0];
        return <div key={l} style={{ position: "absolute", left: x - 62, top: y - 62, transform: `scale(${ramp(f, 46 + i * 4, 56 + i * 4, backOut)})` }}><Badge size={124}>{l}</Badge></div>;
      })}
      <Timer f={f} from={66} n={6} top={1440} size={200} />
    </>
  );
};
const Step: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const s = STEPS[i];
  return (
    <Stack>
      <Pill k={ramp(f, 0, 8, easeOut)} size={76}><Badge size={104} bg={GREEN}>{AR[i + 1]}</Badge>{s.name}<Badge size={104}>{LETTERS[s.at]}</Badge></Pill>
      {s.why ? <Pill k={ramp(f, 20, 29, backOut)} bg="white" color={BRAND.navy} size={56} pop>{s.why}</Pill> : null}
    </Stack>
  );
};
const Done: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {[1, 2, 3, 4].map((n) => {
        const row = order.end[String(n) as "1"];
        const [x, y] = row[Math.min(f, row.length - 1)];
        return <div key={n} style={{ position: "absolute", left: x - 62, top: y + 10, transform: `scale(${ramp(f, 14 + n * 7, 24 + n * 7, backOut)})` }}><Badge size={124} bg={GREEN}>{AR[n]}</Badge></div>;
      })}
      <Sequence from={42} layout="none"><Ask first="رتبتها صح؟" /></Sequence>
    </>
  );
};
export const SpotOrder: React.FC = () => (
  <Film film="order">
    <Clip film="order" id="mix" from={0} n={48} />
    <Clip film="order" id="look" from={48} n={168} />
    <Sequence durationInFrames={216} layout="none"><Hook /></Sequence>
    {STEPS.map((s, i) => <Clip key={s.id} film="order" id={s.id} from={216 + i * 72} n={72}><Step i={i} /></Clip>)}
    <Clip film="order" id="end" from={504}><Done /></Clip>
  </Film>
);
