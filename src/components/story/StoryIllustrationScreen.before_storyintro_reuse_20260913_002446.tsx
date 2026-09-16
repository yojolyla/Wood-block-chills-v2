import { useEffect, useState } from "react";
import type { StoryChapter } from "./storyData";

type Props = {
  chapter: StoryChapter;
  onContinue: () => void;
};

export default function StoryIllustrationScreen({ chapter, onContinue }: Props) {
  const [phase, setPhase] = useState(0);
  const isBottomLeftChapter = chapter.id === 2 || chapter.id === 3;

  useEffect(() => {
    setPhase(0);

    const timers = [
      window.setTimeout(() => setPhase(1), 450),
      window.setTimeout(() => setPhase(2), 1200),
      window.setTimeout(() => setPhase(3), 2150),
      window.setTimeout(() => setPhase(4), 3650),
    ];

    return () => timers.forEach(window.clearTimeout);
  }, [chapter.id]);

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 10002,
        overflow: "hidden",
        background: "#000",
      }}
    >
      <img
        src={chapter.image}
        alt={chapter.title}
        draggable={false}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
        }}
      />

      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(180deg, rgba(0,0,0,.16) 0%, transparent 38%, rgba(0,0,0,.78) 100%)",
          pointerEvents: "none",
        }}
      />

      <div
        style={{
          position: "absolute",
          left: "7%",
          right: isBottomLeftChapter ? "auto" : "7%",
          bottom: isBottomLeftChapter ? "6.5%" : "7%",
          width: isBottomLeftChapter ? "58%" : "auto",
          textAlign: isBottomLeftChapter ? "left" : "center",
          color: "#fff",
          fontFamily: '"Noto Serif KR", "Apple SD Gothic Neo", Georgia, serif',
          textShadow: "0 2px 14px rgba(0,0,0,.92)",
        }}
      >
        <h2
          style={{
            margin: "0 0 18px",
            fontSize: "clamp(24px,4.2vw,44px)",
            letterSpacing: ".12em",
            opacity: phase >= 1 ? 1 : 0,
            transform: phase >= 1 ? "translateY(0)" : "translateY(12px)",
            transition: "opacity 700ms ease, transform 700ms ease",
          }}
        >
          {chapter.title}
        </h2>

        <div
          style={{
            maxWidth: isBottomLeftChapter ? 610 : 760,
            margin: isBottomLeftChapter ? "0" : "0 auto",
            fontSize: "clamp(16px,2.4vw,24px)",
            lineHeight: 1.75,
          }}
        >
          {chapter.lines.map((line, index) => (
            <p
              key={`${chapter.id}-${index}`}
              style={{
                margin: "6px 0",
                opacity: phase >= Math.min(3, index + 2) ? 1 : 0,
                transform:
                  phase >= Math.min(3, index + 2)
                    ? "translateY(0)"
                    : "translateY(10px)",
                transition: "opacity 700ms ease, transform 700ms ease",
              }}
            >
              {line}
            </p>
          ))}
        </div>

        {chapter.epilogue && (
          <p
            style={{
              margin: "28px 0 0",
              fontSize: "clamp(15px,2.1vw,21px)",
              lineHeight: 1.7,
              opacity: phase >= 4 ? 1 : 0,
              transform: phase >= 4 ? "translateY(0)" : "translateY(10px)",
              transition: "opacity 900ms ease, transform 900ms ease",
            }}
          >
            {chapter.epilogue}
          </p>
        )}

        <button
          type="button"
          onClick={onContinue}
          style={{
            marginTop: 22,
            padding: "11px 24px",
            borderRadius: 999,
            border: "1px solid rgba(255,255,255,.38)",
            background: "rgba(0,0,0,.28)",
            color: "#fff",
            font: "inherit",
            cursor: "pointer",
            opacity: phase >= 1 ? 1 : 0,
            transition: "opacity 500ms ease",
          }}
        >
          Continue
        </button>
      </div>
    </div>
  );
}
