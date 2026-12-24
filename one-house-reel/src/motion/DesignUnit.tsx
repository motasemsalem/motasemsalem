import { Video } from "@remotion/media";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, easeInOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";

// «صمّم وحدتك»: the website's unit studio. The unit turns into another material on the beat, then the phone shows it on a real-size bathroom wall.
// Footage from scripts/film/design.py, which counts in the same beats.
const BEAT = 12;
const b = (n: number) => Math.round(n * BEAT);
const LOOKS = [{ at: 2, name: "زيتي كلاسيك", c: "#8fa27c" }, { at: 4.5, name: "كرارة وخشب", c: "#efece7" }, { at: 7, name: "كحلي ودهبي", c: "#0c2a58" }, { at: 9, name: "بلوط مضلّع", c: "#c79a63" }, { at: 11, name: "رخام أسود ودهبي", c: "#17181b" }];
const SIZED = 12.7, SIZES = [13.6, 14.6, 15.6], OPEN = 16.6, AR = 20.6, PLACED = 21.6, SCAN = 22.2, DROP = 24.4, SWAPS = [29, 30, 31], OUT = 31.8, FULL = 33, END = 33, LAST = 40;
export const DESIGN_FRAMES = b(LAST);

const Chip: React.FC<{ children: React.ReactNode; k: number; top: number; size?: number; red?: boolean }> = ({ children, k, top, size = 62, red }) => (
  <div dir="rtl" style={{ position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
    <span style={{ display: "inline-block", background: red ? BRAND.red : BRAND.navy, color: "white", borderRadius: 34, padding: "10px 46px 20px", fontSize: size, lineHeight: 1.4, opacity: Math.min(1, k * 1.5), transform: `translateY(${(1 - k) * 34}px) scale(${0.9 + 0.1 * k})` }}>{children}</span>
  </div>
);

const Finger: React.FC<{ x: number; y: number; k: number; tap: number }> = ({ x, y, k, tap }) => (
  <div style={{ position: "absolute", left: x - 60, top: y - 60, width: 120, height: 120, opacity: k }}>
    <div style={{ position: "absolute", inset: 0, borderRadius: 60, border: "6px solid white", opacity: tap > 0 && tap < 1 ? 1 - tap : 0, transform: `scale(${0.6 + tap * 1.3})` }} />
    <div style={{ position: "absolute", inset: 20, borderRadius: 60, background: "rgba(255,255,255,.92)", boxShadow: "0 8px 30px rgba(0,0,0,.35)", transform: `scale(${tap > 0 && tap < 0.4 ? 0.8 : 1})` }} />
  </div>
);

// ---------- choosing ----------
const Pick: React.FC = () => {
  const f = useCurrentFrame(), now = LOOKS.filter((l) => f >= b(l.at)).length - 1, sizes = f >= b(SIZED), l = LOOKS[now], title = 1 - ramp(f, b(2) - 5, b(2));
  const X = (i: number) => 540 + (2 - i) * 168, tray = ramp(f, 8, 20, backOut) * (1 - ramp(f, b(SIZED) - 4, b(SIZED) + 4)), Y = 1560;
  const from = Math.max(0, now), to = Math.min(4, now + 1), next = LOOKS[now + 1], slide = next ? ramp(f, b(next.at) - 9, b(next.at) - 2, easeInOut) : 0;
  const fx = now < 0 ? X(0) + (1 - ramp(f, 8, b(2) - 4, easeInOut)) * 260 : X(from) + (X(to) - X(from)) * slide, last = l ? (f - b(l.at) + 2) / 14 : 0;
  const n = SIZES.filter((s) => f >= b(s)).length, sk = n ? ramp(f, b(SIZES[n - 1]), b(SIZES[n - 1]) + 8, backOut) : 0, wide = [0, 640, 850, 850][n], open = ramp(f, b(OPEN), b(OPEN) + 8, backOut);
  return (
    <AbsoluteFill>
      <Video src={staticFile("reels/design/studio.mp4")} muted style={{ width: 1080, height: 1920 }} />
      <div dir="rtl" style={{ position: "absolute", top: 210, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, fontSize: 136, lineHeight: 1.25, color: "white", opacity: title }}>صمّم وحدتك</div>
      {l && !sizes ? <Chip key={l.name} k={ramp(f, b(l.at) + 2, b(l.at) + 10, backOut)} top={190} size={76}>{l.name}</Chip> : null}
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, bottom: 0, transform: `translateY(${(1 - tray) * 260}px)`, opacity: Math.min(1, tray) }}>
        <div style={{ position: "absolute", left: 90, right: 90, top: Y - 100, height: 200, borderRadius: 100, background: "rgba(255,255,255,.94)", boxShadow: "0 20px 60px rgba(0,0,0,.22)" }} />
        {LOOKS.map((q, i) => { const on = i === now ? ramp(f, b(q.at) - 2, b(q.at) + 6, backOut) : 0; return <div key={q.name} style={{ position: "absolute", left: X(i) - 62, top: Y - 62, width: 124, height: 124, borderRadius: 70, background: q.c, border: `${3 + on * 9}px solid ${on ? BRAND.red : "rgba(0,0,0,.14)"}`, transform: `scale(${0.86 + 0.16 * on})`, boxSizing: "border-box" }} />; })}
        <Finger x={fx} y={Y + 74} k={1} tap={last} />
      </div>
      {n ? <>
        {f < b(OPEN) ? <Chip k={sk} top={190} size={92}>{["", "٦٠ سم", "٨٠ سم", "١٠٠ سم"][n]}</Chip> : <Chip k={open} top={190} size={76}>وبتفتح قدامك</Chip>}
        {f < b(OPEN) ? <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }} stroke="white" strokeWidth={6} strokeLinecap="round">
          {(() => { const w = (wide / 2) * sk, y = 1420; return <><path d={`M${540 - w} ${y}H${540 + w}`} /><path d={`M${540 - w} ${y - 26}V${y + 26}M${540 + w} ${y - 26}V${y + 26}`} /></>; })()}
        </svg> : null}
      </> : null}
    </AbsoluteFill>
  );
};

// ---------- the phone ----------
const PW = 700, PH = 1380;
const Phone: React.FC = () => {
  const f = useCurrentFrame(), up = ramp(f, b(AR) + 2, b(PLACED) + 4, backOut), out = ramp(f, b(OUT), b(FULL), easeInOut), drift = Math.sin(f / 19) * 9 * (1 - out);
  const s = 1 + out * 1.05, w = PW * s, h = PH * s, x = 540 - w / 2 + drift, y = 270 + (1 - up) * 1900 - out * 720 + Math.cos(f / 23) * 7 * (1 - out), r = 84 * s * (1 - out * 0.3), bez = 20 * s;
  const placed = <Sequence from={b(PLACED)} layout="none"><Video src={staticFile("reels/design/placed.mp4")} muted style={{ width: 1080, height: 1920 }} /></Sequence>;
  const ui = 1 - ramp(f, b(OUT) - 4, b(OUT) + 4), press = (f - b(SCAN) + 4) / 14, scan = ramp(f, b(SCAN), b(SCAN) + 6) * (1 - ramp(f, b(DROP) - 3, b(DROP)));
  const sw = SWAPS.filter((q) => f >= b(q)).length, cs = ["#0c2a58", "#c79a63", "#8fa27c", "#efece7"], hit = ramp(f, b(DROP) + 5, b(DROP) + 12, backOut);
  if (f >= b(FULL)) return placed;
  return (
    <>
      <div style={{ position: "absolute", left: x - bez, top: y - bez, width: w + 2 * bez, height: h + 2 * bez, borderRadius: r + bez, background: "linear-gradient(135deg,#4a4e55,#15171a 30%,#0c0d0f 70%,#3b3f45)", boxShadow: "0 60px 140px rgba(0,0,0,.6), 0 0 0 3px #6d7279 inset" }} />
      <div style={{ position: "absolute", left: x, top: y, width: w, height: h, borderRadius: r, overflow: "hidden", background: "#0b0d10" }}>
        <div style={{ position: "absolute", left: -x, top: -y, width: 1080, height: 1920 }}>{placed}</div>
        <div style={{ position: "absolute", inset: 0, opacity: ui }}>
          <div style={{ position: "absolute", top: 26, left: w / 2 - 90, width: 180, height: 46, borderRadius: 30, background: "black" }} />
          {scan > 0 ? <div style={{ position: "absolute", left: 0, right: 0, top: `${20 + 60 * ((f % 20) / 20)}%`, height: 5, background: "#7fdcff", boxShadow: "0 0 40px 14px rgba(70,200,255,.55)", opacity: scan }} /> : null}
          {f < b(DROP) ? <div dir="rtl" style={{ position: "absolute", bottom: 64, left: 0, right: 0, textAlign: "center" }}><span style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 60, padding: "18px 46px 26px", fontFamily: headingFont, fontWeight: 800, fontSize: 48, transform: `scale(${press > 0 && press < 0.5 ? 0.93 : 1})` }}>شوفها في حمامك</span></div>
            : <div style={{ position: "absolute", bottom: 80, left: w / 2 - 230, width: 460, height: 124, borderRadius: 70, background: "rgba(255,255,255,.94)", display: "flex", justifyContent: "center", alignItems: "center", gap: 24, transform: `translateY(${(1 - hit) * 200}px)` }}>{cs.map((c, i) => <div key={c} style={{ width: 80, height: 80, borderRadius: 50, background: c, border: `${i === sw ? 9 : 2}px solid ${i === sw ? BRAND.red : "rgba(0,0,0,.15)"}`, boxSizing: "border-box", transform: `scale(${i === sw ? 1.12 : 1})` }} />)}</div>}
        </div>
      </div>
      {f < b(DROP) && ui > 0 ? <Finger x={560 + drift} y={y + PH - 74} k={ramp(f, b(PLACED), b(PLACED) + 5) * (1 - ramp(f, b(SCAN) + 6, b(SCAN) + 12))} tap={press} /> : null}
    </>
  );
};

export const DesignUnit: React.FC<{ fx: boolean; voice: boolean }> = ({ fx, voice }) => {
  const f = useCurrentFrame(), e = f - b(END);
  return (
    <AbsoluteFill style={{ background: "#0b0d10", overflow: "hidden" }}>
      {f < b(AR) ? <Pick /> : null}
      {f >= b(AR) ? <>
        {f < b(FULL) ? <AbsoluteFill style={{ filter: `blur(${5 * ramp(f, b(AR) + 2, b(PLACED) + 4)}px) brightness(${1 - 0.32 * ramp(f, b(AR) + 2, b(PLACED) + 4)})`, transform: "scale(1.02)" }}><Sequence from={b(AR)} layout="none"><Video src={staticFile("reels/design/empty.mp4")} muted style={{ width: 1080, height: 1920 }} /></Sequence></AbsoluteFill> : null}
        <Phone />
      </> : null}
      {e >= 0 ? <>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,16,34,.86) 0%, rgba(6,16,34,.55) 26%, rgba(6,16,34,0) 42%, rgba(6,16,34,0) 66%, rgba(6,16,34,.8) 100%)", opacity: ramp(e, 0, 10) }} />
        <div dir="rtl" style={{ position: "absolute", top: 190, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, color: "white" }}>
          <div style={{ fontSize: 118, lineHeight: 1.3, opacity: ramp(e, 0, 5), transform: `scale(${1.3 - 0.3 * ramp(e, 0, 9, backOut)})` }}>صمّمها بنفسك</div>
          <div style={{ fontSize: 82, lineHeight: 1.4, opacity: ramp(e, b(1), b(1) + 5), transform: `translateY(${(1 - ramp(e, b(1), b(1) + 9, easeOut)) * 40}px)` }}>وشوفها على حيطتك</div>
        </div>
        <div style={{ position: "absolute", top: 1470, left: 0, right: 0, textAlign: "center", opacity: ramp(e, b(2), b(2) + 5), transform: `translateY(${(1 - ramp(e, b(2), b(2) + 10, backOut)) * 70}px)` }}>
          <span style={{ display: "inline-block", background: "white", borderRadius: 40, padding: "22px 40px 14px" }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 150 }} /></span>
          <div dir="ltr" style={{ marginTop: 22, color: "white", fontFamily: headingFont, fontWeight: 700, fontSize: 42 }}>onehouse-eg.web.app/studio/unit</div>
        </div>
      </> : null}
      {voice ? <Audio src={staticFile("music/design/voice.mp3")} /> : null}
      {fx ? <Audio src={staticFile("music/design/fx.mp3")} /> : null}
    </AbsoluteFill>
  );
};
