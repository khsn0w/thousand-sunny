// Fleet stress test: random fleets (4-10 ships) all set sail at once; reports how many come too close.
//   node tools/test-fleet.mjs [seed]
import { free, spaced, isoDist, SHIP_GAP } from "../mods/thousand-sunny/nav.js";
import { course, along, below } from "../mods/thousand-sunny/flotte.js";
const PLACES = [[1720,250],[1840,300],[1960,245],[1760,370],[1900,375],[2050,320],[1640,300],[1300,360],[1550,365],[1580,255],[1270,250],[2150,305],[2340,320],[2420,245],[2600,330],[2790,335],[2880,260],[990,250],[1100,265],[180,345],[280,375],[380,360],[130,270],[410,260]];
let seed=Number(process.argv[2]||7); const rnd=()=>{seed=(seed*16807)%2147483647; return seed/2147483647;};
const pick=(n)=>{const a=[...PLACES]; for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1)); [a[i],a[j]]=[a[j],a[i]];} return a.slice(0,n);};
let fails=0, worstAll=Infinity, maxWait=0, moved=0, plans=0; const T0=performance.now(); const TR=60;
for (let trial=0; trial<TR; trial++) {
  const n = 4 + Math.floor(rnd()*7);
  const st=[]; for (const p of pick(n)) st.push(spaced(free(p), st));
  const ships = st.map((g)=>({x:g[0],y:g[1],legs:[]}));
  const gs=[]; for (const p of pick(n)) gs.push(spaced(free(p), gs));
  ships.forEach((m,i)=>{ const c=course([m.x,m.y],gs[i],30+rnd()*25,0,ships.filter(o=>o!==m),gs.filter((_,j)=>j!==i)); plans++; if(c.goal!==gs[i]) moved++; gs[i]=c.goal; m.legs=c.legs; m.x=c.goal[0]; m.y=c.goal[1]; maxWait=Math.max(maxWait,m.legs[0]?.t0??0); });
  const end=Math.max(...ships.map(m=>m.legs.at(-1)?.t1??0)); let worst=Infinity;
  for (let t=0;t<=end;t+=100) for (let a=0;a<n;a++) for (let b=a+1;b<n;b++) {if (below(ships[a].legs,t)||below(ships[b].legs,t)) continue; const pa=along(ships[a].legs,[ships[a].x,ships[a].y],t), pb=along(ships[b].legs,[ships[b].x,ships[b].y],t); worst=Math.min(worst,isoDist(pa,pb));}
  if (worst<SHIP_GAP-2) fails++; worstAll=Math.min(worstAll,worst);
}
console.log(`fleets ${TR}, too close in ${fails}, worst ${worstAll.toFixed(1)}, berths moved ${moved}/${plans}, longest wait ${(maxWait/1000).toFixed(1)}s, avg ${((performance.now()-T0)/plans).toFixed(1)}ms/ship`);
