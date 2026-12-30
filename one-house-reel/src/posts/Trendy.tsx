import { AbsoluteFill, Img, staticFile } from "remotion";
import { BRAND, bodyFont, headingFont } from "../theme";
import media from "./photos.json";

// The "trendy" family of feed posts (1080x1350): closer to how Egyptians talk and scroll.
// chat: a chat between the owner and a worker, with a punchline · tweet: a plain-text post card with one relatable line
// pov: a meme-style caption over a full photo · myth: «الناس فاكرة» vs «الحقيقة» in two stickers.
// A "|" is a line break; words wrapped in *stars* get the yellow highlight.

export type TLook = "chat" | "tweet" | "pov" | "myth";
export type Msg = { readonly me: boolean; readonly text: string };
export type TPost = {
  readonly look: TLook;
  readonly photo?: string;
  readonly pos?: string;
  readonly title?: string; // chat: chat name · tweet: the line · pov: the caption · myth: the topic
  readonly msgs?: readonly Msg[]; // chat
  readonly myth?: string; // myth
  readonly fact?: string; // myth, and the takeaway of chat/tweet/pov
};

export const TPOST_W = 1080;
export const TPOST_H = 1350;
const YELLOW = "#ffd400";
const MEDIA: Record<string, { file: string }> = media;

// "*word*" → highlighted run; "|" → line break.
const Rich: React.FC<{ readonly text: string; readonly hl?: string; readonly ink?: string }> = ({ text, hl = YELLOW, ink = BRAND.deep }) => (
  <>
    {text.split("|").map((line, li) => (
      <div key={li}>
        {line.split(/(\*[^*]+\*)/).map((part, i) =>
          part.startsWith("*") ? (
            <span key={i} style={{ background: hl, color: ink, textShadow: "none", padding: "0 10px", borderRadius: 8, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>
              {part.slice(1, -1)}
            </span>
          ) : (
            <span key={i}>{part}</span>
          ),
        )}
      </div>
    ))}
  </>
);

// The brand strip at the bottom of every post.
const Strip: React.FC<{ readonly dark?: boolean }> = ({ dark = true }) => (
  <div style={{ position: "absolute", left: 48, right: 48, bottom: 44, display: "flex", alignItems: "center", justifyContent: "space-between", direction: "rtl" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
      <Img src={staticFile(dark ? "brand/logo-white.png" : "brand/logo-color.png")} style={{ width: 120 }} />
    </div>
    <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 30, color: BRAND.deep, background: YELLOW, padding: "14px 28px", borderRadius: 999 }}>
      احجز معاينتك المجانية ←
    </div>
  </div>
);

const Takeaway: React.FC<{ readonly text: string; readonly color?: string }> = ({ text, color = BRAND.white }) => (
  <div style={{ fontFamily: bodyFont, fontWeight: 600, fontSize: 38, lineHeight: 1.5, color, direction: "rtl" }}>
    <Rich text={text} />
  </div>
);

const Chat: React.FC<{ readonly post: TPost }> = ({ post }) => (
  <AbsoluteFill style={{ background: "#ece5dd", direction: "rtl" }}>
    <div style={{ position: "absolute", inset: 0, opacity: 0.08, backgroundImage: `radial-gradient(${BRAND.navy} 2px, transparent 2px)`, backgroundSize: "36px 36px" }} />
    <div style={{ height: 150, background: BRAND.navy, display: "flex", alignItems: "center", gap: 24, padding: "0 44px" }}>
      <div style={{ width: 84, height: 84, borderRadius: 42, background: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 44 }}>👷</div>
      <div>
        <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 40, color: "#fff" }}>{post.title}</div>
        <div style={{ fontFamily: bodyFont, fontSize: 26, color: BRAND.steel }}>متصل الآن</div>
      </div>
    </div>
    <div style={{ padding: "56px 44px", display: "flex", flexDirection: "column", gap: 34 }}>
      {post.msgs?.map((m, i) => (
        <div
          key={i}
          style={{
            alignSelf: m.me ? "flex-start" : "flex-end",
            maxWidth: "78%",
            background: m.me ? "#d9fdd3" : "#fff",
            borderRadius: 28,
            borderTopRightRadius: m.me ? 6 : 28,
            borderTopLeftRadius: m.me ? 28 : 6,
            padding: "22px 30px",
            fontFamily: bodyFont,
            fontWeight: 600,
            fontSize: 46,
            lineHeight: 1.45,
            color: "#111",
            boxShadow: "0 3px 0 rgba(0,0,0,0.08)",
          }}
        >
          {m.text}
        </div>
      ))}
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 330, background: BRAND.navy, padding: "40px 48px" }}>
      <Takeaway text={post.fact ?? ""} />
    </div>
    <Strip />
  </AbsoluteFill>
);

const Tweet: React.FC<{ readonly post: TPost }> = ({ post }) => (
  <AbsoluteFill style={{ background: BRAND.navy, direction: "rtl", justifyContent: "center", alignItems: "center" }}>
    <div style={{ width: 940, background: "#fff", borderRadius: 40, padding: "56px 56px 48px", marginTop: -120, boxShadow: "0 30px 80px rgba(0,0,0,0.35)" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
        <div style={{ width: 96, height: 96, borderRadius: 48, background: BRAND.paper, display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
          <Img src={staticFile("brand/logo-color.png")} style={{ width: 84 }} />
        </div>
        <div>
          <div style={{ fontFamily: headingFont, fontWeight: 800, fontSize: 38, color: "#111" }}>ون هاوس</div>
          <div style={{ fontFamily: bodyFont, fontSize: 28, color: "#6b7280", direction: "ltr", textAlign: "right" }}>@onehouse_eg</div>
        </div>
      </div>
      <div style={{ fontFamily: headingFont, fontWeight: 700, fontSize: 56, lineHeight: 1.5, color: "#111", marginTop: 36 }}>
        <Rich text={post.title ?? ""} />
      </div>
      <div style={{ height: 2, background: "#e5e7eb", margin: "36px 0 26px" }} />
      <div style={{ display: "flex", gap: 56, fontFamily: bodyFont, fontSize: 30, color: "#6b7280" }}>
        <span>💬 قول رأيك</span>
        <span>🔁 شيّرها</span>
        <span>❤️</span>
      </div>
    </div>
    <div style={{ position: "absolute", left: 70, right: 70, bottom: 170 }}>
      <Takeaway text={post.fact ?? ""} />
    </div>
    <Strip />
  </AbsoluteFill>
);

const outline = "-3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 6px 18px rgba(0,0,0,0.6)";

const Pov: React.FC<{ readonly post: TPost }> = ({ post }) => (
  <AbsoluteFill style={{ background: "#000", direction: "rtl" }}>
    <Img src={staticFile(MEDIA[post.photo ?? ""].file)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: post.pos ?? "50% 50%" }} />
    <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 38%, rgba(0,0,0,0) 55%, rgba(2,13,28,0.95) 82%)" }} />
    <div style={{ position: "absolute", top: 64, left: 56, right: 56, textAlign: "center", fontFamily: headingFont, fontWeight: 900, fontSize: 64, lineHeight: 1.35, color: "#fff", textShadow: outline }}>
      <div style={{ display: "inline-block", direction: "ltr", background: BRAND.red, color: "#fff", textShadow: "none", fontSize: 40, padding: "6px 26px", borderRadius: 12, marginBottom: 18 }}>POV</div>
      <Rich text={post.title ?? ""} />
    </div>
    <div style={{ position: "absolute", left: 56, right: 56, bottom: 170 }}>
      <Takeaway text={post.fact ?? ""} />
    </div>
    <Strip />
  </AbsoluteFill>
);

const Sticker: React.FC<{ readonly label: string; readonly text: string; readonly bg: string; readonly ink: string; readonly tilt: number; readonly mark: string }> = ({ label, text, bg, ink, tilt, mark }) => (
  <div style={{ background: bg, color: ink, borderRadius: 34, padding: "40px 48px", transform: `rotate(${tilt}deg)`, boxShadow: "0 18px 0 rgba(0,0,0,0.25)", border: "5px solid #000" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 16, fontFamily: headingFont, fontWeight: 900, fontSize: 40 }}>
      <span style={{ fontSize: 46 }}>{mark}</span>
      {label}
    </div>
    <div style={{ fontFamily: headingFont, fontWeight: 700, fontSize: 56, lineHeight: 1.45, marginTop: 18 }}>{text}</div>
  </div>
);

const Myth: React.FC<{ readonly post: TPost }> = ({ post }) => (
  <AbsoluteFill style={{ background: BRAND.navy, direction: "rtl", padding: "70px 60px" }}>
    <div style={{ position: "absolute", inset: 0, opacity: 0.12, backgroundImage: `radial-gradient(#fff 2px, transparent 2px)`, backgroundSize: "40px 40px" }} />
    <div style={{ fontFamily: headingFont, fontWeight: 900, fontSize: 64, color: "#fff", textAlign: "center", marginBottom: 54 }}>
      <Rich text={post.title ?? ""} />
    </div>
    <div style={{ display: "flex", flexDirection: "column", gap: 70, marginTop: 20 }}>
      <Sticker label="الناس فاكرة" text={post.myth ?? ""} bg="#fff" ink="#111" tilt={-2} mark="❌" />
      <Sticker label="الحقيقة" text={post.fact ?? ""} bg={YELLOW} ink="#111" tilt={1.5} mark="✅" />
    </div>
    <Strip />
  </AbsoluteFill>
);

export const TrendyPost: React.FC<{ readonly post: TPost }> = ({ post }) =>
  post.look === "chat" ? <Chat post={post} /> : post.look === "tweet" ? <Tweet post={post} /> : post.look === "pov" ? <Pov post={post} /> : <Myth post={post} />;

export const TSAMPLES: Record<string, TPost> = {
  "chat-tiles": {
    look: "chat",
    title: "معلم البلاط",
    msgs: [
      { me: true, text: "يا معلم البلاطة دي عالية عن اللي جنبها 😅" },
      { me: false, text: "دي بتبان كده من بعيد بس يا باشا" },
      { me: true, text: "أنا واقف عليها" },
      { me: false, text: "خلاص نحط عليها سجادة 😂" },
    ],
    fact: "البلاط بيتركّب *بالقدة والميزان*|مش بـ«بتبان كده من بعيد».",
  },
  "tweet-phrase": {
    look: "tweet",
    title: "أشهر جملة في أي شقة بتتشطب:|*«هتطلع حلوة يا باشا»*",
    fact: "الشقة بتطلع حلوة لما يبقى فيه *رسمة لكل حاجة*|قبل ما أول صنايعي يدخل.",
  },
  "pov-spots": {
    look: "pov",
    photo: "v-skim",
    pos: "50% 30%",
    title: "المحارة خلصت…|وانت *لسه فاكر*|إنك عاوز سبوتات",
    fact: "أماكن الإضاءة بتتحدد *قبل التأسيس*،|عشان ماتكسرش اللي اتعمل.",
  },
  "myth-concrete": {
    look: "myth",
    title: "الخرسانة *ومية الخلاطة*",
    myth: "مية زيادة على الخرسانة بتخليها تتصب أسهل وخلاص",
    fact: "المية الزيادة بتضعف الخرسانة. النسبة بتتحدد في التصميم ومابتتغيرش في الموقع",
  },
};

export const TPOSTS: Record<string, TPost> = {
  "chat-column": {
    look: "chat",
    title: "العمود المايل",
    msgs: [
      { me: true, text: "يا هندسة العمود ده مايل شوية 🤔" },
      { me: false, text: "ده بيبان كده عشان التصوير" },
      { me: true, text: "أنا مصوّره من قدامه على طول" },
      { me: false, text: "خلاص صوّره من الناحية التانية 😂" },
    ],
    fact: "العمود بيتظبط *بالميزان وميزان الخيط*|قبل الصب، مش بعده.",
  },
  "tweet-sofa": {
    look: "tweet",
    title: "«الكنبة دي *هتدخل*،|المقاس مظبوط»|وبعدها الكنبة واقفة على باب الشقة 😅",
    fact: "قيس *الباب والسلم والطرقة*|قبل ما تختار أي عفش كبير.",
  },
  "pov-balcony": {
    look: "pov",
    photo: "p-building",
    pos: "50% 40%",
    title: "جارك عامل بلكونة|طالعة *مترين*|من غير ولا عمود",
    fact: "البلكونة الطايرة حديدها الرئيسي *فوق مش تحت*،|وطولها بيحدده المهندس الإنشائي.",
  },
  "myth-gypsum": {
    look: "myth",
    title: "*الجبس بورد*",
    myth: "الجبس بورد ضعيف ومابيستحملش يتعلق عليه حاجة",
    fact: "بيستحمل لما القطاعات والمسافات ونوع اللوح يتحسبوا، والتقيل بيتعلق على تقوية جوه",
  },
  "chat-paint": {
    look: "chat",
    title: "لون الصالة",
    msgs: [
      { me: true, text: "يا أسطى ده مش اللون اللي اخترته خالص 😳" },
      { me: false, text: "لا هو هو، بس لسه مانشفش" },
      { me: true, text: "طب وبعد ما ينشف؟" },
      { me: false, text: "بعد ما ينشف هتتعود عليه 😂" },
    ],
    fact: "اللون بيتجرّب *عينة على الحيطة نفسها*|ويتشاف ناشف بالنهار وبالليل قبل الدهان كله.",
  },
  "tweet-twoweeks": {
    look: "tweet",
    title: "«الشقة دي هتخلص في *أسبوعين*»|قالها قبل ما يشوف الشقة 🙂",
    fact: "مدة التشطيب بتتحسب *بعد المعاينة والمقايسة*|بند بند، مش من على التليفون.",
  },
  "tweet-silicone": {
    look: "tweet",
    title: "«ماتقلقش من الفرق ده،|*السيليكون هيداريه*»|والفرق 3 سم 🙂",
    fact: "السيليكون بيقفل *فاصل صغير*،|مش بيصلّح مقاس غلط.",
  },
  "pov-truck": {
    look: "pov",
    photo: "n-pump-sky",
    pos: "50% 40%",
    title: "المضخة وصلت الموقع…|والنجار *لسه بيقفل الشدة*",
    fact: "الخرسانة ليها *وقت محدود* من الخلط للصب.|الشدة والحديد بيتسلّموا قبل ما تتطلب.",
  },
  "myth-oldtiles": {
    look: "myth",
    title: "تغيير *بلاط الأرض*",
    myth: "عشان تغيّر البلاط لازم تكسّر القديم كله",
    fact: "لو القديم ثابت ومستوي، ممكن تركّب فوقه بلاصق مناسب، بعد ما تحسب ارتفاع الأبواب",
  },
  "myth-cement": {
    look: "myth",
    title: "أسمنت *الخرسانة*",
    myth: "كل ما تزوّد أسمنت، الخرسانة تبقى أقوى",
    fact: "الأسمنت الزيادة بيزوّد الانكماش والشروخ. القوة من نسب الخلطة كلها، والمهندس هو اللي بيحددها",
  },
  "chat-doorswing": {
    look: "chat",
    title: "نجار الأبواب",
    msgs: [
      { me: true, text: "الباب لما بيفتح بيغطي مفتاح النور 😳" },
      { me: false, text: "عادي، ادخل واقفله وراك هتلاقيه" },
      { me: true, text: "وأنا داخل في الضلمة؟" },
      { me: false, text: "نوّر بالموبايل 😂" },
    ],
    fact: "اتجاه فتح كل باب بيتحدد *في الرسمة*|قبل ما الكهربائي يحط المفاتيح.",
  },
  "tweet-spare": {
    look: "tweet",
    title: "«مش محتاج بلاط زيادة،|لو بلاطة اتكسرت *هنجيب زيها*»|بعد سنتين: الموديل وقف 🙂",
    fact: "اطلب *حوالي 10% زيادة* للقص والكسر،|وشيل كرتونة عندك بعد التسليم.",
  },
  "myth-rain": {
    look: "myth",
    title: "المطرة على *الخرسانة*",
    myth: "المطرة وقت الصب كويسة، بتسقي الخرسانة",
    fact: "قبل ما تشد، المطرة بتغسل الأسمنت من الوش وتضعفه، فبتتغطى. المية بتفيدها بعد ما تشد",
  },
  "chat-mixer": {
    look: "chat",
    title: "الأسطى بتاع السباكة",
    msgs: [
      { me: true, text: "الخلاط بيجيب سخن من ناحية الساقع 😳" },
      { me: false, text: "طب ما تلف إيدك الناحية التانية" },
      { me: true, text: "والضيوف؟" },
      { me: false, text: "اكتبلهم ورقة على الحيطة 😂" },
    ],
    fact: "السخن على *الشمال* والساقع على *اليمين*،|ويتجرّبوا قبل ما السيراميك يقفل على المواسير.",
  },
  "pov-visit": {
    look: "pov",
    photo: "n-frame-day",
    pos: "42% 50%",
    title: "المهندس وصل الموقع|*من غير ما يقول لحد*",
    fact: "مراجعة الحديد والشدة بتتعمل *قبل كل صبة*،|وبتتسجّل بالصور والتاريخ.",
  },
};
