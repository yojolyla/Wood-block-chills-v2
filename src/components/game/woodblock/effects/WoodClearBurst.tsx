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
  // Cramped baby-block rattle:
  // tiny left/right shuffling only, almost no rotation, no squash, no scale pulse.
  const x = between(.62, 1.08) * Math.min(1.15, Math.max(.82, amp / 5.4));
  const r = between(.10, .34);
  const base = "scale(1.018)";

  if (type === "DOUBLE") {
    animateBlock(cell, [
      { transform: `translateX(0) rotate(0deg) ${base}` },
      { transform: `translateX(${x * dir}px) rotate(${r * dir}deg) ${base}` },
      { transform: `translateX(${-x * .78 * dir}px) rotate(${-r * .72 * dir}deg) ${base}` },
      { transform: `translateX(${x * .52 * dir}px) rotate(${r * .42 * dir}deg) ${base}` },
      { transform: `translateX(${-x * .26 * dir}px) rotate(${-r * .20 * dir}deg) ${base}` },
    ], between(125, 165), "linear");
    return;
  }

  if (type === "STUTTER") {
    animateBlock(cell, [
      { transform: `translateX(${-x * .18 * dir}px) rotate(0deg) ${base}` },
      { transform: `translateX(${x * .72 * dir}px) rotate(${r * .55 * dir}deg) ${base}` },
      { transform: `translateX(${-x * .62 * dir}px) rotate(${-r * .48 * dir}deg) ${base}` },
      { transform: `translateX(${x * .35 * dir}px) rotate(${r * .24 * dir}deg) ${base}` },
    ], between(110, 150), "linear");
    return;
  }

  if (type === "SOFT") {
    animateBlock(cell, [
      { transform: `translateX(${-x * .12 * dir}px) rotate(0deg) ${base}` },
      { transform: `translateX(${x * .48 * dir}px) rotate(${r * .28 * dir}deg) ${base}` },
      { transform: `translateX(${-x * .44 * dir}px) rotate(${-r * .24 * dir}deg) ${base}` },
      { transform: `translateX(${x * .20 * dir}px) rotate(0deg) ${base}` },
    ], between(130, 175), "linear");
    return;
  }

  animateBlock(cell, [
    { transform: `translateX(${-x * .16 * dir}px) rotate(0deg) ${base}` },
    { transform: `translateX(${x * .82 * dir}px) rotate(${r * .50 * dir}deg) ${base}` },
    { transform: `translateX(${-x * .72 * dir}px) rotate(${-r * .44 * dir}deg) ${base}` },
    { transform: `translateX(${x * .28 * dir}px) rotate(${r * .12 * dir}deg) ${base}` },
  ], between(120, 165), "linear");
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
          image: (cell.r + cell.c) % 2 === 0 ? woodBlockRed : woodBlockBrown,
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

    // Bind each effect motion to its rendered block before any animation starts.
    motions.forEach((motion, index) => {
      motion.el = blocks[index] || null;
    });

    let alive = true;
    let exploded = false;
    const timers: number[] = [];
    const later = (fn: () => void, ms: number) => {
      const id = window.setTimeout(fn, ms);
      timers.push(id);
      return id;
    };
    const started = performance.now();
    let schedulerRaf = 0;

    motions.forEach((motion, index) => {
      const cell = motion.el;
      if (!cell) return;

      let dir = Math.random() < .5 ? -1 : 1;
      const amp = between(4.4, 6.2);

      const rattle = () => {
        if (!alive || exploded) return;

        // Mostly alternate sides, with small irregular exceptions.
        if (Math.random() < .82) dir *= -1;
        const personality = pick<Personality>(["LEAN", "LEAN", "DOUBLE", "STUTTER", "SOFT"]);
        playPersonality(cell, personality, dir, amp * between(.86, 1.08));

        // Next move begins before the previous one can look "finished":
        // no visible rigid pause before explosion.
        later(rattle, between(88, 124));
      };

      later(rattle, between(0, 42) + (index % 5) * 3);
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

        const liveTransform = getComputedStyle(cell).transform;
        let preX = 0;
        if (liveTransform && liveTransform !== "none") {
          try { preX = new DOMMatrixReadOnly(liveTransform).m41; } catch {}
        }

        cell.getAnimations().forEach((animation) => animation.cancel());
        cell.style.setProperty("--pre-x", `${preX}px`);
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
