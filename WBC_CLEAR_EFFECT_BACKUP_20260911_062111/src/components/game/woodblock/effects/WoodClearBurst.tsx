import { useEffect, useMemo, useRef } from "react";
import type { CSSProperties } from "react";
import woodBlockRed from "../../../../assets/ui/wood_block_red_game_source.png";
import woodBlockBrown from "../../../../assets/ui/wood_block_brown_original_clean_alpha.png";
import {
  WOOD_CLEAR_BURST_MS,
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

type HitFrame = { t: number; x: number; r: number };
type Motion = Cell & {
  id: string;
  image: string;
  el: HTMLElement | null;
  busy: boolean;
  lastDir: number;
  nextHit: number;
  angle: number;
  distance: number;
  popX: number;
  popY: number;
  popR: number;
};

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

// ===== SECTION 1: APPROVED WAGGLE =====
function getHitFrames(type: string, x: number, angle: number, dir: number): HitFrame[] {
  if (type === "KICK") {
    return [
      { t: 0, x: 0, r: 0 },
      { t: 27, x, r: angle * dir },
      { t: 61, x: -x * .42, r: -angle * .44 * dir },
      { t: 94, x: 0, r: 0 },
    ];
  }

  if (type === "DOUBLE") {
    return [
      { t: 0, x: 0, r: 0 },
      { t: 22, x, r: angle * dir },
      { t: 48, x: -x * .48, r: -angle * .46 * dir },
      { t: 72, x: x * .88, r: angle * .82 * dir },
      { t: 100, x: -x * .22, r: -angle * .20 * dir },
      { t: 122, x: 0, r: 0 },
    ];
  }

  if (type === "WOBBLE") {
    return [
      { t: 0, x: 0, r: 0 },
      { t: 25, x: x * .90, r: angle * .88 * dir },
      { t: 56, x: -x * .82, r: -angle * .72 * dir },
      { t: 83, x: x * .42, r: angle * .36 * dir },
      { t: 108, x: 0, r: 0 },
    ];
  }

  if (type === "BUMP") {
    return [
      { t: 0, x: 0, r: 0 },
      { t: 20, x: x * 1.12, r: angle * 1.08 * dir },
      { t: 50, x: -x * .68, r: -angle * .58 * dir },
      { t: 82, x: 0, r: 0 },
    ];
  }

  return [
    { t: 0, x: 0, r: 0 },
    { t: 17, x: x * .75, r: angle * .72 * dir },
    { t: 35, x: -x * .70, r: -angle * .68 * dir },
    { t: 54, x: x * .54, r: angle * .50 * dir },
    { t: 73, x: -x * .38, r: -angle * .36 * dir },
    { t: 92, x: 0, r: 0 },
  ];
}

function runHit(
  motion: Motion,
  control: { alive: boolean; phase: "waggle" | "explode" },
) {
  const cell = motion.el;
  if (!cell) {
    motion.busy = false;
    return;
  }

  const type = pick(["KICK", "KICK", "DOUBLE", "WOBBLE", "BUMP", "SNAP"]);
  let dir = Math.random() < .5 ? -1 : 1;
  if (Math.random() < .65) dir = -motion.lastDir;
  motion.lastDir = dir;

  const angle = between(6.8, 10.2);
  const x = between(1.25, 2.05) * dir;
  const frames = getHitFrames(type, x, angle, dir);
  const start = performance.now();

  const animate = (now: number) => {
    if (!control.alive || control.phase !== "waggle") return;

    const elapsed = now - start;
    let a = frames[0];
    let b = frames[frames.length - 1];

    for (let i = 0; i < frames.length - 1; i++) {
      if (elapsed >= frames[i].t && elapsed <= frames[i + 1].t) {
        a = frames[i];
        b = frames[i + 1];
        break;
      }
    }

    const span = Math.max(1, b.t - a.t);
    let p = (elapsed - a.t) / span;
    p = Math.max(0, Math.min(1, p));
    const eased = 1 - Math.pow(1 - p, 2.4);
    const currentX = a.x + (b.x - a.x) * eased;
    const currentR = a.r + (b.r - a.r) * eased;

    cell.style.transform = `translateX(${currentX}px) rotate(${currentR}deg)`;

    if (elapsed < frames[frames.length - 1].t) {
      requestAnimationFrame(animate);
    } else {
      motion.busy = false;
    }
  };

  requestAnimationFrame(animate);
}

// ===== SECTION 2: EFFECT CONTROLLER =====
export default function WoodClearBurst({ cells, eventId, onExplode }: Props) {
  const rootRef = useRef<HTMLDivElement>(null);
  const onExplodeRef = useRef(onExplode);
  onExplodeRef.current = onExplode;

  const motions = useMemo<Motion[]>(
    () =>
      cells.map((cell) => {
        const angle = between(0, Math.PI * 2);
        const distance = between(130, 205);

        return {
          ...cell,
          id: `${eventId}-${cell.r}-${cell.c}`,
          image: Math.random() < .28 ? woodBlockRed : woodBlockBrown,
          el: null,
          busy: false,
          lastDir: Math.random() < .5 ? -1 : 1,
          nextHit: between(0, 55),
          angle,
          distance,
          popX: Math.cos(angle) * distance,
          popY: Math.sin(angle) * distance,
          popR: (Math.random() < .5 ? -1 : 1) * between(160, 340),
        };
      }),
    [cells, eventId],
  );

  useEffect(() => {
    const root = rootRef.current;
    if (!root || !motions.length) return;

    const blocks = Array.from(
      root.querySelectorAll<HTMLElement>(".wcb-final-block"),
    );

    motions.forEach((motion, index) => {
      motion.el = blocks[index] || null;
    });

    const control: { alive: boolean; phase: "waggle" | "explode" } = {
      alive: true,
      phase: "waggle",
    };

    const started = performance.now();
    let schedulerRaf = 0;
    let exploded = false;

    // ===== SECTION 3: EXACT EXPLOSION MOMENT =====
    const explode = () => {
      if (exploded || !control.alive) return;
      exploded = true;
      control.phase = "explode";

      // Final approved rule:
      // 900ms WAGGLE -> immediate POP.
      // Do NOT preserve or continue the last waggle pose.
      motions.forEach((motion) => {
        const cell = motion.el;
        if (!cell) return;

        cell.style.transform = "";
        cell.style.setProperty("--pop-x", `${motion.popX}px`);
        cell.style.setProperty("--pop-y", `${motion.popY}px`);
        cell.style.setProperty("--pop-r", `${motion.popR}deg`);
        cell.classList.add("wcb-final-popping");
      });

      // Clear SFX fires from the exact explosion event.
      onExplodeRef.current?.(getClearStrength(cells));
    };

    const scheduler = (now: number) => {
      if (!control.alive) return;

      const elapsed = now - started;

      motions.forEach((motion) => {
        if (
          !motion.busy &&
          elapsed >= motion.nextHit &&
          elapsed < WOOD_CLEAR_WAGGLE_MS
        ) {
          motion.busy = true;
          runHit(motion, control);

          let gap = between(30, 105);
          if (Math.random() < .38) gap = between(14, 48);
          if (Math.random() < .13) gap = between(105, 155);
          motion.nextHit = elapsed + gap;
        }
      });

      if (elapsed < WOOD_CLEAR_WAGGLE_MS) {
        schedulerRaf = requestAnimationFrame(scheduler);
      } else {
        explode();
      }
    };

    schedulerRaf = requestAnimationFrame(scheduler);

    return () => {
      control.alive = false;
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

          {/* ===== SECTION 4: GOLD / WOOD DUST ===== */}
          <div className="wcb-final-dust" aria-hidden="true">
            {Array.from({ length: 12 }, (_, dustIndex) => {
              const spread = (Math.random() - .5) * .38;
              const dustAngle = motion.angle + spread;
              const distanceScale = between(.58, .92);
              const lag = between(18, 85);
              const detach = Math.random() < .30;
              const drift = detach ? between(-28, 28) : between(-8, 8);
              const size = between(.8, 2.6);

              return (
                <i
                  key={dustIndex}
                  style={
                    {
                      "--dust-x": `${Math.cos(dustAngle) * motion.distance * distanceScale}px`,
                      "--dust-y": `${Math.sin(dustAngle) * motion.distance * distanceScale}px`,
                      "--dust-lag": `${lag}ms`,
                      "--dust-drift": `${drift}px`,
                      "--dust-size": `${size}px`,
                      "--dust-alpha": between(.35, .88),
                    } as CSSProperties
                  }
                />
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
