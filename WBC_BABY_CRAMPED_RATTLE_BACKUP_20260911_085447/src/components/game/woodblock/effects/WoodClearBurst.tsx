import { useEffect, useMemo, useRef } from "react";
import type { CSSProperties } from "react";
import woodBlockRed from "../../../../assets/ui/wood_block_red_game_source.png";
import woodBlockBrown from "../../../../assets/ui/wood_block_brown_original_clean_alpha.png";
import {
  WOOD_CLEAR_WAGGLE_MS,
  WOOD_CLEAR_POP_MS,
} from "./woodClearBurstConfig";
import "./WoodClearBurst.css";

type Cell = { r: number; c: number };
type Props = {
  cells: Cell[];
  eventId: number;
  onExplode?: (strength: number) => void;
};

type Motion = Cell & {
  id: string;
  image: string;
  el: HTMLElement | null;
  angle: number;
  distance: number;
  popX: number;
  popY: number;
  popR: number;
};

type Personality = "LEAN" | "DOUBLE" | "STUTTER" | "SOFT";

const between = (a: number, b: number) => a + Math.random() * (b - a);
const pick = <T,>(array: T[]) => array[Math.floor(Math.random() * array.length)];

function getClearStrength(cells: Cell[]) {
  const rows = new Map<number, number>();
  const cols = new Map<number, number>();

  cells.forEach(({ r, c }) => {
    rows.set(r, (rows.get(r) || 0) + 1);
    cols.set(c, (cols.get(c) || 0) + 1);
  });

  const linesCleared =
    [...rows.values()].filter((n) => n === 10).length +
    [...cols.values()].filter((n) => n === 10).length;

  return Math.min(2, 0.7 + linesCleared * 0.35);
}

function animateBlock(
  cell: HTMLElement,
  frames: Keyframe[],
  duration: number,
  easing = "cubic-bezier(.20,.72,.24,1)",
) {
  cell.animate(frames, { duration, easing });
}

function playPersonality(cell: HTMLElement, type: Personality, dir: number, amp: number) {
  // Tight wooden rattle: keep the original board spacing visually closed,
  // but allow tiny irregular contact-like movement inside that cramped space.
  const r = Math.min(4.2, Math.max(2.2, amp * .58));
  const x = between(.22, .58);

  if (type === "LEAN") {
    animateBlock(cell, [
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
      { transform: `translateX(${x * dir}px) rotate(${r * .62 * dir}deg) scale(1.025)` },
      { transform: `translateX(${-x * .42 * dir}px) rotate(${-r * .28 * dir}deg) scale(1.022)` },
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
    ], between(205, 290), "cubic-bezier(.18,.76,.22,1)");
    return;
  }

  if (type === "DOUBLE") {
    animateBlock(cell, [
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
      { transform: `translateX(${x * dir}px) rotate(${r * .72 * dir}deg) scale(1.027)` },
      { transform: `translateX(${-x * .50 * dir}px) rotate(${-r * .34 * dir}deg) scale(1.022)` },
      { transform: `translateX(${x * .56 * dir}px) rotate(${r * .42 * dir}deg) scale(1.025)` },
      { transform: `translateX(${-x * .18 * dir}px) rotate(${-r * .12 * dir}deg) scale(1.020)` },
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
    ], between(255, 345));
    return;
  }

  if (type === "STUTTER") {
    animateBlock(cell, [
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
      { transform: `translateX(${x * .45 * dir}px) rotate(${r * .34 * dir}deg) scale(1.023)` },
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
      { transform: `translateX(${-x * .38 * dir}px) rotate(${-r * .26 * dir}deg) scale(1.022)` },
      { transform: "translateX(0) rotate(0deg) scale(1.018)" },
    ], between(285, 390), "cubic-bezier(.16,.78,.22,1)");
    return;
  }

  animateBlock(cell, [
    { transform: "translateX(0) rotate(0deg) scale(1.018)" },
    { transform: `translateX(${x * .28 * dir}px) rotate(${r * .22 * dir}deg) scale(1.022)` },
    { transform: `translateX(${-x * .16 * dir}px) rotate(${-r * .10 * dir}deg) scale(1.020)` },
    { transform: "translateX(0) rotate(0deg) scale(1.018)" },
  ], between(140, 205));
}
function spawnGoldDust(x: number, y: number) {
  const particle = document.createElement("i");
  const tiny = Math.random() < .72;
  const width = tiny ? between(.6, 2.2) : between(2.5, 8.5);
  const height = width * between(.42, 1.5);
  const angle = between(0, Math.PI * 2);
  const distance = between(28, 120);
  const lifetime = between(1500, 3600);

  particle.className = `wcb-final-free-dust${Math.random() < .11 ? " wcb-final-free-glint" : ""}`;
  particle.style.setProperty("--dust-left", `${x}px`);
  particle.style.setProperty("--dust-top", `${y}px`);
  particle.style.setProperty("--dust-w", `${width}px`);
  particle.style.setProperty("--dust-h", `${height}px`);
  particle.style.setProperty("--dust-radius", `${Math.random() < .8 ? between(0, .7) : between(1, 2.2)}px`);
  particle.style.setProperty("--dust-x", `${Math.cos(angle) * distance}px`);
  particle.style.setProperty("--dust-y", `${Math.sin(angle) * distance + between(-26, 10)}px`);
  particle.style.setProperty("--dust-float-x", `${between(-18, 18)}px`);
  particle.style.setProperty("--dust-float-y", `${between(-42, -8)}px`);
  particle.style.setProperty("--dust-r0", `${between(-100, 100)}deg`);
  particle.style.setProperty("--dust-spin", `${between(-150, 150)}deg`);
  particle.style.setProperty("--dust-life", `${lifetime}ms`);
  particle.style.setProperty("--dust-alpha", `${between(.28, .86)}`);
  particle.style.setProperty("--dust-glow", `${between(2, 10)}px`);
  particle.style.setProperty("--dust-glow-alpha", `${between(.16, .58)}`);
  particle.style.setProperty("--dust-glint-delay", `${between(180, 1900)}ms`);

  document.body.appendChild(particle);
  window.setTimeout(() => particle.remove(), lifetime + 180);
}

export default function WoodClearBurst({ cells, eventId, onExplode }: Props) {
  const rootRef = useRef<HTMLDivElement>(null);
  const onExplodeRef = useRef(onExplode);
  onExplodeRef.current = onExplode;

  const motions = useMemo<Motion[]>(
    () =>
      cells.map((cell) => {
        const angle = between(0, Math.PI * 2);
        const distance = between(105, 185);

        return {
          ...cell,
          id: `${eventId}-${cell.r}-${cell.c}`,
          image: Math.random() < .28 ? woodBlockRed : woodBlockBrown,
          el: null,
          angle,
          distance,
          popX: Math.cos(angle) * distance,
          popY: Math.sin(angle) * distance,
          popR: (Math.random() < .5 ? -1 : 1) * between(150, 330),
        };
      }),
    [cells, eventId],
  );

  useEffect(() => {
    const root = rootRef.current;
    if (!root || !motions.length) return;

    const blocks = Array.from(root.querySelectorAll<HTMLElement>(".wcb-final-block"));
    motions.forEach((motion, index) => {
      motion.el = blocks[index] || null;
    });

    let alive = true;
    let exploded = false;
    let schedulerRaf = 0;
    const timers: number[] = [];
    const started = performance.now();

    const later = (fn: () => void, ms: number) => {
      const id = window.setTimeout(() => {
        if (alive && !exploded) fn();
      }, ms);
      timers.push(id);
    };

    motions.forEach((motion, index) => {
      const cell = motion.el;
      if (!cell) return;

      const dir = Math.random() < .5 ? -1 : 1;
      const amp = between(3.8, 7.4);
      const personality = pick<Personality>(["LEAN", "LEAN", "DOUBLE", "STUTTER", "SOFT"]);
      const first = between(20, 170) + (index % 8) * between(0, 6);

      later(() => playPersonality(cell, personality, dir, amp), first);

      if (Math.random() < .62) {
        later(() => {
          const secondDir = Math.random() < .7 ? -dir : dir;
          const secondAmp = amp * between(.45, .78);
          playPersonality(cell, Math.random() < .45 ? "SOFT" : "LEAN", secondDir, secondAmp);
        }, between(410, 650));
      }

      if (Math.random() < .26) {
        later(
          () => playPersonality(cell, "SOFT", Math.random() < .5 ? -1 : 1, amp * between(.28, .5)),
          between(700, 820),
        );
      }
    });

    const explode = () => {
      if (exploded || !alive) return;
      exploded = true;

      motions.forEach((motion) => {
        const cell = motion.el;
        if (!cell) return;

        const rect = cell.getBoundingClientRect();
        const centerX = rect.left + rect.width / 2;
        const centerY = rect.top + rect.height / 2;

        cell.getAnimations().forEach((animation) => animation.cancel());
        cell.style.transform = "";
        cell.style.setProperty("--pop-x", `${motion.popX}px`);
        cell.style.setProperty("--pop-y", `${motion.popY}px`);
        cell.style.setProperty("--pop-r", `${motion.popR}deg`);
        cell.classList.add("wcb-final-popping");

        const dustCount = Math.floor(between(8, 16));
        for (let i = 0; i < dustCount; i++) spawnGoldDust(centerX, centerY);
      });

      onExplodeRef.current?.(getClearStrength(cells));
    };

    const scheduler = (now: number) => {
      if (!alive || exploded) return;
      if (now - started >= WOOD_CLEAR_WAGGLE_MS) {
        explode();
        return;
      }
      schedulerRaf = requestAnimationFrame(scheduler);
    };

    schedulerRaf = requestAnimationFrame(scheduler);

    return () => {
      alive = false;
      timers.forEach(window.clearTimeout);
      cancelAnimationFrame(schedulerRaf);
    };
  }, [motions, cells]);

  if (!cells.length) return null;

  return (
    <div ref={rootRef} className="wcb-final" aria-hidden="true">
      {motions.map((motion) => (
        <div
          key={motion.id}
          className="wcb-final-block"
          style={
            {
              left: `${motion.c * 10}%`,
              top: `${motion.r * 10}%`,
              "--pop-ms": `${WOOD_CLEAR_POP_MS}ms`,
            } as CSSProperties
          }
        >
          <img src={motion.image} draggable={false} />
        </div>
      ))}
    </div>
  );
}
