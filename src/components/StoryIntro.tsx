import { useEffect, useState } from "react";

type Props = {
  image: string;
  title: string;
  lines: string[];
  onContinue: () => void;
};

export default function StoryIntro({
  image,
  title,
  lines,
  onContinue,
}: Props) {
  const [visibleLines, setVisibleLines] = useState(0);
  const [showContinue, setShowContinue] = useState(false);

  useEffect(() => {
    setVisibleLines(0);
    setShowContinue(false);

    let current = 0;

    const timer = window.setInterval(() => {
      current += 1;
      setVisibleLines(current);

      if (current >= lines.length) {
        window.clearInterval(timer);
        window.setTimeout(() => setShowContinue(true), 900);
      }
    }, 1400);

    return () => window.clearInterval(timer);
  }, [lines]);

  return (
    <div className="story-intro">
      <img
        src={image}
        alt=""
        className="story-intro-image"
        draggable={false}
      />

      <div className="story-intro-text">
        <div className="story-intro-title">{title}</div>

        {lines.map((line, index) => (
          <div
            key={index}
            className={
              index < visibleLines
                ? "story-intro-line story-line-visible"
                : "story-intro-line"
            }
          >
            {line || "\u00A0"}
          </div>
        ))}
      </div>

      {showContinue && (
        <button
          className="story-intro-continue"
          onClick={onContinue}
        >
          Continue ›
        </button>
      )}
    </div>
  );
}
