import { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";
import { BRAND, bodyFont, headingFont } from "../theme";
import media from "./photos.json";

// The "engineer's eye" family of feed posts (1080x1350), see social/BRAND.md.
// spec: photo with callouts and a title block · measure: photo framed by dimension lines on paper
// report: an inspection report with red ticks and a stamp · bignum: one huge outlined number over a photo
// cutout: a big word filled with the photo on navy.
// A "|" in a title is a line break; words in `accent` turn red.

export type ELook = "spec" | "measure" | "report" | "bignum" | "cutout";
export type Callout = { readonly x: number; readonly y: number; readonly label: string; readonly side?: "left" | "right" };
export type EPost = {
  readonly look: ELook;
  readonly photo: string;
  readonly pos?: string;
  readonly kicker: string;
  readonly title: string;
  readonly accent?: string;
  readonly sub?: string;
  readonly callouts?: readonly Callout[]; // spec: x, y in % of the photo
  readonly points?: readonly string[]; // report
  readonly dims?: readonly [string, string]; // measure: top and side values
  readonly num?: string; // bignum
  readonly unit?: string; // bignum: what the number counts
  readonly word?: string; // cutout
  readonly line: string; // who we are, in the title block
};

export const EPOST_W = 1080;
export const EPOST_H = 1350;

const MEDIA: Record<string, { file: string }> = media;
const GRADE = "contrast(1.08) saturate(1.04)";
const photoUrl = (name: string) => {
  const m = MEDIA[name];
  if (!m) throw new Error(`No photo "${name}" in photos.json`);
  return staticFile(m.file);
};

const Photo: React.FC<{ readonly name: string; readonly pos?: string; readonly style?: React.CSSProperties }> = ({ name, pos = "50% 50%", style }) => (
  <Img src={photoUrl(name)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, filter: GRADE, display: "block", ...style }} />
);

const Title: React.FC<{ readonly text: string; readonly accent?: string; readonly size: number; readonly color: string }> = ({ text, accent, size, color }) => {
  const red = new Set(accent?.split(" "));
  return (
    <div style={{ fontFamily: headingFont, fontWeight: 900, fontSize: size, lineHeight: 1.18, color }}>
      {text.split("|").map((l) => (
        <div key={l}>
          {l.split(" ").map((w, i) => (
            <span key={i} style={{ color: red.has(w) ? BRAND.red : undefined }}>
              {i ? " " : ""}
              {w}
            </span>
          ))}
        </div>
      ))}
    </div>
  );
};

const Kicker: React.FC<{ readonly text: string; readonly color: string }> = ({ text, color }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 14, fontFamily: bodyFont, fontWeight: 600, fontSize: 28, color, letterSpacing: 1 }}>
    <div style={{ width: 44, height: 3, background: BRAND.red }} />
    {text}
  </div>
);

// A faint engineering grid.
const Grid: React.FC<{ readonly color: string; readonly step?: number; readonly style?: React.CSSProperties }> = ({ color, step = 54, style }) => (
  <div
    style={{
      position: "absolute",
      inset: 0,
      backgroundImage: `linear-gradient(${color} 1px, transparent 1px), linear-gradient(90deg, ${color} 1px, transparent 1px)`,
      backgroundSize: `${step}px ${step}px`,
      ...style,
    }}
  />
);

// Corner crop marks around a box.
const Crops: React.FC<{ readonly box: { left: number; top: number; width: number; height: number }; readonly color: string }> = ({ box, color }) => {
  const L = 34;
  const g = 14;
  const s = { position: "absolute" as const, background: color };
  const { left, top, width, height } = box;
  return (
    <>
      {[
        [left - g - L, top, L, 2],
        [left, top - g - L, 2, L],
        [left + width + g, top, L, 2],
        [left + width - 2, top - g - L, 2, L],
        [left - g - L, top + height - 2, L, 2],
        [left, top + height + g, 2, L],
        [left + width + g, top + height - 2, L, 2],
        [left + width - 2, top + height + g, 2, L],
      ].map(([x, y, w, h], i) => (
        <div key={i} style={{ ...s, left: x, top: y, width: w, height: h }} />
      ))}
    </>
  );
};

// A drawing's title block: logo, who we are, and the call to action as the red cell.
const TitleBlock: React.FC<{ readonly line: string; readonly dark: boolean }> = ({ line, dark }) => {
  const ink = dark ? "rgba(255,255,255,0.9)" : BRAND.navy;
  const rule = dark ? "rgba(95,168,255,0.45)" : "rgba(6,36,72,0.3)";
  return (
    <div dir="rtl" style={{ position: "absolute", left: 56, right: 56, bottom: 52, height: 112, display: "flex", border: `2px solid ${rule}`, background: dark ? "rgba(2,13,28,0.55)" : "rgba(255,255,255,0.6)" }}>
      <div style={{ display: "flex", alignItems: "center", padding: "0 26px", borderLeft: `2px solid ${rule}` }}>
        <Img src={staticFile(dark ? "brand/logo-white.png" : "brand/logo-color.png")} style={{ width: 138 }} />
      </div>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "center", padding: "0 24px", fontFamily: bodyFont, fontWeight: 600, fontSize: 25, lineHeight: 1.35, color: ink }}>
        {line.split("|").map((l) => (
          <div key={l}>{l}</div>
        ))}
      </div>
      <div style={{ display: "flex", alignItems: "center", padding: "0 34px", background: BRAND.red, fontFamily: headingFont, fontWeight: 800, fontSize: 30, color: "white", whiteSpace: "nowrap" }}>احجز معاينتك المجانية</div>
    </div>
  );
};

// spec: the photo as an annotated drawing.
const Spec: React.FC<{ readonly post: EPost }> = ({ post }) => {
  const H = 900;
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: EPOST_W, height: H, overflow: "hidden" }}>
        <Photo name={post.photo} pos={post.pos} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(2,13,28,0.25) 0%, rgba(2,13,28,0) 30%, rgba(2,13,28,0.15) 75%, rgba(6,36,72,1) 100%)" }} />
        <Grid color="rgba(95,168,255,0.12)" />
        {(post.callouts ?? []).map((c) => {
          const x = (c.x / 100) * EPOST_W;
          const y = (c.y / 100) * H;
          const left = (c.side ?? (c.x > 50 ? "left" : "right")) === "left";
          const len = 120;
          return (
            <div key={c.label}>
              <div style={{ position: "absolute", left: x - 17, top: y - 17, width: 34, height: 34, borderRadius: 99, border: "3px solid white", boxShadow: "0 0 0 6px rgba(224,7,26,0.35)" }}>
                <div style={{ position: "absolute", inset: 8, borderRadius: 99, background: BRAND.red }} />
              </div>
              <div style={{ position: "absolute", top: y - 1, left: left ? x - 17 - len : x + 17, width: len, height: 2, background: "white" }} />
              <div
                dir="rtl"
                style={{
                  position: "absolute",
                  top: y - 28,
                  ...(left ? { right: EPOST_W - (x - 17 - len) } : { left: x + 17 + len }),
                  padding: "10px 20px",
                  background: "rgba(2,13,28,0.86)",
                  border: `2px solid ${BRAND.blueprint}`,
                  fontFamily: headingFont,
                  fontWeight: 700,
                  fontSize: 28,
                  color: "white",
                  whiteSpace: "nowrap",
                }}
              >
                {c.label}
              </div>
            </div>
          );
        })}
      </div>
      <div dir="rtl" style={{ position: "absolute", top: 70, right: 60 }}>
        <div style={{ padding: "10px 22px", background: BRAND.red, fontFamily: headingFont, fontWeight: 800, fontSize: 28, color: "white" }}>{post.kicker}</div>
      </div>
      <div dir="rtl" style={{ position: "absolute", left: 60, right: 60, top: H - 60 }}>
        <Title text={post.title} accent={post.accent} size={post.title.length > 26 ? 66 : 78} color="white" />
        {post.sub ? <div style={{ marginTop: 16, fontFamily: bodyFont, fontWeight: 600, fontSize: 30, lineHeight: 1.45, color: BRAND.steel, textWrap: "balance" }}>{post.sub}</div> : null}
      </div>
      <TitleBlock line={post.line} dark />
    </AbsoluteFill>
  );
};

// An arrowed dimension line.
const Dim: React.FC<{ readonly vertical?: boolean; readonly length: number; readonly label: string; readonly style: React.CSSProperties; readonly color: string }> = ({ vertical, length, label, style, color }) => {
  const head = (rot: number) => <div style={{ width: 0, height: 0, borderTop: "9px solid transparent", borderBottom: "9px solid transparent", borderLeft: `16px solid ${color}`, transform: `rotate(${rot}deg)` }} />;
  return (
    <div style={{ position: "absolute", display: "flex", flexDirection: vertical ? "column" : "row", alignItems: "center", width: vertical ? 40 : length, height: vertical ? length : 40, ...style }}>
      {head(vertical ? -90 : 180)}
      <div style={{ flex: 1, background: color, [vertical ? "width" : "height"]: 2 }} />
      {head(vertical ? 90 : 0)}
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: "50%",
          transform: `translate(-50%, -50%)${vertical ? " rotate(-90deg)" : ""}`,
          padding: "2px 16px",
          background: BRAND.paper,
          fontFamily: headingFont,
          fontWeight: 700,
          fontSize: 28,
          color,
          whiteSpace: "nowrap",
          direction: "ltr",
        }}
      >
        {label}
      </div>
    </div>
  );
};

// measure: the photo on paper, framed by dimension lines.
const Measure: React.FC<{ readonly post: EPost }> = ({ post }) => {
  const box = { left: 110, top: 430, width: 800, height: 560 };
  const [top, side] = post.dims ?? ["", ""];
  return (
    <AbsoluteFill style={{ background: BRAND.paper }}>
      <Grid color="rgba(6,36,72,0.06)" step={45} />
      <div dir="rtl" style={{ position: "absolute", left: 60, right: 60, top: 76 }}>
        <Kicker text={post.kicker} color={BRAND.dim} />
        <div style={{ marginTop: 18 }}>
          <Title text={post.title} accent={post.accent} size={post.title.length > 24 ? 64 : 76} color={BRAND.navy} />
        </div>
      </div>
      <div style={{ position: "absolute", ...box, overflow: "hidden", boxShadow: "0 30px 60px rgba(6,36,72,0.25)" }}>
        <Photo name={post.photo} pos={post.pos} />
      </div>
      <Crops box={box} color={BRAND.navy} />
      {top ? <Dim length={box.width} label={top} color={BRAND.navy} style={{ left: box.left, top: box.top - 74 }} /> : null}
      {side ? <Dim vertical length={box.height} label={side} color={BRAND.navy} style={{ left: box.left + box.width + 34, top: box.top }} /> : null}
      {post.sub ? (
        <div dir="rtl" style={{ position: "absolute", left: 110, right: 110, top: box.top + box.height + 70, fontFamily: bodyFont, fontWeight: 600, fontSize: 30, lineHeight: 1.45, color: BRAND.ink, textWrap: "balance" }}>
          {post.sub}
        </div>
      ) : null}
      <TitleBlock line={post.line} dark={false} />
    </AbsoluteFill>
  );
};

// report: an inspection report with red ticks and a stamp.
const Report: React.FC<{ readonly post: EPost }> = ({ post }) => {
  const points = post.points ?? [];
  return (
    <AbsoluteFill style={{ background: "#e9edf2" }}>
      <div dir="rtl" style={{ position: "absolute", left: 50, right: 50, top: 50, bottom: 190, background: "white", boxShadow: "0 24px 50px rgba(6,36,72,0.18)" }}>
        <Grid color="rgba(6,36,72,0.045)" step={40} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 92, background: BRAND.navy, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 40px" }}>
          <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 32, color: "white" }}>تقرير معاينة</div>
          <div style={{ fontFamily: headingFont, fontWeight: 600, fontSize: 24, color: BRAND.steel, direction: "ltr" }}>ONE HOUSE · {post.kicker}</div>
        </div>
        <div style={{ position: "absolute", left: 40, top: 128, width: 300, height: 300, overflow: "hidden", border: `8px solid white`, boxShadow: "0 10px 24px rgba(6,36,72,0.25)", transform: "rotate(-3deg)" }}>
          <Photo name={post.photo} pos={post.pos} />
        </div>
        <div style={{ position: "absolute", right: 40, left: 380, top: 136 }}>
          <Title text={post.title} accent={post.accent} size={post.title.length > 22 ? 56 : 66} color={BRAND.navy} />
        </div>
        <div style={{ position: "absolute", right: 40, left: 40, top: 470 }}>
          {points.map((p, i) => (
            <div key={p} style={{ display: "flex", alignItems: "center", gap: 24, padding: "15px 0", borderBottom: "2px dashed rgba(6,36,72,0.18)" }}>
              <div style={{ width: 48, height: 48, flex: "none", border: `3px solid ${BRAND.navy}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: headingFont, fontWeight: 900, fontSize: 40, color: BRAND.red, lineHeight: 1 }}>✓</div>
              <div style={{ flex: 1, fontFamily: bodyFont, fontWeight: 600, fontSize: 32, color: BRAND.ink }}>{p}</div>
              <div style={{ fontFamily: headingFont, fontWeight: 600, fontSize: 22, color: BRAND.dim, direction: "ltr" }}>{String(i + 1).padStart(2, "0")}</div>
            </div>
          ))}
        </div>
        <div
          style={{
            position: "absolute",
            left: 44,
            bottom: 22,
            width: 176,
            height: 176,
            borderRadius: 999,
            border: `6px solid ${BRAND.red}`,
            color: BRAND.red,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            transform: "rotate(-14deg)",
            opacity: 0.88,
            fontFamily: headingFont,
          }}
        >
          <div style={{ position: "absolute", inset: 10, borderRadius: 999, border: `2px solid ${BRAND.red}` }} />
          <div style={{ fontWeight: 900, fontSize: 29 }}>تمت</div>
          <div style={{ fontWeight: 900, fontSize: 29 }}>المراجعة</div>
          <div style={{ fontWeight: 600, fontSize: 18, direction: "ltr", marginTop: 4 }}>ONE HOUSE</div>
        </div>
        {post.sub ? <div style={{ position: "absolute", right: 40, left: 320, bottom: 56, fontFamily: bodyFont, fontWeight: 600, fontSize: 28, lineHeight: 1.45, color: BRAND.dim, textWrap: "balance" }}>{post.sub}</div> : null}
      </div>
      <TitleBlock line={post.line} dark={false} />
    </AbsoluteFill>
  );
};

// bignum: one fact, one huge number.
const BigNum: React.FC<{ readonly post: EPost }> = ({ post }) => (
  <AbsoluteFill style={{ background: BRAND.deep }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 480, height: 1350, overflow: "hidden" }}>
      <Photo name={post.photo} pos={post.pos} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(270deg, rgba(2,13,28,1) 0%, rgba(2,13,28,0.2) 45%, rgba(2,13,28,0.1) 100%)" }} />
    </div>
    <Grid color="rgba(95,168,255,0.08)" style={{ left: 480 }} />
    <div
      style={{
        position: "absolute",
        right: 40,
        top: 70,
        fontFamily: headingFont,
        fontWeight: 900,
        fontSize: 560,
        lineHeight: 1,
        color: "transparent",
        WebkitTextStroke: `6px ${BRAND.red}`,
        direction: "ltr",
        letterSpacing: -20,
      }}
    >
      {post.num}
    </div>
    {post.unit ? <div dir="rtl" style={{ position: "absolute", right: 64, top: 590, fontFamily: headingFont, fontWeight: 800, fontSize: 54, color: "white", padding: "6px 26px", background: BRAND.red }}>{post.unit}</div> : null}
    <div dir="rtl" style={{ position: "absolute", right: 60, width: 500, top: 720 }}>
      <Kicker text={post.kicker} color={BRAND.steel} />
      <div style={{ marginTop: 18 }}>
        <Title text={post.title} accent={post.accent} size={post.title.length > 24 ? 58 : 68} color="white" />
      </div>
      {post.sub ? <div style={{ marginTop: 18, fontFamily: bodyFont, fontWeight: 600, fontSize: 29, lineHeight: 1.45, color: BRAND.steel, textWrap: "balance" }}>{post.sub}</div> : null}
    </div>
    <TitleBlock line={post.line} dark />
  </AbsoluteFill>
);

// cutout: a big word filled with the photo.
// The word is set at 420px and scaled down until it fits 960px wide, whatever its letters.
const WORD = 420;
const Cutout: React.FC<{ readonly post: EPost }> = ({ post }) => {
  const ref = useRef<HTMLSpanElement>(null);
  const [size, setSize] = useState<number | null>(null);
  const [handle] = useState(() => delayRender("Fitting the cutout word"));
  useLayoutEffect(() => {
    document.fonts.ready.then(() => {
      const w = ref.current?.getBoundingClientRect().width ?? 960;
      setSize(Math.min(WORD, Math.floor((WORD * 960) / w)));
      continueRender(handle);
    });
  }, [handle]);
  return (
  <AbsoluteFill style={{ background: BRAND.navy }}>
    <span ref={ref} style={{ position: "absolute", visibility: "hidden", whiteSpace: "nowrap", fontFamily: headingFont, fontWeight: 900, fontSize: WORD }}>
      {post.word}
    </span>
    {/* A CSS background isn't waited for, so the same photo as an <Img> holds the render until it has loaded. */}
    <Img src={photoUrl(post.photo)} style={{ position: "absolute", width: 1, height: 1, opacity: 0 }} />
    <Grid color="rgba(95,168,255,0.1)" />
    <div dir="rtl" style={{ position: "absolute", right: 60, left: 60, top: 80 }}>
      <Kicker text={post.kicker} color={BRAND.steel} />
    </div>
    <div
      dir="rtl"
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: 130,
        height: 540,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: headingFont,
        fontWeight: 900,
        fontSize: size ?? WORD,
        whiteSpace: "nowrap",
        lineHeight: 1.25,
        backgroundImage: `url(${photoUrl(post.photo)})`,
        backgroundSize: "cover",
        backgroundPosition: post.pos ?? "50% 50%",
        WebkitBackgroundClip: "text",
        backgroundClip: "text",
        color: "transparent",
        filter: "contrast(1.1) saturate(1.1) drop-shadow(0 20px 40px rgba(0,0,0,0.35))",
      }}
    >
      {post.word}
    </div>
    <div style={{ position: "absolute", left: 160, right: 160, top: 700, height: 2, background: BRAND.blueprint, opacity: 0.6 }} />
    <div dir="rtl" style={{ position: "absolute", right: 60, left: 60, top: 750, textAlign: "center" }}>
      <Title text={post.title} accent={post.accent} size={post.title.length > 26 ? 60 : 72} color="white" />
      {post.sub ? <div style={{ marginTop: 20, fontFamily: bodyFont, fontWeight: 600, fontSize: 30, lineHeight: 1.45, color: BRAND.steel, textWrap: "balance" }}>{post.sub}</div> : null}
    </div>
    <TitleBlock line={post.line} dark />
  </AbsoluteFill>
  );
};

export const EditorialPost: React.FC<{ readonly post: EPost }> = ({ post }) =>
  post.look === "spec" ? <Spec post={post} /> : post.look === "measure" ? <Measure post={post} /> : post.look === "report" ? <Report post={post} /> : post.look === "bignum" ? <BigNum post={post} /> : <Cutout post={post} />;

// One sample per look, to review the family.
export const ESAMPLES: Record<string, EPost> = {
  spec: {
    look: "spec",
    photo: "wires-wall",
    pos: "50% 45%",
    kicker: "جوه الحيطة",
    title: "اللي ورا المحارة|هو اللي بيعيش معاك",
    accent: "بيعيش",
    sub: "كل خط كهربا وسباكة بيتراجع قبل ما يتقفل عليه",
    callouts: [
      { x: 30, y: 38, label: "مواسير بقطر مظبوط" },
      { x: 70, y: 58, label: "خط مستقل للتكييف" },
    ],
    line: "تشطيبات|وتجديد",
  },
  measure: {
    look: "measure",
    photo: "herringbone",
    kicker: "الأرضيات",
    title: "الأرضية الحلوة|بتبدأ من الميزان",
    accent: "الميزان",
    sub: "نقيس الميول ونظبط المستوى قبل أول بلاطة",
    dims: ["4.20 m", "3.60 m"],
    line: "تشطيبات|وتجديد",
  },
  report: {
    look: "report",
    photo: "bare-room",
    kicker: "قبل الاستلام",
    title: "٥ حاجات تتأكد منها|قبل ما تستلم شقتك",
    accent: "تستلم",
    points: ["ميول الحمامات والبلكونات", "استلام الشبابيك والأبواب", "عزل الحمامات قبل البلاط", "مسارات الكهربا والسباكة", "استقامة الحيطان والزوايا"],
    line: "تشطيبات|وتجديد",
  },
  bignum: {
    look: "bignum",
    photo: "s-slab-pour",
    pos: "60% 50%",
    num: "28",
    unit: "يوم",
    kicker: "الخرسانة",
    title: "الصبّة مش بتخلص|يوم الصب",
    accent: "يوم الصب",
    sub: "المعالجة بالمية بتكمّل قوة الخرسانة… ومن غيرها السقف بيتشرخ",
    line: "مقاولات|وإنشاءات",
  },
  cutout: {
    look: "cutout",
    photo: "villa-dusk",
    pos: "50% 55%",
    word: "حلمك",
    kicker: "ون هاوس",
    title: "اتبنى صح|من أول طوبة",
    accent: "صح",
    sub: "مقاولات وتشطيبات بعين المهندس، من الأساس لآخر لمبة",
    line: "مقاولات|وتشطيبات",
  },
};

// The feed posts in this family, in publishing order (rendered to renders/editorial-posts/<id>.png).
export const EPOSTS: Record<string, EPost> = {
  "ed-cover": {
    look: "bignum",
    photo: "s-tying",
    pos: "50% 50%",
    num: "2.5",
    unit: "سم",
    kicker: "حديد التسليح",
    title: "الحديد محتاج|غطا خرسانة",
    accent: "غطا",
    sub: "بسكوت تحت الحديد يسيب مسافة، فالخرسانة تقفل عليه والرطوبة ماتوصلوش",
    line: "مقاولات|وإنشاءات",
  },
  "ed-lighting": {
    look: "spec",
    photo: "tv-wall",
    pos: "50% 50%",
    kicker: "الإضاءة",
    title: "مكان كل لمبة|بيتحدد قبل الجبس",
    accent: "قبل",
    sub: "رسمة إضاءة لكل أوضة، وبعدها السلك بيتمد على مكانها بالظبط",
    callouts: [
      { x: 32, y: 22, label: "سبوت على مسافات متساوية" },
      { x: 46, y: 40, label: "إضاءة مخفية ورا الشاشة" },
    ],
    line: "تشطيبات|وتجديد",
  },
  "ed-masonry": {
    look: "report",
    photo: "s-frame",
    kicker: "المباني",
    title: "الطوب كمان ليه|أصول",
    accent: "أصول",
    points: ["الطوب يتبلّ بالمية قبل الرص", "العراميس مليانة مونة", "الميزان على كل صف", "شبك عند لقاء الحيطة بالعمود", "عتب خرسانة فوق كل فتحة"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-doors": {
    look: "measure",
    photo: "double-door",
    kicker: "الأبواب",
    title: "الباب بيتقاس|بعد المحارة",
    accent: "بعد",
    sub: "الفتحة بتضيق بسُمك المحارة، فالمقاس بيتاخد على الحيطة وهي جاهزة",
    dims: ["0.90 m", "2.20 m"],
    line: "تشطيبات|وتجديد",
  },
  "ed-frame": {
    look: "cutout",
    photo: "s-columns-inside",
    pos: "50% 50%",
    word: "هيكل",
    kicker: "مقاولات",
    title: "البيت كله واقف|على الهيكل",
    accent: "الهيكل",
    sub: "أعمدة وكمرات وأسقف بالرسومات، ومهندس بيراجع كل صبّة",
    line: "مقاولات|وإنشاءات",
  },
  "ed-paint": {
    look: "bignum",
    photo: "swatches",
    pos: "50% 50%",
    num: "3",
    unit: "مراحل",
    kicker: "الدهانات",
    title: "اللون بيثبت|بالتحضير",
    accent: "بالتحضير",
    sub: "معجون وصنفرة، بعدها برايمر، وبعدين وشّين لون… عشان اللون يثبت ومايتقشرش",
    line: "تشطيبات|وتجديد",
  },
  "ed-formwork": {
    look: "spec",
    photo: "s-formwork",
    pos: "50% 50%",
    kicker: "الشدّة",
    title: "الخرسانة بتاخد|شكل الشدّة",
    accent: "الشدّة",
    sub: "لو الشدّة مايلة أو بتسرّب، العمود أو السقف هيطلع مايل… فبتتراجع قبل الصب",
    callouts: [
      { x: 30, y: 35, label: "مستوى بالميزان" },
      { x: 70, y: 62, label: "قوائم مترابطة" },
    ],
    line: "مقاولات|وإنشاءات",
  },
  "ed-one-engineer": {
    look: "bignum",
    photo: "s-engineer-site",
    pos: "50% 50%",
    num: "1",
    unit: "مهندس",
    kicker: "تشطيب الشقة",
    title: "مسؤول عن|شقتك كلها",
    accent: "مسؤول",
    sub: "من الطوب للمفتاح، بيمشّي كل الصنايعية بالترتيب والصور بتوصلك مرحلة بمرحلة",
    line: "تشطيبات|وتجديد",
  },
  "ed-curing": {
    look: "bignum",
    photo: "s-pour",
    pos: "50% 50%",
    num: "7",
    unit: "أيام",
    kicker: "معالجة الخرسانة",
    title: "الصبّة ماخلصتش|يوم الصب",
    accent: "ماخلصتش",
    sub: "رش مية على السقف كذا مرة في اليوم، عشان الخرسانة تشدّ على مهلها وماتشرّخش",
    line: "مقاولات|وإنشاءات",
  },
  "ed-tiles": {
    look: "report",
    photo: "porcelain",
    kicker: "البورسلين",
    title: "البلاطة اللي بترنّ|هتتكسر",
    accent: "بترنّ",
    points: ["الأرض متسوّاة قبل التركيب", "مونة مالية ضهر البلاطة كله", "فواصل متساوية بالصليبة", "ميول ناحية الصفاية في الحمام", "خبطة على كل بلاطة قبل الاستلام"],
    line: "تشطيبات|وتجديد",
  },
  "ed-drawings": {
    look: "cutout",
    photo: "s-engineer-site",
    pos: "50% 50%",
    word: "الرسومات",
    kicker: "قبل أول طوبة",
    title: "الموقع بيمشي|على الورق",
    accent: "الورق",
    sub: "إنشائي ومعماري وكهربا وصحي، والمهندس بيطابق الشغل عليهم كل يوم",
    line: "مقاولات|وإنشاءات",
  },
  "ed-windows": {
    look: "spec",
    photo: "big-windows",
    pos: "50% 50%",
    kicker: "الشبابيك",
    title: "المطرة بتدخل|من حوالين الشباك",
    accent: "حوالين",
    sub: "الحلق بيتثبّت على الحيطة جاهزة، والفواصل بتتقفل بسيليكون من برّه",
    callouts: [
      { x: 19, y: 26, label: "سيليكون حوالين الحلق" },
      { x: 24, y: 61, label: "عتبة مايلة لبرّه" },
    ],
    line: "تشطيبات|وتجديد",
  },
  "ed-screeds": {
    look: "report",
    photo: "bare-room",
    kicker: "المحارة",
    title: "الحيطة المستوية|بتبدأ بالبؤج",
    accent: "بالبؤج",
    points: ["بؤج على الحيطة بالميزان", "أوتار بين البؤج", "المحارة تتملي بين الأوتار", "قدة طويلة على كل حيطة", "زوايا قايمة في الأركان"],
    line: "تشطيبات|وتجديد",
  },
  "ed-cubes": {
    look: "bignum",
    photo: "s-chute",
    pos: "50% 50%",
    num: "28",
    unit: "يوم",
    kicker: "مكعبات الخرسانة",
    title: "الخرسانة بتتختبر|مش بتتصدّق",
    accent: "بتتختبر",
    sub: "عيّنات من كل صبّة بتتكسر في المعمل، وبتقولك الخرسانة وصلت للقوة المطلوبة ولا لأ",
    line: "مقاولات|وإنشاءات",
  },
  "ed-counter": {
    look: "measure",
    photo: "kitchen",
    kicker: "المطبخ",
    title: "الرخامة على|مقاس اللي هيقف",
    accent: "مقاس",
    sub: "ارتفاع الرخامة وعمقها بيتحددوا قبل التنفيذ، على طول صاحبة المطبخ مش على المتاح",
    dims: ["0.60 m", "0.90 m"],
    line: "تشطيبات|وتجديد",
  },
  "ed-crack": {
    look: "spec",
    photo: "s-frame",
    pos: "50% 50%",
    kicker: "الشروخ",
    title: "مش كل شرخ|زي التاني",
    accent: "شرخ",
    sub: "الشعري في المحارة غالباً تشطيب، والمايل أو الواسع في العمود أو الكمرة محتاج مهندس",
    callouts: [],
    line: "مقاولات|وإنشاءات",
  },
  "ed-parquet": {
    look: "bignum",
    photo: "wood",
    pos: "50% 50%",
    num: "1",
    unit: "سم",
    kicker: "الباركيه",
    title: "الباركيه محتاج|مسافة يتنفّس فيها",
    accent: "يتنفّس",
    sub: "فاصل حوالي سنتي عند الحيطة، والوزرة بتغطّيه… عشان الخشب لما يتمدد مايتنفخش",
    line: "تشطيبات|وتجديد",
  },
  "ed-roof": {
    look: "report",
    photo: "s-slab-aerial",
    kicker: "السطح",
    title: "السطح اللي بيشرّب|بيبوّظ الدور اللي تحته",
    accent: "بيشرّب",
    points: ["ميول ناحية الصرف", "طبقة عزل مستمرة من غير وصلات مفتوحة", "العزل طالع على الدروة", "تجربة مية قبل البلاط", "بلاط يحمي العزل"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-hatch": {
    look: "spec",
    photo: "marble-bath",
    pos: "50% 50%",
    kicker: "سقف الحمام",
    title: "فتحة صيانة|بدل التكسير",
    accent: "صيانة",
    sub: "الجبس اللي بيقفل على السخان والمواسير ليه فتحة صغيرة، تفتحها وتصلّح من غير ما تكسر",
    callouts: [
      { x: 38, y: 24, label: "فتحة صيانة في السقف" },
      { x: 30, y: 58, label: "لوح أخضر للرطوبة" },
    ],
    line: "تشطيبات|وتجديد",
  },
  "ed-nodrill": {
    look: "cutout",
    photo: "s-column",
    pos: "50% 50%",
    word: "ممنوع",
    kicker: "العمود والكمرة",
    title: "ماسورة في العمود؟|ممنوع",
    accent: "ممنوع",
    sub: "مسارات المواسير والكهربا بتتحدد قبل الصب، عشان محدش يخرم في حاجة شايلة البيت",
    line: "مقاولات|وإنشاءات",
  },
  "ed-contract": {
    look: "report",
    photo: "sign-keys",
    pos: "70% 50%",
    kicker: "عقد التشطيب",
    title: "قبل ما تمضي|اتأكد إن ده مكتوب",
    accent: "مكتوب",
    points: ["كل خامة بالماركة والموديل", "الرسومات معتمدة قبل التنفيذ", "مدة كل مرحلة وميعاد تسليمها", "اسم المهندس المسؤول عن شقتك", "استلام كل مرحلة بمحضر"],
    line: "تشطيبات|وتجديد",
  },
  "ed-lintel": {
    look: "spec",
    photo: "s-columns-inside",
    pos: "20% 50%",
    kicker: "فوق الشبابيك والأبواب",
    title: "الشرخ المايل|فوق الشباك",
    accent: "المايل",
    sub: "كل فتحة في الحيطة محتاجة عتب خرسانة فوقها يشيل الطوب، ويدخل في الحيطة من الناحيتين",
    callouts: [
      { x: 34, y: 44, label: "هنا مكان العتب", side: "right" },
    ],
    line: "مقاولات|وإنشاءات",
  },
  "ed-handover": {
    look: "report",
    photo: "luxe-apartment",
    pos: "50% 60%",
    kicker: "استلام الشقة",
    title: "بتستلم من المطوّر؟|افحص الأول",
    accent: "افحص",
    points: ["الشبابيك بتقفل محكم", "المية والصرف شغالين في كل نقطة", "ميول الحمامات والبلكونة", "مفيش شروخ في الحيطان والسقف", "مقاسات الفتحات زي الرسومات"],
    line: "تشطيبات|وتجديد",
  },
  "ed-damp": {
    look: "cutout",
    photo: "s-foundation",
    pos: "50% 50%",
    word: "عزل",
    kicker: "الأساسات",
    title: "الرطوبة اللي طالعة من تحت|علاجها قبل الردم",
    accent: "قبل الردم",
    sub: "الأساسات والرقاب بتتعزل قبل ما يتردم عليها، لأن بعد الردم محدش هيوصلها",
    line: "مقاولات|وإنشاءات",
  },
  "ed-batch": {
    look: "spec",
    photo: "tiler",
    pos: "40% 50%",
    kicker: "السيراميك والبورسلين",
    title: "البلاط من شحنتين|بلونين",
    accent: "بلونين",
    sub: "كل الكمية بتتطلب من نفس التشغيلة، ورقمها بيتراجع على كل كرتونة قبل التركيب",
    callouts: [
      { x: 42, y: 70, label: "نفس رقم التشغيلة" },
    ],
    line: "تشطيبات|وتجديد",
  },
  "ed-shoring": {
    look: "report",
    photo: "s-excavation",
    pos: "30% 60%",
    kicker: "الحفر",
    title: "بتحفر جنب عمارة؟|جارك في أمانتك",
    accent: "جارك",
    points: ["صور لحالة مبنى الجار قبل الحفر", "سند لجوانب الحفر", "الحفر على مراحل جنب أساساته", "نزح المية أول بأول لو ظهرت", "متابعة يومية لأي شرخ عنده"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-schedule": {
    look: "cutout",
    photo: "hoses-plan",
    pos: "50% 50%",
    word: "جدول",
    kicker: "مواعيد التشطيب",
    title: "الميعاد بيتكتب|مش بيتقال",
    accent: "بيتكتب",
    sub: "جدول بكل مرحلة وميعاد تسليمها، وبتستلم كل مرحلة بنفسك قبل اللي بعدها",
    line: "تشطيبات|وتجديد",
  },
  "ed-quote": {
    look: "report",
    photo: "bare-room",
    pos: "50% 50%",
    kicker: "عرض التشطيب",
    title: "عرض في سطر؟|اطلب المقايسة",
    accent: "المقايسة",
    points: ["كل بند لوحده بكميته", "الخامة بالماركة والموديل", "المصنعية منفصلة عن الخامات", "اللي مش داخل في العرض مكتوب", "الكميات مقاسة في الموقع"],
    line: "تشطيبات|وتجديد",
  },
  "ed-extrafloor": {
    look: "cutout",
    photo: "s-frame",
    pos: "50% 40%",
    word: "دور",
    kicker: "التعلية",
    title: "عاوز تعلي دور؟|اسأل الأساس الأول",
    accent: "الأساس",
    sub: "الأساسات والأعمدة اتصممت على عدد أدوار معيّن، وقبل أي تعلية مهندس إنشائي يراجع الرسومات ويكشف على المبنى",
    line: "مقاولات|وإنشاءات",
  },
  "ed-outlet": {
    look: "spec",
    photo: "electrician",
    pos: "60% 50%",
    kicker: "الكهربا",
    title: "البريزة طلعت|ورا الدولاب",
    accent: "ورا الدولاب",
    sub: "أماكن البرايز والمفاتيح بتتحدد على رسمة فرش الشقة، قبل ما الكهربائي يفتح أول مجرى",
    callouts: [{ x: 66, y: 66, label: "مكانها على رسمة الفرش" }],
    line: "تشطيبات|وتجديد",
  },
  "ed-tank": {
    look: "bignum",
    photo: "s-slab-aerial",
    num: "2",
    unit: "طن",
    kicker: "خزان المية",
    title: "الخزان المليان|على سقفك",
    accent: "المليان",
    sub: "خزان 2 متر مكعب شايل 2 طن مية. مكانه فوق كمرة أو عمود، على قاعدة، مش في نص البلاطة",
    line: "مقاولات|وإنشاءات",
  },
  "ed-hood": {
    look: "report",
    photo: "kitchen",
    pos: "50% 50%",
    kicker: "المطبخ",
    title: "الشفاط محتاج|مخرج لبرّه",
    accent: "مخرج",
    points: ["ماسورة طالعة لبرّه", "فتحتها في الحيطة قبل المحارة", "قطرها على قد الشفاط", "أقل انحناءات في المسار", "غطا من برّه بيقفل لوحده"],
    line: "تشطيبات|وتجديد",
  },
  "ed-wall": {
    look: "cutout",
    photo: "bare-room",
    pos: "50% 50%",
    word: "حيطة",
    kicker: "التجديد",
    title: "عاوز تشيل حيطة؟|اكشف قبل ما تكسر",
    accent: "اكشف",
    sub: "في العمارات القديمة الحيطة ممكن تكون شايلة السقف، وحتى في الهيكل الخرساني مهندس يكشف قبل ما الشاكوش يشتغل",
    line: "مقاولات|وإنشاءات",
  },
  "ed-acdrain": {
    look: "spec",
    photo: "ac-lounge",
    pos: "30% 50%",
    kicker: "التكييف",
    title: "مية التكييف|بتنقّط على البلكونة؟",
    accent: "بتنقّط",
    sub: "مسار صرف التكييف بيتعمل في التأسيس، بماسورة في الحيطة نازلة على أقرب صرف",
    callouts: [{ x: 14, y: 14, label: "ماسورة الصرف جوه الحيطة" }],
    line: "تشطيبات|وتجديد",
  },
  "ed-balcony": {
    look: "report",
    photo: "big-windows",
    pos: "50% 50%",
    kicker: "البلكونة",
    title: "البلكونة بتغرّق|الصالة؟",
    accent: "الصالة",
    points: ["أرضيتها أوطى من الصالة", "ميل ناحية الصفاية", "عزل تحت البلاط", "العزل طالع على الحيطة", "عتبة الباب مقفولة كويس"],
    line: "تشطيبات|وتجديد",
  },
  "ed-joint": {
    look: "cutout",
    photo: "s-frame",
    pos: "50% 40%",
    word: "فاصل",
    kicker: "جنب الجار",
    title: "عمارتك لازقة في الجار؟|سيب فاصل",
    accent: "فاصل",
    sub: "بين مبناك ومبنى الجار فاصل صغير، عشان كل مبنى يتحرك ويهبط لوحده من غير ما يشرّخ التاني",
    line: "مقاولات|وإنشاءات",
  },
  "ed-heater": {
    look: "spec",
    photo: "marble-bath",
    pos: "50% 50%",
    kicker: "السخان",
    title: "سخان غاز|جوه الحمام؟",
    accent: "جوه الحمام",
    sub: "سخان الغاز مكانه برّه الحمام في مكان متهوّي، وليه مدخنة طالعة لبرّه. ده بيتحدد في التأسيس",
    line: "تشطيبات|وتجديد",
  },
  "ed-earth": {
    look: "report",
    photo: "s-foundation",
    pos: "50% 50%",
    kicker: "الأرضي",
    title: "الأرضي بيبدأ|من الأساس",
    accent: "الأساس",
    points: ["مكانه بيتحدد قبل الصب", "سلك نحاس نازل للأرض", "بيوصل لوحة كل شقة", "بيتقاس بعد التنفيذ", "بيحميك من ماس الكهربا"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-grout": {
    look: "cutout",
    photo: "porcelain",
    pos: "50% 50%",
    word: "عراميس",
    kicker: "السيراميك",
    title: "العراميس بتسوّد|بعد كام شهر؟",
    accent: "بتسوّد",
    sub: "في المطبخ والحمام بيتحط عراميس إيبوكسي، مابتشربش مية ولا دهون وبتتمسح بسهولة",
    line: "تشطيبات|وتجديد",
  },
  "ed-cutcolumn": {
    look: "spec",
    photo: "s-columns-inside",
    pos: "40% 50%",
    kicker: "المحلات",
    title: "شلت عمود|عشان المحل يوسع؟",
    accent: "شلت عمود",
    sub: "كل عمود في الدور الأرضي شايل الأدوار اللي فوقه. أي تعديل فيه بقرار من مهندس إنشائي وبحساب",
    callouts: [{ x: 38, y: 40, label: "شايل كل الأدوار اللي فوق" }],
    line: "مقاولات|وإنشاءات",
  },
  "ed-cabinet": {
    look: "report",
    photo: "kitchen",
    pos: "50% 50%",
    kicker: "دواليب المطبخ",
    title: "دولاب معلّق|على حيطة جبس؟",
    accent: "جبس",
    points: ["تقوية خشب أو معدن جوه الحيطة", "مكانها على رسمة المطبخ", "قبل ما الألواح تتقفل", "خوابير مخصوصة للجبس", "وزن الدولاب محسوب"],
    line: "تشطيبات|وتجديد",
  },
  "ed-soiltest": {
    look: "cutout",
    photo: "p-columns-sunset",
    pos: "50% 50%",
    word: "جسات",
    kicker: "قبل الحفر",
    title: "الأساس على أرض|ماتعرفهاش؟",
    accent: "ماتعرفهاش",
    sub: "تقرير جسات التربة بيقول الأرض تشيل قد إيه، وعلى أساسه المهندس بيصمم الأساس",
    line: "مقاولات|وإنشاءات",
  },
  "ed-panel": {
    look: "report",
    photo: "v-wires",
    pos: "50% 50%",
    kicker: "لوحة الكهربا",
    title: "النور بيفصل|في الشقة كلها؟",
    accent: "كلها",
    points: ["قاطع لكل دايرة", "التكييف على خط لوحده", "قاطع تسريب للحمام والمطبخ", "اسم كل قاطع مكتوب عليه", "اللوحة في مكان سهل توصله"],
    line: "تشطيبات|وتجديد",
  },
  "ed-water": {
    look: "cutout",
    photo: "p-pour",
    pos: "50% 50%",
    word: "مية",
    kicker: "الخرسانة",
    title: "مية زيادة|في الخلاطة؟",
    accent: "زيادة",
    sub: "المية الزيادة بتسهّل الصب لكنها بتضعف الخرسانة. نسبة المية بتتحدد في التصميم، ومابتتغيرش في الموقع",
    line: "مقاولات|وإنشاءات",
  },
  "ed-board": {
    look: "spec",
    photo: "v-board",
    pos: "50% 50%",
    kicker: "الجبس بورد",
    title: "لوح جبس عادي|في الحمام؟",
    accent: "في الحمام",
    sub: "في الحمام والمطبخ بيتركّب لوح جبس مقاوم للرطوبة، عشان البخار مايبوّظوش بعد كام شهر",
    line: "تشطيبات|وتجديد",
  },
  "ed-permit": {
    look: "report",
    photo: "v-plans",
    pos: "50% 50%",
    kicker: "قبل أول طوبة",
    title: "هتبني؟|الورق الأول",
    accent: "الورق",
    points: ["ورق الأرض سليم", "رسومات معتمدة", "عدد الأدوار المسموح", "الارتداد عن الشارع", "مهندس مشرف على التنفيذ"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-sockets": {
    look: "report",
    photo: "v-plug",
    pos: "50% 50%",
    kicker: "الفيش",
    title: "وصلة في كل|أوضة؟",
    accent: "وصلة",
    points: ["جنب السرير من الناحيتين", "ورا التليفزيون", "فوق رخامة المطبخ", "مكان الراوتر", "فيشة في البلكونة"],
    line: "تشطيبات|وتجديد",
  },
  "ed-vibrator": {
    look: "spec",
    photo: "v-rcpour",
    pos: "50% 50%",
    kicker: "وقت الصب",
    title: "خرسانة معشّشة|بعد فك الخشب؟",
    accent: "معشّشة",
    sub: "الهزاز بيطلّع الهوا من الخرسانة وهي بتتصب، فتملى حوالين الحديد ومايبقاش فيها فراغات",
    callouts: [{ x: 50, y: 55, label: "الهزاز جوه الخرسانة" }],
    line: "مقاولات|وإنشاءات",
  },
  "ed-curtain": {
    look: "cutout",
    photo: "v-slider",
    pos: "50% 50%",
    word: "ستارة",
    kicker: "الجبس",
    title: "ستارة مخفية؟|خطّط لها في الجبس",
    accent: "مخفية",
    sub: "مجرى الستارة المخفية بيتساب في السقف الجبس من الأول، مش بعد ما السقف يتقفل ويتدهن",
    line: "تشطيبات|وتجديد",
  },
  "ed-stirrups": {
    look: "spec",
    photo: "v-stirrups",
    pos: "50% 50%",
    kicker: "حديد الأعمدة",
    title: "الكانات أقرب|عند الأطراف",
    accent: "أقرب",
    sub: "عند أول العمود وآخره الكانات بتبقى أقرب لبعض، لأن ده المكان اللي بيتحمّل أكتر",
    callouts: [{ x: 30, y: 42, label: "المسافة بالرسومات", side: "right" }],
    line: "مقاولات|وإنشاءات",
  },
  "ed-triangle": {
    look: "cutout",
    photo: "v-kitchen",
    pos: "50% 50%",
    word: "مثلث",
    kicker: "تصميم المطبخ",
    title: "بتلف كتير|في المطبخ؟",
    accent: "بتلف",
    sub: "التلاجة والحوض والبوتجاز بيتحطوا على شكل مثلث قريب، فتتحرك بينهم بخطوتين من غير لف",
    line: "تشطيبات|وتجديد",
  },
  "ed-rust": {
    look: "cutout",
    photo: "p-rebar",
    pos: "50% 50%",
    word: "صدا",
    kicker: "حديد التسليح",
    title: "حديد مصدّي|في الموقع؟",
    accent: "مصدّي",
    sub: "الصدا الخفيف بيتشال بالفرشة السلك قبل الصب، لكن الحديد اللي اتآكل وقشّر بيترجع ومايدخلش الخرسانة",
    line: "مقاولات|وإنشاءات",
  },
  "ed-ceiling": {
    look: "cutout",
    photo: "v-ceiling",
    pos: "50% 50%",
    word: "سقف",
    kicker: "السقف الجبس",
    title: "سقف جبس؟|احسب الارتفاع الأول",
    accent: "الارتفاع",
    sub: "التكييف المخفي والسبوتات بياخدوا مسافة فوق السقف، فاحسب الارتفاع اللي هيفضل قبل ما تختار التصميم",
    line: "تشطيبات|وتجديد",
  },
  "ed-axis": {
    look: "spec",
    photo: "v-building",
    pos: "50% 40%",
    kicker: "الأعمدة",
    title: "العمود فوق|العمود",
    accent: "فوق",
    sub: "كل عمود بيطلع على نفس المحور من الأساس للسطح، والمهندس بيراجع المحاور قبل كل صبّة",
    callouts: [{ x: 50, y: 30, label: "نفس المحور في كل دور" }],
    line: "مقاولات|وإنشاءات",
  },
  "ed-sample": {
    look: "cutout",
    photo: "v-samples",
    pos: "50% 50%",
    word: "عيّنة",
    kicker: "اختيار الألوان",
    title: "اللون في المعرض|غير اللون في بيتك",
    accent: "بيتك",
    sub: "خد عيّنة وشوفها في نور الأوضة بالنهار وبالليل، قبل ما تطلب الكمية كلها",
    line: "تشطيبات|وتجديد",
  },
  "ed-stairs": {
    look: "report",
    photo: "p-site-columns",
    pos: "50% 50%",
    kicker: "السلم",
    title: "السلم بيتعب|اللي ساكن؟",
    accent: "بيتعب",
    points: ["ارتفاع الدرجة مريح", "كل الدرجات نفس الارتفاع", "عرض يعدّي العفش", "حديده مربوط في السقف", "بسطة بين كل دور والتاني"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-wardrobe": {
    look: "cutout",
    photo: "v-closet",
    pos: "50% 50%",
    word: "دولاب",
    kicker: "غرفة النوم",
    title: "الفيشة طلعت|ورا الدولاب؟",
    accent: "ورا الدولاب",
    sub: "مكان دولاب الحيطة بيتحدد قبل التأسيس، عشان الفيش ومفاتيح النور تتحط بعيد عن الضلف",
    line: "تشطيبات|وتجديد",
  },
  "ed-props": {
    look: "cutout",
    photo: "v-props",
    pos: "50% 40%",
    word: "شدة",
    kicker: "فك الشدة",
    title: "فكّيت العروق|بدري؟",
    accent: "بدري",
    sub: "الشدة والعروق مابتتفكش قبل ميعادها. الميعاد بيحدده المهندس حسب العنصر والجو، مش حسب استعجال الموقع",
    line: "مقاولات|وإنشاءات",
  },
  "ed-tilesize": {
    look: "cutout",
    photo: "v-marblefloor",
    pos: "50% 70%",
    word: "مقاس",
    kicker: "البلاط الكبير",
    title: "بلاط ١٢٠ سم؟|الأرض لازم تبقى أظبط",
    accent: "أظبط",
    sub: "كل ما البلاطة تكبر، أي ميل صغير في الأرض بيبان. البلاط الكبير محتاج أرضية مستوية ومونة مالية ضهره كله",
    line: "تشطيبات|وتجديد",
  },
  "ed-beamhole": {
    look: "spec",
    photo: "v-beam",
    pos: "50% 50%",
    kicker: "الكمرات",
    title: "خرم في الكمرة|عشان ماسورة؟",
    accent: "خرم",
    sub: "مسار المواسير بيتحدد قبل الصب. أي فتحة في كمرة بتتساب بجلبة في مكانها، وبقرار من المهندس الإنشائي",
    line: "مقاولات|وإنشاءات",
  },
  "ed-doorlevel": {
    look: "spec",
    photo: "v-door",
    pos: "50% 50%",
    kicker: "الأبواب",
    title: "الباب بيحك|في الأرض؟",
    accent: "بيحك",
    sub: "الحلق بيتركّب على منسوب الأرضية بعد التشطيب، مش على المحارة. فاعرف هتفرش إيه قبل ما الحلوق تتركّب",
    line: "تشطيبات|وتجديد",
  },
  "ed-readymix": {
    look: "report",
    photo: "v-pump",
    pos: "50% 50%",
    kicker: "الخرسانة",
    title: "خرسانة جاهزة|ولا خلاطة؟",
    accent: "جاهزة",
    points: ["نسبة ثابتة في كل عربية", "بون بالمواصفات مع كل حمولة", "عيّنات من العربية نفسها", "صب أسرع من غير فواصل", "مفيش مية زيادة في الموقع"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-lighttemp": {
    look: "spec",
    photo: "v-lights",
    pos: "50% 50%",
    kicker: "الإضاءة",
    title: "لمبة صفرا|ولا بيضا؟",
    accent: "صفرا",
    sub: "النور الدافي للنوم والقعدة، والأبيض للمطبخ والمذاكرة. اختار لون النور لكل أوضة قبل ما تشتري الكشافات",
    line: "تشطيبات|وتجديد",
  },
  "ed-elevator": {
    look: "spec",
    photo: "v-siteaerial",
    pos: "50% 50%",
    kicker: "الأسانسير",
    title: "الأسانسير بيبدأ|من الحفر",
    accent: "الحفر",
    sub: "بير الأسانسير بينزل تحت أوطى دور، ومقاسات البير بتتحدد قبل التصميم. لو اتنسي، الحل بعدين تكسير",
    callouts: [{ x: 45, y: 60, label: "مكان بير الأسانسير" }],
    line: "مقاولات|وإنشاءات",
  },
  "ed-drainsmell": {
    look: "report",
    photo: "v-floor",
    pos: "50% 50%",
    kicker: "الصرف",
    title: "ريحة الصرف|طالعة في الحمام؟",
    accent: "ريحة",
    points: ["جاليتراب تحت كل صفاية", "سيفون تحت كل حوض", "ميول المواسير محسوبة", "تهوية لعمود الصرف", "اختبار المية قبل البلاط"],
    line: "تشطيبات|وتجديد",
  },
  "ed-hotpour": {
    look: "report",
    photo: "v-rcpour",
    pos: "50% 50%",
    kicker: "الصب في الصيف",
    title: "هتصب|في عز الحر؟",
    accent: "الحر",
    points: ["الصب بدري الصبح", "رش الشدة والحديد قبل الصب", "مفيش مية زيادة على الخرسانة", "تغطية ورش من أول يوم", "مواعيد العربيات متظبطة"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-bathsweat": {
    look: "spec",
    photo: "v-ceiling",
    pos: "50% 50%",
    kicker: "الحمام",
    title: "سقف الحمام|بيعرق ويقشّر؟",
    accent: "بيعرق",
    sub: "البخار محتاج يطلع. شفاط مقاسه على مساحة الحمام، ودهان مخصوص للرطوبة في السقف والحيطان",
    line: "تشطيبات|وتجديد",
  },
  "ed-backfill": {
    look: "cutout",
    photo: "p-crack",
    pos: "50% 50%",
    word: "ردم",
    kicker: "الدور الأرضي",
    title: "البلاط هبط|بعد سنة؟",
    accent: "هبط",
    sub: "الردم تحت أرضية الدور الأرضي بيتفرش طبقات، وكل طبقة تتدك وتترش قبل اللي فوقها. ردم مرة واحدة بيهبط بعدين",
    line: "مقاولات|وإنشاءات",
  },
  "ed-window": {
    look: "spec",
    photo: "v-slider",
    pos: "50% 50%",
    kicker: "الشبابيك",
    title: "الشباك|بيصفّر هوا؟",
    accent: "بيصفّر",
    sub: "الكاوتش حوالين الضلفة، والفرشة في المجرى، والسيليكون بين الحلق والحيطة. التلاتة بيتشافوا وقت التركيب",
    line: "تشطيبات|وتجديد",
  },
  "ed-slabdepth": {
    look: "report",
    photo: "p-rebar",
    pos: "50% 50%",
    kicker: "قبل صب السقف",
    title: "تخانة السقف|مش بالعين",
    accent: "بالعين",
    points: ["بسكوت تحت الحديد", "كراسي للفرش العلوي", "مناسيب متعلّمة على الشدة", "قياس قبل ما العربية توصل", "مراجعة المهندس قبل الصب"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-acline": {
    look: "spec",
    photo: "v-wires",
    pos: "50% 50%",
    kicker: "الكهربا",
    title: "التكييف|على خط النور؟",
    accent: "خط النور",
    sub: "كل تكييف ليه خط لوحده من اللوحة، بسلك وقاطع على قد قدرته. وده بيتحدد في التأسيس، مش بعد التركيب",
    line: "تشطيبات|وتجديد",
  },
  "ed-hiddenbeam": {
    look: "spec",
    photo: "p-skeleton",
    pos: "50% 50%",
    kicker: "الكمرات",
    title: "كمرة ساقطة|ولا مدفونة؟",
    accent: "ساقطة",
    sub: "نوع الكمرة بيأثر على شكل السقف وأماكن الجبس والتكييف. اسأل عنه وانت بتراجع الرسومات، مش بعد الصب",
    line: "مقاولات|وإنشاءات",
  },
  "ed-switchheight": {
    look: "report",
    photo: "v-plug",
    pos: "50% 50%",
    kicker: "المفاتيح والبرايز",
    title: "المفتاح|في مكان غريب؟",
    accent: "غريب",
    points: ["كل المفاتيح على ارتفاع واحد", "جنب الباب من ناحية الأوكرة", "بريزة جنب كل سرير", "برايز المطبخ فوق الرخامة", "رسمة كهربا قبل التكسير"],
    line: "تشطيبات|وتجديد",
  },
  "ed-lastcourse": {
    look: "cutout",
    photo: "p-building",
    pos: "50% 50%",
    word: "طوب",
    kicker: "المباني",
    title: "شرخ طويل|تحت السقف؟",
    accent: "تحت السقف",
    sub: "آخر صف طوب تحت الكمرة مابيتبنيش مع باقي الحيطة. بيتساب كام يوم ويتقفل بعدين، عشان الحيطة تهدى الأول",
    line: "مقاولات|وإنشاءات",
  },
  "ed-sidelight": {
    look: "cutout",
    photo: "v-skim",
    pos: "50% 50%",
    word: "معجون",
    kicker: "قبل الدهان",
    title: "الحيطة فيها خطوط|تحت النور؟",
    accent: "خطوط",
    sub: "بعد المعجون والصنفرة، كشاف موازي للحيطة بيبيّن كل موجة. صلّحها قبل الدهان، لأن اللون بيكبّرها",
    line: "تشطيبات|وتجديد",
  },
  "ed-weldrebar": {
    look: "spec",
    photo: "p-columns-sunset",
    pos: "50% 50%",
    kicker: "التسليح",
    title: "الحديد بيتلحم|ولا بيتربط؟",
    accent: "بيتلحم",
    sub: "لحام حديد التسليح في الموقع ممكن يضعفه. الحديد بيتربط بسلك رباط، والوصلات بطول بيحدده المهندس",
    line: "مقاولات|وإنشاءات",
  },
  "ed-backsplash": {
    look: "report",
    photo: "v-kitchen",
    pos: "50% 50%",
    kicker: "المطبخ",
    title: "سيراميك المطبخ|لحد فين؟",
    accent: "لحد فين",
    points: ["ورا الرخامة كلها", "لحد تحت الدواليب العلوية", "ورا البوتاجاز لحد الشفاط", "البرايز محسوبة جواه", "لون العراميس مايبانش فيه الزيت"],
    line: "تشطيبات|وتجديد",
  },
  "ed-starterbars": {
    look: "report",
    photo: "p-site-columns",
    pos: "50% 50%",
    kicker: "الدور الجاي",
    title: "أشاير الحديد|سايبها للمطرة؟",
    accent: "للمطرة",
    points: ["الطول المطلوب للوصلة", "متغطية لو البنا هيقف", "تتنضف من الصدا قبل الصب", "مستقيمة ومش متعوّجة", "مراجعة قبل الدور الجديد"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-datalines": {
    look: "spec",
    photo: "v-board",
    pos: "50% 50%",
    kicker: "التأسيس",
    title: "النت بيقطع|في أوضة النوم؟",
    accent: "بيقطع",
    sub: "مواسير النت والدش والكاميرات بتتحط مع تأسيس الكهربا. بعد المحارة، كل سلك زيادة يا إما ظاهر يا إما تكسير",
    line: "تشطيبات|وتجديد",
  },
  "ed-smallbath": {
    look: "report",
    photo: "v-samples",
    pos: "50% 50%",
    kicker: "الحمام الصغير",
    title: "حمام صغير|يبان أوسع",
    accent: "أوسع",
    points: ["بلاط فاتح ومقاس كبير", "نفس البلاط على الأرض والحيطة", "دُش بزجاج بدل البانيو", "دولاب معلّق وتحته فاضي", "مراية عريضة ونور كويس"],
    line: "تشطيبات|وتجديد",
  },
  "ed-extwall": {
    look: "spec",
    photo: "v-building",
    pos: "50% 50%",
    kicker: "المباني",
    title: "الحيطة الخارجية|أتخن ليه؟",
    accent: "أتخن",
    sub: "الحيطة اللي على الشارع بتشيل شمس ومطر وصوت. سُمكها ونوع الطوب بيتحدد في الرسومات، مش على حسب اللي موجود في الموقع",
    line: "مقاولات|وإنشاءات",
  },
  "ed-marblestain": {
    look: "spec",
    photo: "v-marblefloor",
    pos: "50% 50%",
    kicker: "الرخام",
    title: "الرخام اتبقّع|من كوباية عصير؟",
    accent: "اتبقّع",
    sub: "الرخام فيه مسام بتشرب السوايل. بعد التركيب والجلي بياخد طبقة حماية (سيلر) بتقفل المسام، وبتتجدد كل فترة",
    line: "تشطيبات|وتجديد",
  },
  "ed-valves": {
    look: "report",
    photo: "n-valves",
    pos: "50% 50%",
    kicker: "السباكة",
    title: "حنفية خرّت|تقفل العمارة كلها؟",
    accent: "العمارة كلها",
    points: ["محبس عمومي للشقة", "محبس لكل حمام", "محبس للمطبخ", "محبس زاوية تحت كل حوض", "كلهم في مكان تطوله بإيدك"],
    line: "تشطيبات|وتجديد",
  },
  "ed-meshjoint": {
    look: "spec",
    photo: "n-brick-column",
    pos: "50% 50%",
    kicker: "المباني والمحارة",
    title: "شرخ طولي|جنب العمود؟",
    accent: "طولي",
    sub: "الطوب والخرسانة بيتمددوا بدرجات مختلفة. شبك سلك على الفاصل بينهم قبل المحارة بيقلل الشرخ ده",
    line: "مقاولات|وإنشاءات",
  },
  "ed-showerslope": {
    look: "spec",
    photo: "n-drain",
    pos: "50% 50%",
    kicker: "أرضية الدش",
    title: "المية بتقف|بعد الدش؟",
    accent: "بتقف",
    sub: "أرضية الدش محتاجة ميل ناحية الصفاية، من ١ لـ ٢ سم في كل متر. الميل بيتعمل قبل البلاط، وبعده صعب يتصلّح",
    line: "تشطيبات|وتجديد",
  },
  "ed-cementstore": {
    look: "report",
    photo: "n-cement-bags",
    pos: "60% 50%",
    kicker: "خامات الموقع",
    title: "الأسمنت متخزّن|على الأرض؟",
    accent: "على الأرض؟",
    points: ["مرفوع على خشب", "بعيد عن الحيطان", "متغطي من المطر والرطوبة", "القديم يتستعمل الأول", "الشيكارة اللي حجّرت ماتدخلش الخلطة"],
    line: "مقاولات|وإنشاءات",
  },
  "ed-cleanform": {
    look: "spec",
    photo: "v-stirrups",
    pos: "50% 50%",
    kicker: "قبل الصب",
    title: "بص جوّه الشدة|قبل ما تصب",
    accent: "جوّه",
    sub: "نشارة خشب وسلك رباط وتراب في قاع الشدة بيعملوا طبقة ضعيفة جوه الخرسانة. الشدة بتتنضف وتترش مية قبل الصب",
    line: "مقاولات|وإنشاءات",
  },
  "ed-laundry": {
    look: "report",
    photo: "n-washer",
    pos: "55% 60%",
    kicker: "تأسيس الغسالة",
    title: "الغسالة جت|ومالهاش صرف؟",
    accent: "صرف؟",
    points: ["مخرج مية بمحبس لوحده", "صرف بسيفون يمنع الريحة", "بريزة بأرضي بعيدة عن المية", "فتحة أوسع من مقاس الغسالة", "كله قبل السيراميك"],
    line: "تشطيبات|وتجديد",
  },
  "ed-lapsplice": {
    look: "spec",
    photo: "n-lap",
    pos: "40% 50%",
    kicker: "حديد التسليح",
    title: "السيخ قصير؟|الوصلة ليها طول",
    accent: "ليها طول",
    sub: "السيخين بيركبوا على بعض مسافة محسوبة في الرسومات الإنشائية، وفي مكان محدد. والوصلات ماتتعملش كلها في قطاع واحد",
    line: "مقاولات|وإنشاءات",
  },
  "ed-wallpaper": {
    look: "spec",
    photo: "n-wallpaper",
    pos: "50% 50%",
    kicker: "ورق الحائط",
    title: "الورق بيفك|من الأطراف؟",
    accent: "بيفك",
    sub: "ورق الحائط بيمسك في حيطة ناشفة وناعمة وعليها برايمر. لو فيه رطوبة، تتعالج من مصدرها الأول وبعدها الورق",
    line: "تشطيبات|وتجديد",
  },
};
