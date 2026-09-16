import { useEffect, useMemo, useState } from "react";
import fragmentImage from "../../assets/ui/WBC_Key_Fragment_Single.png";
import "./FragmentRewardOverlay.css";

type Props = { count: number; onDone: () => void };

const DISPLAY_MS = 2300;

export default function FragmentRewardOverlay({ count, onDone }: Props) {
  const [phase, setPhase] = useState<"enter" | "hold" | "fly" | "finish">("enter");

  const particles = useMemo(
    () => Array.from({ length: 26 }, (_, i) => ({
      id: i,
      left: 40 + ((i * 37) % 21) - 10,
      top: 46 + ((i * 23) % 17) - 8,
      delay: (i % 7) * 70,
      size: 4 + (i % 5) * 2,
      dx: ((i * 47) % 220) - 110,
      dy: -70 - ((i * 31) % 170),
    })),
    [],
  );

  const petals = useMemo(
    () => Array.from({ length: 12 }, (_, i) => ({
      id: i,
      left: 30 + ((i * 17) % 40),
      delay: (i % 6) * 95,
      drift: ((i * 29) % 160) - 80,
    })),
    [],
  );

  useEffect(() => {
    const hold = window.setTimeout(() => setPhase("hold"), 180);
    const fly = window.setTimeout(() => setPhase("fly"), 1420);
    const finish = window.setTimeout(() => setPhase("finish"), 2080);
    const done = window.setTimeout(onDone, DISPLAY_MS);
    return () => {
      window.clearTimeout(hold);
      window.clearTimeout(fly);
      window.clearTimeout(finish);
      window.clearTimeout(done);
    };
  }, [onDone]);

  return (
    <div className={`wbc-fragment-reward phase-${phase}`} aria-live="polite">
      <div className="wbc-fragment-vignette" />
      <div className="wbc-fragment-mist mist-a" />
      <div className="wbc-fragment-mist mist-b" />

      {particles.map((p) => (
        <i
          key={`spark-${p.id}`}
          className="wbc-fragment-spark"
          style={{
            left: `${p.left}%`,
            top: `${p.top}%`,
            width: p.size,
            height: p.size,
            animationDelay: `${p.delay}ms`,
            ["--fx" as never]: `${p.dx}px`,
            ["--fy" as never]: `${p.dy}px`,
          }}
        />
      ))}

      {petals.map((p) => (
        <i
          key={`petal-${p.id}`}
          className="wbc-fragment-petal"
          style={{
            left: `${p.left}%`,
            animationDelay: `${p.delay}ms`,
            ["--petal-drift" as never]: `${p.drift}px`,
          }}
        />
      ))}

      <div className="wbc-fragment-halo halo-outer" />
      <div className="wbc-fragment-halo halo-inner" />

      <div className="wbc-fragment-jewel-wrap">
        <img src={fragmentImage} alt="" className="wbc-fragment-jewel" draggable={false} />
        <div className="wbc-fragment-glint glint-a" />
        <div className="wbc-fragment-glint glint-b" />
      </div>

      <div className="wbc-fragment-copy">
        <strong>KEY FRAGMENT +1</strong>
        <span>{Math.min(count, 5)} / 5</span>
        <em>ANOTHER PIECE OF THE STORY</em>
      </div>

      <div className="wbc-fragment-trail" />

      <div className="wbc-fragment-target">
        <img src={fragmentImage} alt="" draggable={false} />
        <b>{count}</b>
      </div>
    </div>
  );
}
