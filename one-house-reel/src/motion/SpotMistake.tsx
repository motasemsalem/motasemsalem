import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, clamp, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import kitchen from "./kitchen-track.json";
import pour from "./pour-track.json";
import power from "./power-track.json";
import { Logo } from "./ReelParts";

// «اكتشف الغلط»: three games. Shots and the marks' positions come from scripts/film/{kitchen,power,pourcheck}.py, sound from scripts/film/spot_sound.py. 24 fps, a beat every 12 frames.
export const GREEN = "#1fbf75";
export const RED = "#ff3b46";
export const AR = "٠١٢٣٤٥٦٧٨٩";
type XY = readonly number[];

export const Shot: React.FC<{ film: string; id: string }> = ({ film, id }) => {
  const f = useCurrentFrame();
  return <Video src={staticFile(`reels/spot-${film}/${id}.mp4`)} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.05 - 0.05 * ramp(f, 0, 8, easeOut)})` }} />;
};

export const Mark: React.FC<{ ok: boolean; size: number; k: number }> = ({ ok, size, k }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ transform: `scale(${k})`, flex: "none" }}>
    <circle cx="50" cy="50" r="48" fill={ok ? GREEN : BRAND.red} />
    <path d={ok ? "M28 52 L44 68 L73 34" : "M33 33 L67 67 M67 33 L33 67"} stroke="white" strokeWidth="11" strokeLinecap="round" strokeLinejoin="round" fill="none" />
  </svg>
);

// A pencil ring drawn by hand round the mistake; it lets go as the thing is put right.
export const Ring: React.FC<{ at: XY; rx: number; ry: number; f: number; from: number; off: number }> = ({ at, rx, ry, f, from, off }) => {
  const k = ramp(f, from, from + 9, easeInOut);
  const pts = Array.from({ length: 73 }, (_, i) => {
    const a = -2.2 + (i / 72) * Math.PI * 2.16;
    const w = 1 + 0.035 * Math.sin(a * 2 + 1) + (i / 72) * 0.07;
    return `${at[0] + Math.cos(a) * rx * w},${at[1] + Math.sin(a) * ry * w}`;
  });
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: 1 - ramp(f, off, off + 6) }}>
      <polyline points={pts.join(" ")} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} fill="none" stroke={RED} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" opacity={k > 0 ? 1 : 0} />
    </svg>
  );
};

export const Timer: React.FC<{ f: number; from: number; n: number; top: number; left?: number; size?: number }> = ({ f, from, n, top, left = 540, size = 190 }) => {
  const t = interpolate(f, [from, from + n * 24], [0, n], clamp);
  const on = ramp(f, from - 7, from, backOut) * (1 - ramp(f, from + n * 24 - 3, from + n * 24 + 3));
  const pulse = 1 - (t % 1);
  return (
    <div style={{ position: "absolute", left: left - size / 2, top, width: size, height: size, transform: `scale(${on * (1 + 0.06 * pulse ** 4)})` }}>
      <svg width={size} height={size} viewBox="0 0 190 190">
        <circle cx="95" cy="95" r="92" fill={BRAND.navy} />
        <circle cx="95" cy="95" r="78" fill="none" stroke="white" strokeOpacity={0.2} strokeWidth={12} />
        <circle cx="95" cy="95" r="78" fill="none" stroke={BRAND.red} strokeWidth={12} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={t / n} transform="rotate(-90 95 95)" />
      </svg>
      <div style={{ position: "absolute", inset: 0, textAlign: "center", lineHeight: `${size * 0.96}px`, color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: size / 2 }}>{AR[Math.max(1, n - Math.floor(t))]}</div>
    </div>
  );
};

export const Pill: React.FC<{ children: React.ReactNode; k: number; bg?: string; color?: string; size?: number; pop?: boolean }> = ({ children, k, bg = BRAND.navy, color = "white", size = 60, pop }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 22, background: bg, color, borderRadius: 34, padding: `${size * 0.22}px ${size * 0.62}px ${size * 0.36}px`, fontSize: size, lineHeight: 1.4, whiteSpace: "nowrap", opacity: Math.min(1, k * 1.4), transform: pop ? `scale(${0.7 + 0.3 * k})` : `translateY(${(1 - k) * -50}px)` }}>{children}</div>
);
export const Stack: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 225 }) => (
  <div dir="rtl" style={{ position: "absolute", top, left: 40, right: 40, display: "flex", flexDirection: "column", alignItems: "center", gap: 16, fontFamily: headingFont, fontWeight: 800 }}>{children}</div>
);

type Fix = { id: string; wrong: string; right: string; rx: number; ry: number; ring?: number };
const Reveal: React.FC<{ r: Fix; rows: XY[]; fixed: number; n?: string }> = ({ r, rows, fixed, n }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Ring at={rows[Math.min(f, rows.length - 1)]} rx={r.rx} ry={r.ry} f={f} from={r.ring ?? 7} off={fixed - 12} />
      <Stack>
        <Pill k={ramp(f, 0, 9, easeOut)}>
          {n ? <span style={{ width: 88, height: 88, borderRadius: 26, background: BRAND.red, fontSize: 60, lineHeight: "84px", textAlign: "center", flex: "none", marginRight: -14 }}>{n}</span> : <Mark ok={false} size={64} k={1} />}
          {r.wrong}
        </Pill>
        <Pill k={ramp(f, fixed, fixed + 9, backOut)} bg="white" color={BRAND.navy} size={52} pop><Mark ok size={60} k={1} />{r.right}</Pill>
      </Stack>
    </AbsoluteFill>
  );
};

export const Ask: React.FC<{ first: string }> = ({ first }) => {
  const f = useCurrentFrame();
  return (
    <Stack top={222}>
      <Pill k={ramp(f, 2, 12, easeOut)} size={88}>{first}</Pill>
      <Pill k={ramp(f, 20, 30, backOut)} bg={BRAND.red} size={66} pop>اكتبها في كومنت</Pill>
    </Stack>
  );
};

export const Sound: React.FC<{ film: string }> = ({ film }) => (
  <>
    <Audio src={staticFile(`music/spot-${film}/voice.mp3`)} />
    <Audio src={staticFile(`music/spot-${film}/score.mp3`)} volume={0.95} />
    <Audio src={staticFile(`music/spot-${film}/foley.mp3`)} volume={1.5} />
  </>
);

// ---- 1: the kitchen, three levels ----
const LEVELS: (Fix & { level: string; name: string; color: string })[] = [
  { id: "easy", level: "١", name: "سهل", color: GREEN, wrong: "التلاجة لازقة في البوتاجاز", right: "سيب بينهم وحدة", rx: 150, ry: 330 },
  { id: "middle", level: "٢", name: "متوسط", color: "#f59a1b", wrong: "الشباك بيخبط في الحنفية", right: "شباك جرّار يحلّها", rx: 170, ry: 190, ring: 14 },
  { id: "hard", level: "٣", name: "صعب", color: BRAND.red, wrong: "درج الركن بيخبط في جاره", right: "سيب فاصل في الركن", rx: 170, ry: 150, ring: 11 },
];
const K0 = 72;
const LV = 192;
export const SPOT_KITCHEN_FRAMES = K0 + LV * 3 + 84;

const Search: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const l = LEVELS[i];
  const k = ramp(f, 0, 9, easeOut);
  return (
    <>
      <Stack>
        <Pill k={k} size={62}>
          مستوى {l.level}
          <span style={{ background: l.color, borderRadius: 22, padding: "2px 30px 12px", marginLeft: -14, transform: `scale(${ramp(f, 5, 14, backOut)})` }}>{l.name}</span>
        </Pill>
        <Pill k={ramp(f, 9, 18, easeOut)} bg="white" color={BRAND.navy} size={58}>فين الغلط؟</Pill>
      </Stack>
      <Timer f={f} from={24} n={3} top={1330} />
    </>
  );
};

export const SpotKitchen: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      <Sequence durationInFrames={K0} layout="none"><AbsoluteFill><Shot film="kitchen" id="hook" /></AbsoluteFill></Sequence>
      {f < K0 ? (
        <Stack>
          <Pill k={1} size={96}><span>اكتشف <span style={{ color: RED }}>الغلط</span></span></Pill>
          <Pill k={ramp(f, 14, 24, backOut)} bg="white" color={BRAND.navy} size={58} pop>٣ مستويات في مطبخ واحد</Pill>
        </Stack>
      ) : null}
      {LEVELS.map((l, i) => (
        <Sequence key={l.id} from={K0 + i * LV} durationInFrames={LV} layout="none">
          <Sequence durationInFrames={96} layout="none"><AbsoluteFill><Shot film="kitchen" id={l.id} /></AbsoluteFill><Search i={i} /></Sequence>
          <Sequence from={96} durationInFrames={96} layout="none">
            <AbsoluteFill><Shot film="kitchen" id={`${l.id}_r`} /></AbsoluteFill>
            <Reveal r={l} rows={kitchen[`${l.id}_r` as keyof typeof kitchen]} fixed={66} />
          </Sequence>
        </Sequence>
      ))}
      <Sequence from={K0 + LV * 3} layout="none"><AbsoluteFill><Shot film="kitchen" id="last" /></AbsoluteFill><Ask first="وصلت لمستوى كام؟" /></Sequence>
      <Logo />
      <Sound film="kitchen" />
    </AbsoluteFill>
  );
};

// ---- 2: electricity, which of the two is wrong ----
const ROUNDS = [
  { id: "line", wrongTop: true, wrong: "المواسير ماشية مايلة", right: "الصح: رأسي وأفقي بس", at: 84 },
  { id: "box", wrongTop: false, wrong: "علبة الكهربا مدفونة", right: "سيب لها غطا ظاهر", at: 72 },
  { id: "earth", wrongTop: true, wrong: "اللي ناقص: سلك الأرضي", right: "الأصفر في أخضر = أمان", at: 48 },
];
const RD = 204;
const SEEK = 96;
export const SPOT_POWER_FRAMES = RD * 3 + 72;
const P1 = 350;
const PH = 710;

const Pair: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const r = ROUNDS[i];
  const told = ramp(f, 72, 80, backOut);
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {[0, 1].map((n) => {
        const bad = (n === 0) === r.wrongTop;
        const inn = ramp(f, 0, 9, easeOut);
        return (
          <div key={n} style={{ position: "absolute", left: 0, top: P1 + n * (PH + 14), width: 1080, height: PH, overflow: "hidden", transform: `translateX(${(1 - inn) * (n ? 300 : -300)}px)` }}>
            <Video src={staticFile(`reels/spot-power/${r.id}${bad ? "w" : "r"}.mp4`)} muted style={{ position: "absolute", top: (PH - 790) / 2, width: 1080, height: 790 }} />
            <div style={{ position: "absolute", inset: 0, boxShadow: `inset 0 0 0 ${14 * Math.min(1, told)}px ${bad ? RED : GREEN}`, background: bad ? "transparent" : `rgba(10,30,60,${0.12 * Math.min(1, told)})` }} />
            <div style={{ position: "absolute", right: 34, top: 34, width: 112, height: 112, borderRadius: 30, background: BRAND.navy, color: "white", fontFamily: headingFont, fontWeight: 800, fontSize: 72, lineHeight: "106px", textAlign: "center" }}>{AR[n + 1]}</div>
            <div style={{ position: "absolute", left: 36, bottom: 36 }}><Mark ok={!bad} size={150} k={told} /></div>
          </div>
        );
      })}
      <Stack top={196}><Pill k={1} bg="transparent" size={78}><span>{i === 0 ? "اكتشف" : "أنهي فيهم"} <span style={{ color: RED }}>الغلط</span>{i === 0 ? ": ١ ولا ٢؟" : "؟"}</span></Pill></Stack>
      <Timer f={f} from={0} n={3} top={P1 + PH + 7 - 95} />
    </AbsoluteFill>
  );
};

// The buried run, seen through the plaster once the nail has found it.
const Ghost: React.FC = () => {
  const f = useCurrentFrame();
  const [a, b, c] = power.line_show[Math.min(f, power.line_show.length - 1)];
  const k = ramp(f, 72, 82, easeInOut);
  return (
    <>
    <Ring at={b} rx={92} ry={92} f={f} from={58} off={76} />
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <defs><clipPath id="g"><rect x={0} y={0} width={1080} height={1920 * k} /></clipPath></defs>
      <polyline clipPath="url(#g)" points={[a, b, c].map((p) => p.join(",")).join(" ")} fill="none" stroke="#ee7f16" strokeWidth={22} strokeDasharray="34 22" strokeLinecap="round" />
      <path d="M8 -62 L-26 8 L-2 8 L-12 62 L30 -14 L4 -14 Z" fill="#ffd21f" stroke={BRAND.navy} strokeWidth={6} strokeLinejoin="round" transform={`translate(${b[0] + 92} ${b[1] - 76}) scale(${1.5 * ramp(f, 66, 72, backOut)})`} />
    </svg>
    </>
  );
};

export const SpotPower: React.FC = () => (
  <AbsoluteFill style={{ background: BRAND.navy }}>
    {ROUNDS.map((r, i) => (
      <Sequence key={r.id} from={i * RD} durationInFrames={RD} layout="none">
        <Sequence durationInFrames={SEEK} layout="none"><Pair i={i} /></Sequence>
        <Sequence from={SEEK} layout="none">
          <AbsoluteFill><Shot film="power" id={`${r.id}_show`} /></AbsoluteFill>
          {r.id === "line" ? <Ghost /> : null}
          <PowerText i={i} />
        </Sequence>
      </Sequence>
    ))}
    <Sequence from={RD * 3} layout="none"><AbsoluteFill><Shot film="power" id="last" /></AbsoluteFill><Ask first="جبت كام من ٣؟" /></Sequence>
    <Logo />
    <Sound film="power" />
  </AbsoluteFill>
);

const PowerText: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const r = ROUNDS[i];
  return (
    <>
      <Stack>
        <Pill k={ramp(f, 0, 9, easeOut)} size={58}>{i < 2 ? <Mark ok={false} size={64} k={1} /> : null}{r.wrong}</Pill>
        {i === 0 ? <Pill k={ramp(f, 40, 48, easeOut) * (1 - ramp(f, 82, 85))} bg={BRAND.red} size={50}>{f < 64 ? "والمحارة خبّت مكانها" : "والمسمار جه في السلك!"}</Pill> : null}
      </Stack>
      <Stack top={368}><Pill k={ramp(f, r.at, r.at + 9, backOut)} bg="white" color={BRAND.navy} size={54} pop><Mark ok size={60} k={1} />{r.right}</Pill></Stack>
    </>
  );
};

// ---- 3: the slab, eight seconds before the concrete ----
const SITE: Fix[] = [
  { id: "prop", wrong: "القايم واقف على طوب", right: "لوح خشب ثابت تحته", rx: 190, ry: 170 },
  { id: "gap", wrong: "فتحة في جنب الشدّة", right: "تتقفل قبل الصب", rx: 120, ry: 290 },
  { id: "junk", wrong: "زبالة وسط الحديد", right: "الشدّة تنضف الأول", rx: 400, ry: 330 },
  { id: "steel", wrong: "الحديد لازق في الخشب", right: "بسكوت يرفعه عن الخشب", rx: 300, ry: 200 },
];
const WALK = 192;
export const SPOT_SITE_FRAMES = WALK + 72 * 4 + 108;

const Walk: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Stack>
        <Pill k={1} size={78}><span>الحق <span style={{ color: RED }}>قبل الصب!</span></span></Pill>
        <Pill k={ramp(f, 22, 32, backOut)} bg="white" color={BRAND.navy} size={56} pop>فيه ٤ غلطات في ٨ ثواني</Pill>
      </Stack>
      <Timer f={f} from={0} n={8} top={1420} size={210} />
    </>
  );
};

export const SpotSite: React.FC = () => (
  <AbsoluteFill style={{ background: BRAND.navy }}>
    <Sequence durationInFrames={WALK} layout="none"><AbsoluteFill><Shot film="site" id="walk" /></AbsoluteFill><Walk /></Sequence>
    {SITE.map((r, i) => (
      <Sequence key={r.id} from={WALK + i * 72} durationInFrames={72} layout="none">
        <AbsoluteFill><Shot film="site" id={r.id} /></AbsoluteFill>
        <Reveal r={r} rows={pour[r.id as keyof typeof pour]} fixed={42} n={AR[i + 1]} />
      </Sequence>
    ))}
    <Sequence from={WALK + 72 * 4} layout="none">
      <AbsoluteFill><Shot film="site" id="pour" /></AbsoluteFill>
      <Ask first="لقيت كام من ٤؟" />
    </Sequence>
    <Logo />
    <Sound film="site" />
  </AbsoluteFill>
);
