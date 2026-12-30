import { AbsoluteFill, Img, staticFile } from "remotion";
import { BRAND, bodyFont, headingFont } from "../theme";
import media from "./photos.json";

// Swipeable carousels (1080x1350 slides, a Facebook album / Instagram carousel).
// Slide 0 is the cover (photo + hook), then one slide per step, then the closing slide.
// With `layers`, every step slide draws a cross-section of the layers (listed bottom to top) and lights up its own.
// A "|" in a title is a line break; words in `accent` turn red.

export type CStep = { readonly title: string; readonly text: string; readonly photo?: string; readonly pos?: string };
export type CPost = {
  readonly kicker: string;
  readonly title: string;
  readonly accent?: string;
  readonly photo: string;
  readonly pos?: string;
  readonly steps: readonly CStep[];
  readonly layers?: readonly string[];
  readonly end: string; // the closing slide's line
};

export const CSLIDE_W = 1080;
export const CSLIDE_H = 1350;
const YELLOW = "#ffd400";
const MEDIA: Record<string, { file: string }> = media;
const src = (name: string) => {
  const m = MEDIA[name];
  if (!m) throw new Error(`No photo "${name}" in photos.json`);
  return staticFile(m.file);
};

const Title: React.FC<{ readonly text: string; readonly accent?: string; readonly size: number; readonly color: string }> = ({ text, accent, size, color }) => {
  const red = new Set(accent?.split(" "));
  return (
    <div style={{ fontFamily: headingFont, fontWeight: 900, fontSize: size, lineHeight: 1.2, color }}>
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

const Grid: React.FC<{ readonly color: string }> = ({ color }) => (
  <div style={{ position: "absolute", inset: 0, backgroundImage: `linear-gradient(${color} 1px, transparent 1px), linear-gradient(90deg, ${color} 1px, transparent 1px)`, backgroundSize: "54px 54px" }} />
);

// Page counter top-left, logo top-right.
const Top: React.FC<{ readonly n: number; readonly of: number; readonly dark: boolean }> = ({ n, of, dark }) => (
  <div dir="rtl" style={{ position: "absolute", top: 52, left: 56, right: 56, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
    <Img src={staticFile(dark ? "brand/logo-white.png" : "brand/logo-color.png")} style={{ width: 130 }} />
    <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 30, color: dark ? "#fff" : BRAND.navy, border: `3px solid ${dark ? "rgba(255,255,255,0.5)" : BRAND.navy}`, borderRadius: 999, padding: "6px 22px", direction: "ltr" }}>
      {n} / {of}
    </div>
  </div>
);

const Swipe: React.FC<{ readonly dark: boolean }> = ({ dark }) => (
  <div dir="rtl" style={{ position: "absolute", bottom: 56, left: 56, fontFamily: headingFont, fontWeight: 800, fontSize: 32, color: dark ? BRAND.deep : "#fff", background: dark ? YELLOW : BRAND.navy, padding: "14px 30px", borderRadius: 999 }}>
    اسحب ←
  </div>
);

const Cover: React.FC<{ readonly post: CPost; readonly of: number }> = ({ post, of }) => (
  <AbsoluteFill style={{ background: BRAND.deep, direction: "rtl" }}>
    <Img src={src(post.photo)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: post.pos ?? "50% 50%", filter: "contrast(1.08) saturate(1.04)" }} />
    <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(2,13,28,0.55) 0%, rgba(2,13,28,0.05) 30%, rgba(2,13,28,0.2) 48%, rgba(2,13,28,0.96) 76%)" }} />
    <Top n={1} of={of} dark />
    <div style={{ position: "absolute", left: 56, right: 56, bottom: 170 }}>
      <div style={{ display: "inline-block", fontFamily: headingFont, fontWeight: 800, fontSize: 30, color: "#fff", background: BRAND.red, padding: "8px 22px", marginBottom: 26 }}>{post.kicker}</div>
      <Title text={post.title} accent={post.accent} size={92} color="#fff" />
      <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 34, color: BRAND.steel, marginTop: 22 }}>{post.steps.length} خطوات في الصور الجاية</div>
    </div>
    <Swipe dark />
  </AbsoluteFill>
);

// The cross-section: layers stacked bottom to top, the current one in red, the ones above it faded out.
const Section: React.FC<{ readonly layers: readonly string[]; readonly at: number }> = ({ layers, at }) => {
  const H = 96;
  return (
    <div style={{ display: "flex", flexDirection: "column-reverse", gap: 10, width: "100%" }}>
      {layers.map((l, i) => {
        const done = i < at;
        const now = i === at;
        return (
          <div
            key={l}
            style={{
              height: H,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "0 34px",
              background: now ? BRAND.red : done ? BRAND.navy : "transparent",
              border: now || done ? "none" : `3px dashed ${BRAND.steel}`,
              color: now || done ? "#fff" : BRAND.steel,
              fontFamily: headingFont,
              fontWeight: 800,
              fontSize: 34,
              transform: now ? "scale(1.04)" : undefined,
              boxShadow: now ? "0 14px 30px rgba(224,7,26,0.35)" : undefined,
            }}
          >
            <span>{l}</span>
            <span style={{ fontSize: 30, direction: "ltr" }}>{now ? "◀" : done ? "✓" : `0${i + 1}`}</span>
          </div>
        );
      })}
    </div>
  );
};

const Step: React.FC<{ readonly post: CPost; readonly i: number; readonly of: number }> = ({ post, i, of }) => {
  const s = post.steps[i];
  return (
    <AbsoluteFill style={{ background: BRAND.paper, direction: "rtl" }}>
      <Grid color="rgba(6,36,72,0.06)" />
      <Top n={i + 2} of={of} dark={false} />
      <div style={{ position: "absolute", top: 170, left: 56, right: 56, height: 640, display: "flex", alignItems: "center" }}>
        {post.layers ? (
          <Section layers={post.layers} at={i} />
        ) : (
          <Img src={src(s.photo ?? post.photo)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: s.pos ?? "50% 50%" }} />
        )}
      </div>
      <div style={{ position: "absolute", left: 56, right: 56, top: 850 }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22 }}>
          <div style={{ fontFamily: headingFont, fontWeight: 900, fontSize: 120, lineHeight: 1, color: BRAND.red }}>{i + 1}</div>
          <Title text={s.title} size={60} color={BRAND.navy} />
        </div>
        <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 36, lineHeight: 1.5, color: BRAND.dim, marginTop: 20 }}>{s.text}</div>
      </div>
      {i < post.steps.length - 1 || true ? <Swipe dark={false} /> : null}
    </AbsoluteFill>
  );
};

const End: React.FC<{ readonly post: CPost; readonly of: number }> = ({ post, of }) => (
  <AbsoluteFill style={{ background: BRAND.navy, direction: "rtl", justifyContent: "center", alignItems: "center", textAlign: "center" }}>
    <Grid color="rgba(95,168,255,0.1)" />
    <Top n={of} of={of} dark />
    <div style={{ padding: "0 80px" }}>
      <Img src={staticFile("brand/logo-white.png")} style={{ width: 300, marginBottom: 60 }} />
      <Title text={post.end} size={70} color="#fff" />
      <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 36, color: BRAND.steel, marginTop: 30 }}>ون هاوس للمقاولات والتشطيبات</div>
      <div style={{ display: "inline-block", marginTop: 70, fontFamily: headingFont, fontWeight: 900, fontSize: 44, color: BRAND.deep, background: YELLOW, padding: "24px 54px", borderRadius: 999 }}>
        احجز معاينتك المجانية برسالة
      </div>
    </div>
  </AbsoluteFill>
);

export const CarouselSlide: React.FC<{ readonly post: CPost; readonly slide: number }> = ({ post, slide }) => {
  const of = post.steps.length + 2;
  if (slide === 0) return <Cover post={post} of={of} />;
  if (slide === of - 1) return <End post={post} of={of} />;
  return <Step post={post} i={slide - 1} of={of} />;
};

export const slideCount = (post: CPost) => post.steps.length + 2;

export const CPOSTS: Record<string, CPost> = {
  "bathlayers": {
    kicker: "الحمام من جوه",
    title: "تحت بلاط الحمام|٥ طبقات",
    accent: "٥",
    photo: "v-floor",
    pos: "50% 50%",
    layers: ["المواسير", "اختبار الضغط", "العزل", "المونة والميول", "البلاط والعراميس"],
    steps: [
      { title: "المواسير", text: "التغذية والصرف بمساراتها وميولها، وكل مخرج في مكانه على الرسمة قبل أي حاجة تتقفل." },
      { title: "اختبار الضغط", text: "المواسير تتملي وتتساب تحت ضغط ساعات. أي نقطة بتنقّط تبان دلوقتي، مش بعد البلاط." },
      { title: "العزل", text: "طبقة عزل على الأرضية كلها وطالعة على الحيطان، وتتجرّب بالمية يوم كامل قبل ما تتغطّى." },
      { title: "المونة والميول", text: "الأرضية بتنزل ناحية الصفاية بميل محسوب، عشان المية ماتقفش في أي ركن." },
      { title: "البلاط والعراميس", text: "آخر طبقة هي اللي بتتشاف، بس عمرها من عمر الأربع طبقات اللي تحتها." },
    ],
    end: "الحمام بيتعمل|طبقة طبقة",
  },
  "slabsteps": {
    kicker: "صب السقف",
    title: "السقف من الشدة|للفك في ٥ خطوات",
    accent: "٥ خطوات",
    photo: "p-site-columns",
    pos: "50% 50%",
    steps: [
      { title: "الشدة", text: "العروق والألواح على منسوب واحد ومربوطة كويس، عشان تشيل وزن الخرسانة من غير ما تنزل.", photo: "v-props", pos: "50% 50%" },
      { title: "الحديد", text: "الأسياخ والكانات بالأقطار والمسافات اللي في الرسمة، ومرفوعة بالبسكوت عشان الغطا.", photo: "v-stirrups", pos: "50% 50%" },
      { title: "المراجعة", text: "المهندس يراجع الحديد والشدة والمواسير اللي جوه السقف قبل ما الخلاطة توصل.", photo: "p-rebar", pos: "50% 50%" },
      { title: "الصب", text: "صب متواصل مع الهزاز، عشان الخرسانة تملا كل ركن من غير فراغات.", photo: "v-pump", pos: "50% 50%" },
      { title: "المعالجة والفك", text: "رش مية أيام بعد الصب، والشدة ماتتفكش غير بعد المدة اللي يحددها المهندس.", photo: "v-rcpour", pos: "50% 50%" },
    ],
    end: "السقف بيتعمل|خطوة خطوة",
  },
  "wiresteps": {
    kicker: "الكهربا قبل المحارة",
    title: "تأسيس الكهربا|في ٥ خطوات",
    accent: "٥ خطوات",
    photo: "v-lights",
    pos: "50% 50%",
    steps: [
      { title: "الرسمة", text: "كل مفتاح وبريزة ونقطة نور ومكان تكييف بيتحدد على رسمة، مع صاحب الشقة، قبل أي تكسير.", photo: "v-plans", pos: "50% 50%" },
      { title: "التكسير والخراطيم", text: "مجاري الحيطة بتتعمل على مسارات مستقيمة، والخراطيم بتتثبت فيها بأقطار تكفي الأسلاك.", photo: "v-ceiling", pos: "50% 50%" },
      { title: "العلب واللوحة", text: "علب المفاتيح والبرايز على ارتفاع واحد ومستوى واحد، ومكان اللوحة سهل توصله.", photo: "v-board", pos: "50% 50%" },
      { title: "سحب الأسلاك", text: "كل دايرة بسلك بالمقاس اللي يناسب حملها، والتكييف والسخان كل واحد على خط لوحده.", photo: "v-wires", pos: "50% 50%" },
      { title: "الاختبار", text: "كل دايرة تتجرّب قبل المحارة، عشان أي غلطة تتصلّح من غير ما الحيطة تتكسر تاني.", photo: "v-plug", pos: "50% 50%" },
    ],
    end: "الكهربا بتتعمل|قبل ما الحيطة تتقفل",
  },
  "foundsteps": {
    kicker: "أساسات البيت",
    title: "أساس البيت|في ٥ خطوات",
    accent: "٥ خطوات",
    photo: "n-footing-iron",
    pos: "50% 20%",
    steps: [
      { title: "الحفر", text: "لحد منسوب التأسيس اللي محدده تقرير التربة، والقاع يتسوّى ويتراجع قبل أي خرسانة.", photo: "v-siteaerial", pos: "50% 50%" },
      { title: "الفرشة العادية", text: "طبقة خرسانة عادية تحت القواعد، عشان الحديد يترص على أرض نضيفة ومستوية مش على التراب.", photo: "v-pump", pos: "50% 50%" },
      { title: "حديد القواعد", text: "الأسياخ وأشاير الأعمدة على المحاور بالظبط، ومرفوعة عن الأرض عشان الخرسانة تغطيها من كل ناحية.", photo: "n-footing-crew", pos: "50% 50%" },
      { title: "الصب", text: "المهندس يستلم الحديد والشدة الأول. وبعدها صب متواصل مع الهزاز، ورش مية من تاني يوم.", photo: "p-pour", pos: "50% 50%" },
      { title: "العزل والردم", text: "القواعد والرقاب تتعزل قبل ما تتغطى، والردم طبقات وكل طبقة تتدك قبل اللي فوقها.", photo: "n-footing-wrap", pos: "50% 75%" },
    ],
    end: "البيت القوي|بيبدأ من تحت",
  },
  "paintsteps": {
    kicker: "دهان الحيطان",
    title: "الدهان ٥ خطوات|واللون آخر واحدة",
    accent: "آخر واحدة",
    photo: "n-primer",
    pos: "50% 30%",
    steps: [
      { title: "تجهيز الحيطة", text: "المحارة تكون ناشفة تماماً، وأي حتة سايبة تتشال، والشروخ تتفتح وتتملي.", photo: "n-scraper", pos: "50% 50%" },
      { title: "السيلر", text: "وش تأسيس بيقفل مسام الحيطة ويمسك التراب، عشان المعجون يلزق عليها كويس.", photo: "n-paint-pole", pos: "50% 100%" },
      { title: "المعجون", text: "سكينتين على الأقل، وكل واحدة تنشف قبل اللي بعدها. واحدة تخينة بتشقق.", photo: "n-putty", pos: "50% 50%" },
      { title: "الصنفرة", text: "صنفرة ناعمة بكشاف على الحيطة، وأي نقرة تتلقّط، والتراب يتمسح قبل الدهان.", photo: "n-sanding", pos: "50% 40%" },
      { title: "وشوش الدهان", text: "وش أول، وتلقيط، وبعده وش أو اتنين على حسب اللون. وبين كل وش ووش وقت نشاف.", photo: "n-green-roller", pos: "50% 45%" },
    ],
    end: "شكل اللون|من اللي تحته",
  },
  "bricksteps": {
    kicker: "مباني الطوب",
    title: "حيطة الطوب|في ٥ خطوات",
    accent: "٥ خطوات",
    photo: "n-brick-lay",
    pos: "50% 60%",
    steps: [
      { title: "أول مدماك", text: "أول صف بيترص على خطوط الرسمة، وأماكن الأبواب بتتساب من دلوقتي. لو هو غلط، الحيطة كلها غلط.", photo: "n-brick-stack", pos: "50% 38%" },
      { title: "الخيط والميزان", text: "خيط مشدود لكل صف، وميزان على الحيطة كل كام مدماك، عشان تطلع مستقيمة من غير ميل.", photo: "n-brick-line", pos: "50% 60%" },
      { title: "العراميس متخالفة", text: "الفاصل الراسي مايجيش فوق اللي تحته. كل طوبة بتربط على اتنين، والمونة مالية الفواصل.", photo: "n-brick-place", pos: "50% 50%" },
      { title: "ربط الأركان", text: "عند الركن الحيطتين بيتبنوا متعشّقين في بعض، مش حيطة لازقة في حيطة.", photo: "n-brick-wall", pos: "50% 50%" },
      { title: "على مرحلتين", text: "الحيطة مابتتبنيش لحد السقف في يوم واحد. المونة تشد الأول، وبعدها تكمّل.", photo: "n-brick-set", pos: "50% 60%" },
    ],
    end: "الحيطة المظبوطة|بتوفّر في المحارة",
  },
  "tilesteps": {
    kicker: "أرضيات البورسلين",
    title: "تركيب البورسلين|في ٤ خطوات",
    accent: "٤ خطوات",
    photo: "n-tile-mortar",
    pos: "60% 50%",
    steps: [
      { title: "التوزيع الناشف", text: "البلاط بيتوزّع الأول من غير لاصق، عشان القطع الصغيرة ماتجيش في وش الباب.", photo: "n-tile-dry", pos: "50% 50%" },
      { title: "فرد اللاصق", text: "بالمشط المسنن، في اتجاه واحد وعلى مساحة صغيرة. والبلاط الكبير بياخد لاصق على ضهره كمان.", photo: "n-tile-comb", pos: "80% 50%" },
      { title: "التسوية", text: "مشابك بين كل بلاطة واللي جنبها بتخليهم على مستوى واحد لحد ما اللاصق ينشف.", photo: "n-tile-level", pos: "60% 50%" },
      { title: "السقية", text: "بعد ما اللاصق ينشف، الفواصل تتنضف وتتملي، والزيادة تتمسح قبل ما تنشف على الوش.", photo: "n-tile-grout", pos: "70% 50%" },
    ],
    end: "الأرض المستوية|بتبان من أول خطوة",
  },
  "colsteps": {
    kicker: "الأعمدة الخرسانية",
    title: "العمود الخرسانة|في ٥ خطوات",
    accent: "٥ خطوات",
    photo: "n-col-crew",
    pos: "60% 50%",
    steps: [
      { title: "الأشاير", text: "أسياخ طالعة من القاعدة أو من الدور اللي تحت، بيتربط فيها حديد العمود. مكانها بيحدد مكان العمود.", photo: "n-col-bars", pos: "50% 60%" },
      { title: "الحديد والكانات", text: "عدد الأسياخ وقطرها والمسافة بين الكانات زي الرسومات الإنشائية، والكانات أقرب لبعض عند الأطراف.", photo: "n-col-cage", pos: "50% 50%" },
      { title: "الشدة", text: "بتتقفل حوالين الحديد، وبسكوت بينهم يسيب غطا خرسانة يحمي الحديد من الصدأ.", photo: "n-col-form", pos: "50% 50%" },
      { title: "الوزن والتدعيم", text: "العمود بيتوزن راسي من جهتين ويتثبّت بالدعامات. بعد الصب الميل مابيتعدّلش.", photo: "n-col-plumb", pos: "45% 50%" },
      { title: "الصب والمعالجة", text: "الصب على طبقات والهزاز في كل طبقة. وبعد الفك، مية كام يوم عشان الخرسانة تاخد قوتها.", photo: "v-rcpour", pos: "50% 50%" },
    ],
    end: "العمود المظبوط|بيشيل البيت سنين",
  },
  "ceilingsteps": {
    kicker: "أسقف الجبس بورد",
    title: "سقف الجبس بورد|في ٥ خطوات",
    accent: "٥ خطوات",
    photo: "n-ceil-room",
    pos: "62% 50%",
    steps: [
      { title: "اللي فوق السقف", text: "الكهربا ومواسير التكييف بيخلصوا ويتجرّبوا الأول. بعد القفل أي تعديل يعني تكسير.", photo: "v-ceiling", pos: "50% 50%" },
      { title: "الهيكل المعدن", text: "قطاعات صاج مجلفن متعلقة في السقف الخرسانة على مسافات ثابتة، ومنسوب واحد بالليزر.", photo: "n-studs", pos: "50% 50%" },
      { title: "الألواح", text: "بتتركب متخالفة، والفاصل مايجيش قدام اللي جنبه. والحمام والمطبخ بياخدوا لوح مقاوم للرطوبة.", photo: "n-boards-up", pos: "50% 40%" },
      { title: "الشريط والمعجون", text: "شريط على كل فاصل، ومعجون على كذا طبقة. الخطوة دي هي اللي بتمنع الشروخ.", photo: "n-joint", pos: "50% 45%" },
      { title: "الصنفرة", text: "تتعمل بعد ما المعجون ينشف، ومعاها لمبة على الجنب تبيّن أي موجة قبل الدهان.", photo: "n-ceil-sand", pos: "50% 40%" },
    ],
    end: "السقف الناعم|شغله كله قبل الدهان",
  },
};
