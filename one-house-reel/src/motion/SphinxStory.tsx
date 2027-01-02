import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { backOut, easeInOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";

// «أبو الهول مناخيره اتكسرت إزاي؟»: a tall tale shot at Giza (scripts/film/sphinx.py), then the real unit studio, then the punchline. Voice, effects and score from scripts/film/sphinx_sound.py. 24 fps.
const AT = { buy: 65, bang: 142, hit: 192, sad: 228, mg: 298, fit: 472, near: 527, cta: 589 };
export const SPHINX_FRAMES = 690;
const r3 = (p: string) => staticFile(`reels/sphinx/${p}`);

// ---------- words over the story ----------
const Say: React.FC<{ lines: string[]; at?: number[]; top?: number; size?: number; red?: number }> = ({ lines, at = [], top = 250, size = 92, red = -1 }) => {
  const f = useCurrentFrame();
  return (
    <div dir="rtl" style={{ position: "absolute", top, left: 40, right: 40, textAlign: "center", fontFamily: headingFont, fontWeight: 900, fontSize: size, lineHeight: 1.36 }}>
      {lines.map((t, i) => { const k = ramp(f, at[i] ?? 0, (at[i] ?? 0) + 7, backOut); return (
        <div key={t} style={{ opacity: Math.min(1, k * 2), transform: `scale(${0.7 + 0.3 * k})`, color: i === red ? "#ffd33d" : "white", WebkitTextStroke: "16px rgba(10,16,30,.92)", paintOrder: "stroke fill" } as React.CSSProperties}>{t}</div>); })}
    </div>
  );
};

const Shot: React.FC<{ id: string }> = ({ id }) => <Video src={r3(`${id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />;

const Bang: React.FC = () => {
  const f = useCurrentFrame() - (AT.hit - AT.bang), k = ramp(f, 0, 5, backOut), out = ramp(f, 24, 30), flash = f >= 0 && f < 4 ? 0.85 - f * 0.22 : 0;
  return (
    <AbsoluteFill>
      <Shot id="bang" />
      {f < 0 ? <Say lines={["وأول ما فتح", "بابها..."]} at={[3, 30]} /> : null}
      {f >= 0 && out < 1 ? <div dir="rtl" style={{ position: "absolute", top: 210, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, fontSize: 250, color: BRAND.red, WebkitTextStroke: "30px white", paintOrder: "stroke fill", opacity: 1 - out, transform: `rotate(${-8 + Math.sin(f * 2.4) * 3 * Math.exp(-f / 7)}deg) scale(${1.9 - 0.9 * k})` } as React.CSSProperties}>طاااخ!</div> : null}
      {flash > 0 ? <AbsoluteFill style={{ background: "white", opacity: flash }} /> : null}
    </AbsoluteFill>
  );
};

// ---------- the studio ----------
const U = 2.18, PW = 390 * U, PH = 720 * U, PX = (1080 - PW) / 2, PY = 610;
const Head: React.FC<{ a: string; b: string; at: number; bt: number; out?: number }> = ({ a, b, at, bt, out = 999 }) => {
  const f = useCurrentFrame(), k = ramp(f, at, at + 8, backOut), q = ramp(f, bt, bt + 8, backOut), o = ramp(f, out - 4, out);
  return f < at || o >= 1 ? null : (
    <div dir="rtl" style={{ position: "absolute", top: 215, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 900, lineHeight: 1.3, opacity: 1 - o, transform: `translateY(${-40 * o}px)` }}>
      <div style={{ fontSize: a.length > 12 ? 84 : 96, whiteSpace: "nowrap", color: BRAND.navy, opacity: Math.min(1, k * 2), transform: `translateX(${(1 - k) * 160}px)` }}>{a}</div>
      <div style={{ fontSize: b.length > 13 ? 92 : 118, whiteSpace: "nowrap", color: BRAND.red, opacity: Math.min(1, q * 2), transform: `scale(${0.6 + 0.4 * q}) rotate(${-2 * q}deg)` }}>{b}</div>
    </div>
  );
};

// box: where the finger lands, in the screen's own points
const TAPS: { at: number; id: string; x: number; y: number }[] = [
  { at: 66, id: "w80", x: 192, y: 474 }, { at: 90, id: "front", x: 103, y: 544 }, { at: 102, id: "wood", x: 106, y: 530 }, { at: 110, id: "black", x: 285, y: 535 }, { at: 119, id: "gold", x: 285, y: 440 }, { at: 142, id: "doors", x: 50, y: 92 }];
const PAGES: { at: number; id: string }[] = [{ at: 0, id: "size" }, { at: 66, id: "w80" }, { at: 80, id: "front0" }, { at: 90, id: "front" }, { at: 95, id: "color0" }, { at: 102, id: "wood" }, { at: 110, id: "black" }, { at: 115, id: "metal0" }, { at: 119, id: "gold" }, { at: 128, id: "solo" }, { at: 142, id: "doors" }];
const Studio: React.FC = () => {
  const f = useCurrentFrame(), up = ramp(f, 46, 57, backOut), i = PAGES.filter((p) => f >= p.at).length - 1, fade = ramp(f, PAGES[i].at, PAGES[i].at + 3);
  const mi = TAPS.findIndex((t) => f < t.at + 2), m = TAPS[mi < 0 ? TAPS.length - 1 : mi], p = TAPS[Math.max(0, (mi < 0 ? TAPS.length : mi) - 1)], go = p === m ? ramp(f, 54, m.at - 2, easeInOut) : ramp(f, Math.max(p.at + 2, m.at - 12), m.at - 1, easeInOut);
  const x = (p === m ? 330 : p.x) + (m.x - (p === m ? 330 : p.x)) * go, y = (p === m ? 640 : p.y) + (m.y - (p === m ? 640 : p.y)) * go, tap = (f - m.at) / 9, seen = ramp(f, 54, 58) * (1 - ramp(f, 148, 153));
  const into = ramp(f, 160, 174, easeInOut), s = (0.94 + 0.06 * up) * (1 + 1.6 * into), bump = 1 + 0.02 * TAPS.reduce((a, t) => a + (f >= t.at ? Math.exp(-(f - t.at) / 3) : 0), 0);
  return f < 46 ? null : (
    <div style={{ position: "absolute", left: PX, top: PY + (1 - up) * 1400, width: PW, height: PH, transform: `scale(${s * bump})`, transformOrigin: `${200 * U}px ${190 * U}px` }}>
      <div style={{ position: "absolute", inset: -20, borderRadius: 92, background: "linear-gradient(135deg,#5a5f67,#17191d 30%,#0c0d0f 70%,#454a51)", boxShadow: "0 50px 120px rgba(6,36,72,.35)" }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: 74, overflow: "hidden", background: "white" }}>
        {i > 0 && fade < 1 ? <Img src={r3(`ui/${PAGES[i - 1].id}.jpg`)} style={{ position: "absolute", width: PW, height: PH }} /> : null}
        <Img src={r3(`ui/${PAGES[i].id}.jpg`)} style={{ position: "absolute", width: PW, height: PH, opacity: i ? fade : 1 }} />
      </div>
      {TAPS.map((t) => { const k = (f - t.at) / 9; return k > 0 && k < 1 ? <div key={t.id} style={{ position: "absolute", left: t.x * U - 85, top: t.y * U - 85, width: 170, height: 170, boxSizing: "border-box", borderRadius: 90, border: `9px solid ${BRAND.red}`, opacity: 1 - k, transform: `scale(${0.5 + k * 1.1})` }} /> : null; })}
      <div style={{ position: "absolute", left: x * U - 85, top: y * U - 85, width: 170, height: 170, opacity: seen }}>
        <div style={{ position: "absolute", inset: 42, borderRadius: 60, background: "rgba(225,7,26,.9)", border: "7px solid white", boxSizing: "border-box", boxShadow: "0 12px 34px rgba(0,0,0,.45)", transform: `scale(${1 - 0.25 * Math.sin(Math.PI * Math.min(1, Math.max(0, (tap + 0.25) * 1.6)))})` }} />
      </div>
    </div>
  );
};

const Chat: React.FC = () => {
  const f = useCurrentFrame(), c = ramp(f, 2, 12, backOut), m = ramp(f, 13, 21, backOut), a = ramp(f, 29, 36, backOut), out = ramp(f, 44, 52, easeInOut);
  return out >= 1 ? null : (
    <div style={{ position: "absolute", left: 90, right: 90, top: 660, height: 800, borderRadius: 64, background: "white", boxShadow: "0 40px 110px rgba(6,36,72,.20)", transform: `translateY(${(1 - c) * 900 - out * 400}px) scale(${1 - out * 0.1})`, opacity: 1 - out, fontFamily: headingFont }}>
      <div dir="rtl" style={{ display: "flex", alignItems: "center", gap: 26, padding: "34px 44px", borderBottom: "3px solid #eef1f5" }}>
        <div style={{ width: 120, height: 120, borderRadius: 60, border: "3px solid #e4e8ee", display: "flex", alignItems: "center", justifyContent: "center" }}><Img src={staticFile("brand/logo-color.png")} style={{ width: 96 }} /></div>
        <div><div style={{ fontSize: 50, fontWeight: 800, color: BRAND.navy, lineHeight: 1.3 }}>ون هاوس</div><div style={{ fontSize: 34, fontWeight: 500, color: "#7b8797" }}>استوديو الوحدات</div></div>
      </div>
      <div style={{ position: "absolute", left: 34, right: 34, top: 250, display: "flex", alignItems: "flex-end", gap: 18, opacity: Math.min(1, m * 2), transform: `scale(${0.6 + 0.4 * m})`, transformOrigin: "0% 100%" }}>
        <div style={{ width: 170, height: 170, flex: "none", borderRadius: 90, overflow: "hidden", position: "relative", background: "#9fc0ea", border: "6px solid white", boxShadow: "0 8px 26px rgba(6,36,72,.25)" }}><Img src={r3("still.png")} style={{ position: "absolute", width: 330, left: -86, top: -188 }} /></div>
        <div dir="rtl" style={{ background: "#e9edf3", color: BRAND.navy, borderRadius: "44px 44px 44px 10px", padding: "30px 36px 36px", fontSize: 50, fontWeight: 700, whiteSpace: "nowrap" }}>عاوز وحدة على مقاسي</div>
      </div>
      <div style={{ position: "absolute", left: 44, right: 44, top: 520, display: "flex", justifyContent: "flex-end", opacity: Math.min(1, a * 2), transform: `scale(${0.6 + 0.4 * a})`, transformOrigin: "100% 100%" }}>
        <div dir="rtl" style={{ background: BRAND.navy, color: "white", borderRadius: "44px 44px 10px 44px", padding: "30px 46px 38px", fontSize: 58, fontWeight: 800 }}>صمّمها بنفسك!</div>
      </div>
    </div>
  );
};

const Motion: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 30%, #ffffff, #e6ebf2)" }}>
      <Chat />
      <Studio />
      <Head a="لو كان دخل" b="استوديو ون هاوس" at={4} bt={27} out={53} />
      <Head a="كان كتب" b="مقاس حمامه" at={53} bt={58} out={88} />
      <Head a="واختار" b="الشكل واللون" at={87} bt={94} out={122} />
      <Head a="وشاف الوحدة قدامه" b="قبل ما تتعمل" at={122} bt={150} out={164} />
      {f < 9 ? <div style={{ position: "absolute", top: -200, bottom: -200, left: -400, width: 1900, background: BRAND.red, transform: `translateX(${ramp(f, 0, 9, easeInOut) * 2100}px) skewX(-12deg)` }} /> : null}
    </AbsoluteFill>
  );
};

const Wipe: React.FC<{ at: number }> = ({ at }) => {  // the red sheet that arrives just before the studio
  const f = useCurrentFrame();
  return f < at - 7 || f >= at ? null : <div style={{ position: "absolute", top: -200, bottom: -200, left: -400, width: 1900, background: BRAND.red, transform: `translateX(${(ramp(f, at - 7, at, easeInOut) - 1) * 2100}px) skewX(-12deg)` }} />;
};

// ---------- the invitation ----------
const Cta: React.FC = () => {
  const f = useCurrentFrame() + 4, l = ramp(f, 0, 9, backOut), t = ramp(f, 3, 12, backOut), b = ramp(f, 14, 23, backOut), s = ramp(f, 6, 20, backOut), c = ramp(f, 30, 44, easeInOut), press = Math.exp(-Math.abs(f - 47) / 2.2), ring = (f - 47) / 14;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 30%, #ffffff, #e3e9f1)", fontFamily: headingFont }}>
      <Img src={r3("still.png")} style={{ position: "absolute", width: 1000, left: 50, top: 590 + (1 - s) * 1400 + Math.sin(f / 15) * 6, transform: `rotate(${Math.sin(f / 21) * 0.8}deg)` }} />
      <div style={{ position: "absolute", top: 215, left: 0, right: 0, textAlign: "center", transform: `scale(${l})` }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 190 }} /></div>
      <div dir="rtl" style={{ position: "absolute", top: 440, left: 0, right: 0, textAlign: "center", fontWeight: 900, lineHeight: 1.3, transform: `scale(${0.6 + 0.4 * t})`, opacity: Math.min(1, t * 2) }}>
        <div style={{ fontSize: 138, color: BRAND.red }}>صمّم وحدتك</div><div style={{ fontSize: 96, color: BRAND.navy }}>دلوقتي</div>
      </div>
      <div style={{ position: "absolute", top: 800, left: 0, right: 0, textAlign: "center", opacity: Math.min(1, b * 2), transform: `scale(${(0.6 + 0.4 * b) * (1 - 0.06 * press)})` }}>
        <span style={{ display: "inline-block", position: "relative", background: BRAND.navy, color: "white", borderRadius: 70, padding: "28px 52px 32px", fontSize: 47, fontWeight: 700, direction: "ltr", boxShadow: "0 24px 60px rgba(6,36,72,.35)" }}>onehouse-eg.web.app/studio/unit
          <span style={{ position: "absolute", inset: 0, borderRadius: 70, border: `8px solid ${BRAND.red}`, opacity: ring > 0 && ring < 1 ? 1 - ring : 0, transform: `scale(${1 + ring * 0.12}, ${1 + ring * 0.5})` }} /></span>
      </div>
      <svg width={120} height={120} viewBox="0 0 24 24" style={{ position: "absolute", left: 1000 - 220 * c, top: 1250 - 375 * c, opacity: ramp(f, 24, 28), transform: `scale(${1 - 0.18 * press})`, filter: "drop-shadow(0 8px 14px rgba(0,0,0,.35))" }}><path d="M4 2 L20 12 L12.5 13.4 L9 20.5 Z" fill={BRAND.red} stroke="white" strokeWidth={1.4} strokeLinejoin="round" /></svg>
    </AbsoluteFill>
  );
};

export const SphinxStory: React.FC<{ score: boolean }> = ({ score }) => (
  <AbsoluteFill style={{ background: "#c9a06a" }}>
    <Sequence durationInFrames={AT.buy}><Shot id="hook" /><Say lines={["تعرف أبو الهول", "مناخيره اتكسرت", "إزاي؟"]} at={[2, 22, 44]} top={230} size={112} red={2} /></Sequence>
    <Sequence from={AT.buy} durationInFrames={AT.bang - AT.buy}><Shot id="buy" /><Say lines={["اشترى وحدة حمام جاهزة", "مش على مقاسه!"]} at={[2, 50]} red={1} size={74} top={230} /></Sequence>
    <Sequence from={AT.bang} durationInFrames={AT.sad - AT.bang}><Bang /></Sequence>
    <Sequence from={AT.sad} durationInFrames={AT.mg - AT.sad}><Shot id="sad" /><Say lines={["ومن يومها", "وهو قاعد ساكت."]} at={[4, 29]} top={215} /></Sequence>
    <Sequence from={AT.mg} durationInFrames={AT.fit - AT.mg}><Motion /></Sequence>
    <Sequence from={AT.fit} durationInFrames={AT.near - AT.fit}><Shot id="fit" /><Say lines={["واتعملت له", "على مقاسه بالظبط"]} at={[2, 20]} top={135} size={84} red={1} /></Sequence>
    <Sequence from={AT.near} durationInFrames={AT.cta - AT.near}><Shot id="near" /><Say lines={["إنت بقى مش لازم", "تخسر مناخيرك!"]} at={[3, 32]} top={195} red={1} /></Sequence>
    <Wipe at={AT.mg} />
    <Sequence from={AT.cta}><Cta /></Sequence>
    <Audio src={staticFile("music/sphinx/voice.mp3")} /><Audio src={staticFile("music/sphinx/foley.mp3")} />{score ? <Audio src={staticFile("music/sphinx/score.mp3")} /> : null}
  </AbsoluteFill>
);
