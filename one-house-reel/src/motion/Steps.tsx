import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Freeze, Sequence, staticFile, useCurrentFrame } from "remotion";
import { easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";
import { Logo } from "./ReelParts";

// The step-by-step films: close, detailed shots from scripts/film, one spoken line and one small label each. Sound from scripts/film/reel_sound.py. 24 fps.
type Tag = { text: string; y: number; x: number; to?: number; at?: number; red?: boolean };  // names a thing in the picture; x slides to "to" with the camera
type Shot = { id: string; len: number; name?: string; tags?: Tag[] };
type Film = { dir: string; hook: string[]; end: string[]; shots: Shot[]; clue?: [string, number]; hookTop?: number; endTop?: number };  // hookTop, endTop: where the first and last titles sit, if not at the top; clue: the shot and frame where a step was left out on purpose

export const FILMS = {
  "stairs": {
    dir: "stairs", hook: ["السلم ده", "كان شوية خشب"], end: ["سلم بتطلعه كل يوم", "ووراه كل ده"],
    shots: [{ id: "hook", len: 86 }, { id: "form", len: 96, name: "شدة السلم" }, { id: "steel", len: 96, name: "حديد السلم" }, { id: "risers", len: 77, name: "قوالب الدرج" }, { id: "pour", len: 110, name: "الصب من تحت لفوق" }, { id: "strip", len: 86, name: "فك الشدة" }, { id: "marble", len: 120, name: "رخام: قايمة وبعدين نايمة" }, { id: "rail", len: 86, name: "الدرابزين" }, { id: "end", len: 115 }],
  },
  "tank": {
    dir: "tank", hook: ["تحت رجلك أوضة", "مليانة مية"], end: ["غطا صغير", "ومحدش عارف تحته إيه"],
    shots: [{ id: "hook", len: 86 }, { id: "dig", len: 86, name: "الحفر" }, { id: "steel", len: 101, name: "حديد الأرضية والحيطان" }, { id: "base", len: 91, name: "صب الأرضية" }, { id: "walls", len: 110, name: "شدة الحيطان والصب" }, { id: "coat", len: 101, name: "العزل وشين" }, { id: "test", len: 106, name: "اختبار المية" }, { id: "roof", len: 96, name: "السقف" }, { id: "float", len: 101, name: "العوّامة" }, { id: "end", len: 120 }],
  },
  "facade": {
    dir: "facade", hook: ["طوب أحمر", "هيبقى واجهة بيت"], end: ["نفس الحيطة", "بس بقت بيت"],
    shots: [{ id: "hook", len: 86 }, { id: "dash", len: 82, name: "الطرطشة" }, { id: "plas", len: 115, name: "البؤج والأوتار والمحارة" }, { id: "stone", len: 110, name: "تركيب الحجر" }, { id: "trim", len: 91, name: "الكرانيش والبراويز" }, { id: "paint", len: 91, name: "الدهان" }, { id: "alu", len: 96, name: "الألوميتال والباب" }, { id: "light", len: 91, name: "الإضاءة" }, { id: "end", len: 120 }],
  },
  "villa": {
    dir: "villa", clue: ["found", 100], hook: ["حتة أرض فاضية", "هتبقى بيت"], end: ["حتة أرض", "بقت بيت"],
    shots: [{ id: "hook", len: 86 }, { id: "dig", len: 96, name: "الحفر" }, { id: "found", len: 106, name: "حديد القواعد والصب" }, { id: "fill", len: 82, name: "العزل والردم" }, { id: "cols", len: 106, name: "الأعمدة" }, { id: "slab", len: 120, name: "سقف الدور الأرضي" }, { id: "up", len: 110, name: "الدور التاني" }, { id: "brick", len: 110, name: "المباني" }, { id: "plas", len: 86, name: "المحارة" }, { id: "fin", len: 115, name: "الدهان والحجر والألوميتال" }, { id: "yard", len: 91, name: "البلاط والزرع" }, { id: "end", len: 120 }],
  },
  "flat": {
    dir: "flat", clue: ["paint", 30], hook: ["شقة على الطوب", "هتبقى ريسبشن"], end: ["نفس الشقة", "بس بقت بيت"],
    shots: [{ id: "hook", len: 86 }, { id: "pipes", len: 96, name: "مواسير الكهربا" }, { id: "plas", len: 110, name: "البؤج والأوتار والمحارة" }, { id: "ceil", len: 115, name: "سقف الجبس" }, { id: "tile", len: 105, name: "البلاط" }, { id: "paint", len: 105, name: "الدهان والألوميتال" }, { id: "feat", len: 105, name: "حيطة التليفزيون" }, { id: "furn", len: 100, name: "الفرش" }, { id: "end", len: 120 }],
  },
  "rooftop": {
    dir: "rooftop", clue: ["test", 70], hook: ["سطح كراكيب", "هيبقى قعدة"], end: ["نفس السطح", "بس بقى قعدة"],
    shots: [{ id: "hook", len: 86 }, { id: "plas", len: 91, name: "تنضيف ومحارة السور" }, { id: "memb", len: 110, name: "العزل" }, { id: "test", len: 91, name: "اختبار المية" }, { id: "foam", len: 110, name: "الفوم وخرسانة الميول" }, { id: "tile", len: 100, name: "البلاط والدهان" }, { id: "perg", len: 96, name: "البرجولة" }, { id: "furn", len: 96, name: "الفرش والزرع" }, { id: "end", len: 120 }],
  },
  "kitchen_build": {
    dir: "kitchen_build", clue: ["plas", 20], hook: ["حيطة ومواسير", "هتبقى مطبخ"], end: ["نفس الحيطة", "بس بقت مطبخ"],
    shots: [{ id: "hook", len: 86 }, { id: "pipes", len: 91, name: "مواسير المية والكهربا" }, { id: "plas", len: 86, name: "المحارة" }, { id: "tile", len: 105, name: "البلاط والسيراميك" }, { id: "base", len: 96, name: "الوحدات الأرضي" }, { id: "top", len: 96, name: "الرخامة والوحدات العلوي" }, { id: "door", len: 96, name: "الأبواب والأدراج" }, { id: "kit", len: 96, name: "الأجهزة" }, { id: "end", len: 124 }],
  },
  "bath_build": {
    dir: "bath_build", clue: ["seal", 85], hook: ["أربع حيطان طوب", "هيبقوا حمّام"], end: ["نفس الأربع حيطان", "بس بقوا حمّام"],
    shots: [{ id: "hook", len: 86 }, { id: "pipes", len: 91, name: "المواسير والشاسيه" }, { id: "plas", len: 81, name: "المحارة" }, { id: "seal", len: 96, name: "عزل المية" }, { id: "tile", len: 105, name: "السيراميك" }, { id: "sani", len: 96, name: "الدش والقاعدة" }, { id: "unit", len: 168, name: "وحدة البورديوم" }, { id: "end", len: 120 }],
  },
  "fence": {
    dir: "fence", clue: ["dig", 110], hook: ["بيت مفتوح على الشارع", "هيبقى ليه سور وبوابة"], end: ["نفس البيت", "بس بقى ليه سور"],
    shots: [{ id: "hook", len: 96 }, { id: "dig", len: 120, name: "الحفر والأساس" }, { id: "piers", len: 130, name: "الأعمدة" }, { id: "rows", len: 82, name: "المباني" }, { id: "plas", len: 98, name: "المحارة والدهان والحجر" }, { id: "lou", len: 90, name: "شرايح الألومنيوم" }, { id: "gate", len: 106, name: "البوابة" }, { id: "end", len: 125 }],
  },
  "pool": {
    dir: "pool", clue: ["fill", 85], hook: ["حتة من الجنينة", "هتبقى حمّام سباحة"], end: ["نفس الجنينة", "بس بقى فيها مية"],
    shots: [{ id: "hook", len: 96 }, { id: "dig", len: 82, name: "الحفر" }, { id: "steel", len: 115, name: "الحديد والمواسير" }, { id: "shell", len: 120, name: "الخرسانة" }, { id: "coat", len: 80, name: "العزل" }, { id: "tile", len: 96, name: "الموزاييك" }, { id: "deck", len: 96, name: "البلاط حواليه" }, { id: "fill", len: 92, name: "المية" }, { id: "end", len: 124 }],
  },
  "gypsum": {
    dir: "gypsum", clue: ["led", 110], hook: ["سقف خرسانة", "هيبقى نوره مستخبي"], end: ["نفس السقف", "بس كله هيبص لفوق"],
    shots: [{ id: "hook", len: 92 }, { id: "laser", len: 82, name: "تحديد المنسوب" }, { id: "frame", len: 100, name: "العلّاقات والقطاعات" }, { id: "curve", len: 72, name: "شكل السقف" }, { id: "board", len: 88, name: "ألواح الجبس بورد" }, { id: "tape", len: 104, name: "الوصلات والمعجون" }, { id: "paint", len: 62, name: "الدهان" }, { id: "led", len: 126, name: "النور المخفي" }, { id: "end", len: 110 }],
  },
  "parquet": {
    dir: "parquet", clue: ["level", 105], hook: ["خرسانة خشنة", "هتبقى باركيه"], end: ["نفس الأرضية", "بس امشي حافي"],
    shots: [{ id: "hook", len: 86 }, { id: "clean", len: 86, name: "تنضيف الأرضية" }, { id: "level", len: 118, name: "مونة التسوية" }, { id: "under", len: 72, name: "طبقة العزل" }, { id: "first", len: 82, name: "أول صف" }, { id: "herr", len: 86, name: "السبعات" }, { id: "gap", len: 130, name: "الفاصل والوزرة" }, { id: "end", len: 110 }],
  },
  "window": {
    dir: "window", clue: ["seal", 80], hook: ["فتحة في الحيطة", "هتبقى شباك"], end: ["نفس الفتحة", "بس بتدخّل النور والهوا"],
    shots: [{ id: "hook", len: 86 }, { id: "tape", len: 140, name: "المقاسات" }, { id: "frame", len: 94, name: "الحلق على الميزان" }, { id: "foam", len: 74, name: "الفوم" }, { id: "plas", len: 88, name: "المحارة والرخامة" }, { id: "sash", len: 72, name: "الضلف" }, { id: "seal", len: 92, name: "السيليكون والسلك" }, { id: "end", len: 106 }],
  },
  "power_trip": {
    dir: "power_trip", clue: ["wire", 75], hook: ["دوسة على مفتاح", "وراها مشوار"], end: ["كل ده", "قبل ما ترفع صباعك"],
    shots: [{ id: "hook", len: 98 }, { id: "meter", len: 96, name: "العدّاد" }, { id: "panel", len: 114, name: "لوحة المفاتيح" }, { id: "wire", len: 118, name: "السلك من جوه" }, { id: "walls", len: 82, name: "جوه الحيطة" }, { id: "switch", len: 114, name: "المفتاح من جوه" }, { id: "bulb", len: 74, name: "اللمبة" }, { id: "end", len: 108 }],
  },
  "garden": {
    dir: "garden", clue: ["turf", 40], hook: ["ازرعها النهارده", "وابنك يقعد في ضلّها"], end: ["البيت بيتبني في شهور", "والجنينة في عمر"],
    shots: [{ id: "hook", len: 106 }, { id: "clear", len: 82, name: "تنضيف وطينة جديدة" }, { id: "stone", len: 84, name: "سكّة الحجر" }, { id: "turf", len: 72, name: "النجيلة" }, { id: "plant", len: 78, name: "الشتلة" }, { id: "grow", len: 110, name: "سنة ورا سنة" }, { id: "swing", len: 78, name: "المرجيحة" }, { id: "end", len: 120 }],
  },
  "shop": {
    dir: "shop", clue: ["kit", 88], hook: ["كل محل ناجح", "بدأ بباب مقفول"], end: ["افتح بابك", "الناس مستنياك"], endTop: 1300,
    shots: [{ id: "hook", len: 106 }, { id: "bare", len: 84, name: "أول يوم" }, { id: "lines", len: 86, name: "السباكة والكهربا" }, { id: "skin", len: 98, name: "المحارة والسيراميك" }, { id: "count", len: 88, name: "الكاونتر" }, { id: "kit", len: 94, name: "المكن والرفوف" }, { id: "sign", len: 74, name: "اليافطة" }, { id: "cup", len: 78, name: "أول طلب" }, { id: "end", len: 106 }],
  },
  "kids": {
    dir: "kids", clue: ["baby", 60], hook: ["أوضة واحدة", "هتشوفه وهو بيكبر"], end: ["العلامات دي", "أغلى من أي ديكور"],
    shots: [{ id: "hook", len: 110 }, { id: "raw", len: 84, name: "الحيطان والكهربا" }, { id: "paint", len: 92, name: "الدهان والأرضية" }, { id: "baby", len: 98, name: "أول سنة" }, { id: "mark", len: 72, name: "أول علامة" }, { id: "four", len: 92, name: "أربع سنين" }, { id: "nine", len: 92, name: "تسع سنين" }, { id: "teen", len: 92, name: "سبعتاشر سنة" }, { id: "end", len: 112 }],
  },
  "ac": {
    dir: "ac", clue: ["cu", 30], hook: ["ساقعة.. منين؟", "بص فوق السقف"], end: ["أحسن شغل", "محدّش بياخد باله منه"], hookTop: 820, endTop: 800,
    shots: [{ id: "hook", len: 110 }, { id: "unit", len: 96, name: "المكنة تتعلّق" }, { id: "cu", len: 92, name: "مواسير النحاس" }, { id: "duct", len: 90, name: "مجاري الهوا" }, { id: "lid", len: 88, name: "السقف يقفل" }, { id: "grille", len: 84, name: "خط الهوا" }, { id: "live", len: 84, name: "الأوضة" }, { id: "end", len: 110 }],
  },
  "lobby": {
    dir: "lobby", clue: ["steps", 85], hook: ["المدخل", "أول حاجة بتقول أهلاً"], end: ["بيقول أهلاً", "لكل الناس"], endTop: 1310,
    shots: [{ id: "hook", len: 106 }, { id: "bare", len: 86, name: "طوب وخرسانة" }, { id: "steps", len: 92, name: "الرخام" }, { id: "walls", len: 96, name: "حجر وخشب" }, { id: "lift", len: 78, name: "الأسانسير" }, { id: "boxes", len: 78, name: "صناديق البريد" }, { id: "rings", len: 84, name: "النور" }, { id: "end", len: 112 }],
  },
  "column": {
    dir: "column", clue: ["form", 90], hook: ["شايلك من زمان", "ومحدّش شافه من جوه"], end: ["مش كل اللي شايلك", "بيقول إنه شايلك"],
    shots: [{ id: "hook", len: 106 }, { id: "bars", len: 84, name: "أسياخ الحديد" }, { id: "ties", len: 76, name: "الكانات" }, { id: "form", len: 96, name: "الشدّة" }, { id: "pour", len: 90, name: "الخرسانة والهزّاز" }, { id: "cure", len: 98, name: "اللف والمية" }, { id: "rise", len: 98, name: "دور ورا دور" }, { id: "end", len: 112 }],
  },
  "path": {
    dir: "path", clue: ["sand", 60], hook: ["آخر عشر خطوات", "والنور مستنّيك"], end: ["البيت بيبدأ", "من قبل ما تفتح الباب"],
    shots: [{ id: "hook", len: 110 }, { id: "dig", len: 88, name: "الحفر والبردورة" }, { id: "gravel", len: 76, name: "الزلط والدك" }, { id: "sand", len: 78, name: "الرمل" }, { id: "pave", len: 100, name: "الحجر" }, { id: "plant", len: 96, name: "الزرع والنور" }, { id: "end", len: 120 }],
  },
  "tower": {
    dir: "tower", clue: ["open", 60], hook: ["كل شباك", "وراه حكاية"], end: ["إحنا بنبني الحيطان", "وانتو بتعملوا الحكاية"],
    shots: [{ id: "hook", len: 100 }, { id: "found", len: 86, name: "القواعد والميدة" }, { id: "rise", len: 84, name: "دور ورا دور" }, { id: "brick", len: 76, name: "المباني" }, { id: "skin", len: 88, name: "التشطيب والشبابيك" }, { id: "open", len: 86 }, { id: "lives", len: 128, name: "ناس وحكايات" }, { id: "end", len: 118 }],
  },
  "one-room": {
    dir: "room", hook: ["أوضة واحدة", "بتطلع من الأرض إزاي؟"], end: ["أوضة عادية", "وراها كل ده"],
    shots: [
      { id: "hook", len: 86 }, { id: "dig", len: 103, name: "التخطيط والحفر" }, { id: "mesh", len: 101, name: "حديد القاعدة" },
      { id: "cage", len: 101, name: "أسياخ العمود والكانات" }, { id: "pour", len: 106, name: "صب القاعدة" }, { id: "fill", len: 77, name: "العزل والردم" },
      { id: "form", len: 110, name: "شدة العمود" }, { id: "roof", len: 120, name: "شدة السقف والصب" }, { id: "brick", len: 120, name: "المباني" }, { id: "wall", len: 86, name: "المباني" },
      { id: "pipes", len: 96, name: "مواسير الكهربا" }, { id: "plaster", len: 120, name: "الطرطشة والمحارة" }, { id: "paint", len: 101, name: "الدهان" }, { id: "end", len: 110 },
    ],
  },
  "bath-layers": {
    dir: "bathl", hook: ["أرضية الحمّام", "كام طبقة تحت رجلك؟"], end: ["خمس طبقات", "وإنت شايف واحدة بس"],
    shots: [
      { id: "hook", len: 91 }, { id: "clean", len: 82, name: "تنضيف الخرسانة" }, { id: "pipes", len: 101, name: "مواسير الصرف والتغذية" }, { id: "cove", len: 86, name: "تقفيل الركن بالمونة" },
      { id: "coat", len: 115, name: "العزل وشّين" }, { id: "water", len: 120, name: "اختبار المية يومين" }, { id: "screed", len: 106, name: "مونة الميول" }, { id: "glue", len: 96, name: "المادة اللاصقة" },
      { id: "tile", len: 120, name: "تركيب البلاط" }, { id: "grout", len: 101, name: "السقية" }, { id: "drain", len: 86, name: "الصرف" }, { id: "end", len: 115 },
    ],
  },
  "wood-door": {
    dir: "door", hook: ["الباب ده", "كان لوح خشب"], end: ["لوح خشب", "بقى باب"],
    shots: [
      { id: "hook", len: 86 }, { id: "saw", len: 96, name: "شق اللوح بالمنشار" }, { id: "plane", len: 96, name: "التنعيم بالفارة" }, { id: "chisel", len: 110, name: "حفر النقر بالإزميل" },
      { id: "joint", len: 115, name: "نقر ولسان" }, { id: "panel", len: 77, name: "تركيب الحشوة" }, { id: "clamp", len: 106, name: "التجميع بالقمط" }, { id: "sand", len: 82, name: "الصنفرة" },
      { id: "varnish", len: 91, name: "الورنيش" }, { id: "hinge", len: 106, name: "المفصلات" }, { id: "hang", len: 110, name: "الكالون والتركيب" }, { id: "end", len: 101 },
    ],
  },
  "water-trip": {
    dir: "water", hook: ["مية الحنفية", "بتيجي منين؟"], end: ["رحلة طويلة", "عشان كوباية مية"],
    shots: [
      { id: "hook", len: 82 }, { id: "tank", len: 115, name: "الخزان والعوّامة" }, { id: "valve", len: 96, name: "المحبس العمومي" }, { id: "inside", len: 89, name: "جوه الماسورة" },
      { id: "shaft", len: 91, name: "المنور" }, { id: "filter", len: 96, name: "الفلتر" }, { id: "heater", len: 96, name: "السخان" }, { id: "wall", len: 91, name: "ورا السيراميك" },
      { id: "mixer", len: 101, name: "قلب الخلاط" }, { id: "aerator", len: 101, name: "شبكة الحنفية" }, { id: "end", len: 106 },
    ],
  },
  "unit-inside": {
    dir: "vanity", hook: ["وحدة الحمام", "شكلها إيه من جوه؟"], end: ["وحدة واحدة", "وكل قطعة ليها مكان"],
    shots: [
      { id: "hook", len: 82 }, { id: "apart", len: 106, name: "كل القطع" }, { id: "box", len: 101, name: "الهيكل" }, { id: "drops", len: 96, name: "السطح والمية" }, { id: "hinge", len: 130, name: "مفصلة سوفت كلوز" }, { id: "handle", len: 72, name: "المقبض" }, { id: "basin", len: 91, name: "الحوض" }, { id: "trap", len: 96, name: "الصرف" }, { id: "hang", len: 106, name: "معلقة على الحيطة" }, { id: "end", len: 106 },
    ],
  },
  "bordium": {
    dir: "bordium", hook: ["وحدة الحمام دي", "معمولة من إيه؟"], end: ["بورديوم", "مش خشب"],
    shots: [
      { id: "hook", len: 82 }, { id: "board", len: 50, name: "البورديوم: لوح PVC" }, { id: "core", len: 146, name: "البورديوم: لوح PVC" },
      { id: "soak", len: 176, name: "في المية مع الوقت", tags: [{ text: "خشب MDF", x: 330, to: 260, y: 330, at: 6 }, { text: "بورديوم", x: 745, to: 890, y: 330, at: 114, red: true }] },
      { id: "drops", len: 96, name: "بيتمسح بفوطة" },
      { id: "screw", len: 114, name: "الكثافة بتفرق", tags: [{ text: "لوح خفيف", x: 300, y: 1190, at: 20 }, { text: "لوح تقيل", x: 850, y: 1190, at: 50, red: true }] },
      { id: "check", len: 84, name: "بص على الحرف", tags: [{ text: "لون واحد", x: 250, y: 700, at: 30, red: true }, { text: "خشب من جوه", x: 290, y: 1060, at: 46 }] },
      { id: "care", len: 79, name: "ابعده عن دول" }, { id: "end", len: 106 },
    ],
  },
} satisfies Record<string, Film>;
export type FilmId = keyof typeof FILMS;
const QUIZ = 156, FLIP = 4;  // the closing question: the film runs back, then stops where something is missing
export const filmFrames = (id: FilmId) => { const f: Film = FILMS[id]; return f.shots.reduce((a, s) => a + s.len, 0) + (f.clue ? QUIZ : 0); };

const Name: React.FC<{ n: number; text: string }> = ({ n, text }) => {
  const k = ramp(useCurrentFrame(), 3, 14, easeOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 1430, right: 70, display: "flex", alignItems: "center", gap: 22, opacity: k, transform: `translateX(${(1 - k) * 50}px)`, fontFamily: headingFont, fontWeight: 800 }}>
      <div style={{ background: BRAND.red, color: "white", borderRadius: 22, width: 84, height: 84, fontSize: 50, lineHeight: "82px", textAlign: "center" }}>{n.toLocaleString("ar-EG")}</div>
      <div style={{ background: BRAND.navy, color: "white", borderRadius: 26, padding: "8px 34px 16px", fontSize: 52, lineHeight: 1.4, whiteSpace: "nowrap" }}>{text}</div>
    </div>
  );
};

const Pin: React.FC<Tag & { len: number }> = ({ text, x, to = x, y, at = 0, red, len }) => {
  const f = useCurrentFrame(), k = ramp(f, at, at + 9, easeOut);
  return <div dir="rtl" style={{ position: "absolute", top: y, left: x + (to - x) * (f / len), transform: `translateX(-50%) scale(${.8 + .2 * k})`, opacity: k, background: red ? BRAND.red : BRAND.navy, color: "white", borderRadius: 24, padding: "6px 30px 14px", fontSize: 46, lineHeight: 1.4, whiteSpace: "nowrap", fontFamily: headingFont, fontWeight: 800 }}>{text}</div>;
};

const Title: React.FC<{ lines: string[]; from: number; top?: number }> = ({ lines, from, top = 222 }) => {
  const f = useCurrentFrame();
  return (
    <div dir="rtl" style={{ position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
      {lines.map((t, i) => {
        const k = from < 0 && i === 0 ? 1 : ramp(f, Math.max(0, from) + i * 34, Math.max(0, from) + 10 + i * 34, easeOut);
        return <div key={t} style={{ marginBottom: 14, opacity: k, transform: `translateY(${(1 - k) * -30}px)` }}><span style={{ display: "inline-block", background: i ? BRAND.red : BRAND.navy, color: "white", borderRadius: 34, padding: "10px 46px 20px", fontSize: i ? 66 : 84, lineHeight: 1.4 }}>{t}</span></div>;
      })}
    </div>
  );
};

const Ask: React.FC<{ text: string; from: number; size: number; top: number; red?: boolean }> = ({ text, from, size, top, red }) => {
  const k = ramp(useCurrentFrame(), from, from + 9, easeOut);
  return <div dir="rtl" style={{ position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800, opacity: k, transform: `scale(${.85 + .15 * k})` }}><span style={{ display: "inline-block", background: red ? BRAND.red : BRAND.navy, color: "white", borderRadius: 34, padding: "10px 44px 20px", fontSize: size, lineHeight: 1.4, whiteSpace: "nowrap" }}>{text}</span></div>;
};

const Quiz: React.FC<{ film: Film }> = ({ film: { dir, shots, clue } }) => {
  const f = useCurrentFrame(), back = [...shots].reverse(), hold = back.length * FLIP, k = ramp(f, hold, QUIZ, (x) => x), q = ramp(f, hold + 4, hold + 16, easeOut);
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {back.map((s, i) => <Sequence key={s.id} from={i * FLIP} durationInFrames={FLIP} layout="none"><Video src={staticFile(`reels/${dir}/${s.id}.mp4`)} trimBefore={Math.floor(s.len * .6)} muted style={{ width: 1080, height: 1920 }} /></Sequence>)}
      <Sequence from={hold} layout="none">
        <AbsoluteFill style={{ transform: `scale(${1 + .10 * k})` }}><Freeze frame={0}><Video src={staticFile(`reels/${dir}/${clue![0]}.mp4`)} trimBefore={clue![1]} muted style={{ width: 1080, height: 1920 }} /></Freeze></AbsoluteFill>
      </Sequence>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 48%, transparent 22%, ${BRAND.navy} 105%)`, opacity: .85 * q }} />
      <div style={{ position: "absolute", top: 640, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800, fontSize: 460, lineHeight: 1, color: "white", opacity: .92 * q, transform: `scale(${.6 + .4 * q + .03 * Math.sin(f / 7)})`, textShadow: "0 12px 60px rgba(0,0,0,.55)" }}>؟</div>
      <Ask text="في خطوة ناقصة" from={hold} size={92} top={222} />
      <Ask text="لقيتها؟ اكتبها في كومنت" from={hold + 36} size={66} top={1330} red />
    </AbsoluteFill>
  );
};

export const Steps: React.FC<{ film: FilmId; score: boolean }> = ({ film, score }) => {
  const { dir, hook, end, shots, clue, hookTop, endTop }: Film = FILMS[film];
  let at = 0, n = 0, last = "";
  return (
    <AbsoluteFill style={{ background: BRAND.navy }}>
      {shots.map((s) => {
        const from = at; at += s.len;
        if (s.name && s.name !== last) { n += 1; last = s.name; }
        return (
          <Sequence key={s.id} from={from} durationInFrames={s.len} layout="none">
            <Video src={staticFile(`reels/${dir}/${s.id}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
            {s.id === "hook" ? <Title lines={hook} from={-1} top={hookTop} /> : null}
            {s.id === "hook" && clue ? <Ask text="في خطوة ناقصة.. هتلاقيها؟" from={46} size={54} top={1430} /> : null}
            {s.id === "end" ? <Title lines={end} from={4} top={endTop} /> : null}
            {s.name ? <Name n={n} text={s.name} /> : null}
            {s.tags?.map((t) => <Pin key={t.text} {...t} len={s.len} />)}
          </Sequence>
        );
      })}
      {clue ? <Sequence from={at} durationInFrames={QUIZ} layout="none"><Quiz film={FILMS[film]} /></Sequence> : null}
      <Logo />
      {score ? <Audio src={staticFile(`music/${film}/score.mp3`)} /> : null}
      <Audio src={staticFile(`music/${film}/foley.mp3`)} volume={1.6} />
      <Audio src={staticFile(`music/${film}/voice.mp3`)} />
    </AbsoluteFill>
  );
};
