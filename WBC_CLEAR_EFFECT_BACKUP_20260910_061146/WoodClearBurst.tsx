import { useEffect, useMemo, useRef } from "react";
import woodBlockRed from "../../../../assets/ui/wood_block_red_game_source.png";
import woodBlockBrown from "../../../../assets/ui/wood_block_brown_original_clean_alpha.png";
import { WOOD_CLEAR_BURST_MS, WOOD_CLEAR_PRESSURE_MS, WOOD_CLEAR_HOLD_MS, WOOD_CLEAR_FLIGHT_MS } from "./woodClearBurstConfig";
import "./WoodClearBurst.css";

type Cell = { r: number; c: number };
type Props = { cells: Cell[]; eventId: number };
type Motion = Cell & {
  id: string; image: string; angle: number; distance: number; gravity: number; rotation: number;
  phase1: number; phase2: number; phase3: number; rowCompression: number; colCompression: number;
};

const LOCKED_ANGLES = [-164, -143, -122, -102, -78, -57, -36, -17];
const TAU = Math.PI * 2;

function hash32(n: number) {
  n |= 0; n = Math.imul(n ^ (n >>> 16), 0x45d9f3b); n = Math.imul(n ^ (n >>> 16), 0x45d9f3b);
  return (n ^ (n >>> 16)) >>> 0;
}
function unit(seed: number) { return hash32(seed) / 4294967295; }
function range(seed: number, a: number, b: number) { return a + unit(seed) * (b - a); }
function flightU(raw: number) {
  const r = Math.max(0, Math.min(1, raw)); const k = 4.9;
  return (1 - Math.exp(-k * r)) / (1 - Math.exp(-k));
}

export default function WoodClearBurst({ cells, eventId }: Props) {
  const rootRef = useRef<HTMLDivElement>(null);
  const motions = useMemo<Motion[]>(() => {
    const rowCounts = new Map<number, number>(), colCounts = new Map<number, number>();
    cells.forEach(({r,c}) => { rowCounts.set(r,(rowCounts.get(r)||0)+1); colCounts.set(c,(colCounts.get(c)||0)+1); });
    const fullRows = new Set([...rowCounts].filter(([,n]) => n === 10).map(([v]) => v));
    const fullCols = new Set([...colCounts].filter(([,n]) => n === 10).map(([v]) => v));
    return cells.map((cell, i) => {
      const seed = hash32((eventId & 0xffffffff) ^ (cell.r * 73856093) ^ (cell.c * 19349663));
      const angleDeg = LOCKED_ANGLES[hash32(seed + 17) % LOCKED_ANGLES.length];
      return {
        ...cell, id:`${eventId}-${cell.r}-${cell.c}`, image: unit(seed+3) < .28 ? woodBlockRed : woodBlockBrown,
        angle: angleDeg * Math.PI / 180,
        distance: range(seed+5,530,665), gravity: range(seed+7,235,295), rotation: range(seed+11,-235,235),
        phase1:range(seed+13,0,TAU), phase2:range(seed+19,0,TAU), phase3:range(seed+23,0,TAU),
        // V32: 4px original gap -> 2px target gap. Whole line compresses toward its center.
        rowCompression: fullRows.has(cell.r) ? -(cell.c - 4.5) * 2 : 0,
        colCompression: fullCols.has(cell.c) ? -(cell.r - 4.5) * 2 : 0,
      };
    });
  }, [cells,eventId]);

  useEffect(() => {
    const root = rootRef.current; if (!root || !motions.length) return;
    const els = Array.from(root.querySelectorAll<HTMLElement>(".wcb32-block"));
    const dust = Array.from(root.querySelectorAll<HTMLElement>(".wcb32-dust"));
    const rings = Array.from(root.querySelectorAll<HTMLElement>(".wcb32-ring"));
    const shards = Array.from(root.querySelectorAll<HTMLElement>(".wcb32-shard"));
    const started = performance.now(); let raf = 0;
    const tick = (now:number) => {
      const t = Math.min(WOOD_CLEAR_BURST_MS, now-started);
      const pressureEnd = WOOD_CLEAR_PRESSURE_MS;
      const burstStart = WOOD_CLEAR_PRESSURE_MS + WOOD_CLEAR_HOLD_MS;
      motions.forEach((m,i) => {
        const el=els[i]; if(!el) return;
        let x=m.rowCompression, y=m.colCompression, rot=0, opacity=1;
        if(t < pressureEnd){
          const p=t/pressureEnd;
          const ramp=Math.pow(p,.82), chaos=Math.max(0,(p-.88)/.12);
          // independent collision/rattle; horizontal jitter is hard-clamped to V32 ±0.75px.
          const jx=Math.max(-.75,Math.min(.75,(Math.sin(t*.031+m.phase1)*.42+Math.sin(t*.071+m.phase2)*.28)*ramp));
          const jy=(Math.sin(t*.026+m.phase2)*3.2+Math.sin(t*.061+m.phase3)*2.2+Math.sin(t*.119+m.phase1)*1.1)*ramp;
          x=m.rowCompression*ramp+jx; y=m.colCompression*ramp+Math.max(-6.5,Math.min(6.5,jy));
          if(chaos>0){ x+=Math.sin(t*.22+m.phase3)*.22*chaos; y+=Math.sin(t*.31+m.phase1)*1.1*chaos; }
          rot=Math.sin(t*.019+m.phase3)*.45*ramp;
        } else if(t < burstStart){ x=m.rowCompression; y=m.colCompression; }
        else {
          const raw=(t-burstStart)/WOOD_CLEAR_FLIGHT_MS, u=flightU(raw);
          x=Math.cos(m.angle)*m.distance*u; y=Math.sin(m.angle)*m.distance*u+m.gravity*u*u; rot=m.rotation*u;
          opacity=raw<.82?1:Math.max(0,1-(raw-.82)/.18);
        }
        el.style.transform=`translate3d(${x}px,${y}px,0) rotate(${rot}deg)`; el.style.opacity=String(opacity);
      });
      const raw=(t-burstStart)/WOOD_CLEAR_FLIGHT_MS;
      const u=flightU(raw);
      rings.forEach((el,i)=>{ const active=raw>=0&&raw<.07; const q=Math.max(0,Math.min(1,raw/.07)); el.style.opacity=active?String(.72*(1-q)):"0"; el.style.transform=`translate(-50%,-50%) scale(${.35+1.9*q})`; });
      shards.forEach((el,i)=>{ const active=raw>=0&&raw<.09; const q=Math.max(0,Math.min(1,raw/.09)); const a=(i%6)*TAU/6 + (i%5)*.11; const d=8+24*q; el.style.opacity=active?String(.78*(1-q)):"0"; el.style.transform=`translate(${Math.cos(a)*d}px,${Math.sin(a)*d}px) rotate(${a}rad) scaleX(${1+.7*q})`; });
      dust.forEach((el,i)=>{
        if(raw<0){el.style.opacity="0";return;} const q=Math.max(0,Math.min(1,raw)); const bi=Math.floor(i/12), di=i%12, m=motions[bi]; if(!m)return;
        const lag=Math.max(0,q-range((bi+1)*97+di*13,.018,.085)); const du=flightU(lag);
        const detach=unit((bi+3)*101+di*31)<.30; const spread=(unit(i*47+11)-.5)*.38; const a=m.angle+spread;
        const mult=range(i*53+17,.58,.92); let dx=Math.cos(a)*m.distance*du*mult, dy=Math.sin(a)*m.distance*du*mult+m.gravity*du*du*.72;
        if(detach && q>.48){const d=(q-.48)/.52; dx+=Math.sin(i*1.7)*28*d; dy+=72*d*d;}
        const fade=q<.72?1:Math.max(0,1-(q-.72)/.28); el.style.opacity=String(fade*range(i*61+9,.35,.88)); el.style.transform=`translate3d(${dx}px,${dy}px,0)`;
      });
      if(t<WOOD_CLEAR_BURST_MS) raf=requestAnimationFrame(tick);
    };
    raf=requestAnimationFrame(tick); return()=>cancelAnimationFrame(raf);
  },[motions]);

  if(!cells.length)return null;
  return <div ref={rootRef} className="wcb32" aria-hidden="true">
    {motions.map((m,i)=><div key={m.id} className="wcb32-block" style={{left:`${m.c*10}%`,top:`${m.r*10}%`}}>
      <img src={m.image} draggable={false}/><span className="wcb32-ring"/>
      {Array.from({length:6},(_,s)=><i key={`s${s}`} className="wcb32-shard"/>)}
      {Array.from({length:12},(_,d)=><i key={`d${d}`} className={`wcb32-dust ${d>9?"wcb32-glint":""}`} style={{left:`${42+unit((i+1)*211+d*7)*16}%`,top:`${42+unit((i+1)*223+d*11)*16}%`,width:`${range((i+1)*227+d*13,.8,2.6)}px`,height:`${range((i+1)*227+d*13,.8,2.6)}px`}}/>)}
    </div>)}
  </div>;
}
