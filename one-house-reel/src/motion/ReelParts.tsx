import { Img, staticFile } from "remotion";
import { backOut, easeOut, ramp } from "../cues";
import { BRAND, headingFont } from "../theme";

// Pieces shared by the 3D reels.
export const Logo: React.FC = () => (
  <div style={{ position: "absolute", top: 70, left: 0, right: 0, textAlign: "center" }}>
    <span style={{ display: "inline-block", background: "white", borderRadius: 26, padding: "14px 24px 8px" }}><Img src={staticFile("brand/logo-color.png")} style={{ height: 88 }} /></span>
  </div>
);

// A numbered navy label, and under it the verdict when the voice reaches it.
export const Tag: React.FC<{ f: number; n?: string; text: string; says?: string; at?: number; color?: string }> = ({ f, n, text, says, at = 40, color = "white" }) => {
  const up = ramp(f, 0, 9, easeOut);
  const k = ramp(f, at, at + 9, backOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 230, left: 40, right: 40, display: "flex", flexDirection: "column", alignItems: "center", gap: 18, fontFamily: headingFont, fontWeight: 800 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 24, background: BRAND.navy, borderRadius: 34, padding: n ? "20px 38px 24px 28px" : "20px 44px 26px", opacity: up, transform: `translateY(${(1 - up) * -60}px)` }}>
        {n ? <div style={{ width: 92, height: 92, borderRadius: 26, background: BRAND.red, color: "white", fontSize: 62, lineHeight: "92px", textAlign: "center", flex: "none" }}>{n}</div> : null}
        <div style={{ color: "white", fontSize: 60, lineHeight: 1.4, whiteSpace: "nowrap" }}>{text}</div>
      </div>
      {says ? <div style={{ background: color, color: color === "white" ? BRAND.navy : "white", borderRadius: 30, padding: "10px 40px 18px", fontSize: 58, lineHeight: 1.4, opacity: Math.min(1, k), transform: `scale(${0.7 + 0.3 * k})` }}>{says}</div> : null}
    </div>
  );
};

// Two big lines for openings and closings: a navy one, then a red one when the voice reaches it.
export const Big: React.FC<{ f: number; first: string; second: string; at: number; size?: number; from?: number }> = ({ f, first, second, at, size = 88, from = 0 }) => {
  const a = from < 0 ? 1 : ramp(f, from, from + 10, easeOut);
  const b = ramp(f, at, at + 10, backOut);
  return (
    <div dir="rtl" style={{ position: "absolute", top: 222, left: 0, right: 0, textAlign: "center", fontFamily: headingFont, fontWeight: 800 }}>
      <div style={{ display: "inline-block", background: BRAND.navy, color: "white", borderRadius: 38, padding: "14px 52px 26px", fontSize: size, lineHeight: 1.4, opacity: a, transform: `translateY(${(1 - a) * -40}px)` }}>{first}</div>
      <div style={{ marginTop: 14 }}>
        <span style={{ display: "inline-block", background: BRAND.red, color: "white", borderRadius: 32, padding: "8px 44px 18px", fontSize: size * 0.8, lineHeight: 1.4, opacity: Math.min(1, b), transform: `scale(${0.7 + 0.3 * b})` }}>{second}</span>
      </div>
    </div>
  );
};
