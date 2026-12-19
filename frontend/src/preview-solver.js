// Offline approximation of backend/solver.py for the standalone preview.
// The AWS deployment continues to use the Python solver.
export function previewSolve({guests=[],tables=[],previous={},separations=[]}){
  if(!guests.length||!tables.length)throw Error('Add guests and tables before optimizing.');
  if(guests.length>1000||tables.length>150)throw Error('Maximum 1000 guests and 150 tables.');
  const guestMap=new Map(guests.map(g=>[g.id,g])),tableMap=new Map(tables.map(t=>[t.id,t]));
  if(guestMap.size!==guests.length||tableMap.size!==tables.length)throw Error('Guest and table IDs must be unique.');
  const forbidden=new Map(guests.map(g=>[g.id,new Set()])),familySize=new Map();
  for(const [a,b] of separations)if(a!==b&&forbidden.has(a)&&forbidden.has(b)){forbidden.get(a).add(b);forbidden.get(b).add(a)}
  for(const g of guests)familySize.set(g.family,(familySize.get(g.family)||0)+1);
  let seed=42;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  let best=null;
  for(let trial=0;trial<10;trial++){
    let assignments=Object.create(null),occupied=new Map(tables.map(t=>[t.id,new Set()])),families=new Map(tables.map(t=>[t.id,new Map()]));
    const order=guests.map(g=>({g,r:rand()})).sort((a,b)=>Number(!a.g.wheelchair)-Number(!b.g.wheelchair)||forbidden.get(b.g.id).size-forbidden.get(a.g.id).size||(trial%2?a.r-b.r:Number(!a.g.senior)-Number(!b.g.senior)||(familySize.get(b.g.family)||0)-(familySize.get(a.g.family)||0)||(trial?a.r-b.r:String(a.g.family||'').localeCompare(String(b.g.family||''))||a.g.id.localeCompare(b.g.id)))).map(x=>x.g);
    const can=(g,t)=>t&&occupied.get(t.id).size<Math.max(0,Number(t.capacity))&&(!g.wheelchair||t.accessible)&&![...forbidden.get(g.id)].some(id=>occupied.get(t.id).has(id));
    const add=(g,t)=>{assignments[g.id]=t.id;occupied.get(t.id).add(g.id);if(g.family){let f=families.get(t.id);f.set(g.family,(f.get(g.family)||0)+1)}};
    if(!trial)for(const g of order){let t=tableMap.get(previous[g.id]);if(can(g,t))add(g,t)}
    if(trial>=8){
      const groups=new Map();for(const g of guests){let key=g.family||'individual:'+g.id;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(g)}
      const groupList=[...groups.values()].map(group=>({group,r:rand()})).sort((a,b)=>Number(!a.group.some(g=>g.wheelchair))-Number(!b.group.some(g=>g.wheelchair))||Number(!a.group.some(g=>g.senior))-Number(!b.group.some(g=>g.senior))||b.group.length-a.group.length||(trial===9?a.r-b.r:0)).map(x=>x.group);
      for(const group of groupList){const ids=new Set(group.map(g=>g.id));if(group.some(g=>[...forbidden.get(g.id)].some(id=>ids.has(id))))continue;let low=Infinity,pick=null;for(const t of tables){if(occupied.get(t.id).size+group.length>t.capacity||!group.every(g=>can(g,t)))continue;let cost=group.reduce((n,g)=>n+(previous[g.id]&&previous[g.id]!==t.id?80:0)+(g.senior&&!t.warm?20:0),0)+(t.accessible&&!group.some(g=>g.wheelchair)?5:0)+(t.warm&&!group.some(g=>g.senior)?3:0)+.03*(t.capacity-occupied.get(t.id).size-group.length);if(cost<low){low=cost;pick=t}}if(pick)for(const g of group)add(g,pick)}
    }
    for(const g of order){if(assignments[g.id])continue;let pick=null,low=Infinity;for(const t of tables){if(!can(g,t))continue;let cost=(previous[g.id]&&previous[g.id]!==t.id?80:0)+(g.senior&&!t.warm?20:0)-(g.family?8*Math.min(4,families.get(t.id).get(g.family)||0):0)+(!g.wheelchair&&t.accessible?5:0)+(!g.senior&&t.warm?3:0)+.03*occupied.get(t.id).size+(trial?rand()*.7:0);if(cost<low){low=cost;pick=t}}if(pick)add(g,pick)}
    // Repair cold senior placements without changing existing confirmed seats.
    for(const g of guests){const old=tableMap.get(assignments[g.id]);if(!old||!g.senior||old.warm||previous[g.id])continue;let best=null;
      for(const t of tables){if(!t.warm||(g.wheelchair&&!t.accessible))continue;const valid=(id,set,except)=>![...forbidden.get(id)].some(x=>x!==except&&set.has(x));
        if(occupied.get(t.id).size<t.capacity&&valid(g.id,occupied.get(t.id),null)){let score=g.family&&(families.get(t.id).get(g.family)||0)>0?0:1;if(!best||score<best.score)best={score,t,other:null}}
        for(const other of occupied.get(t.id)){let h=guestMap.get(other);if(h.senior||previous[other]||(h.wheelchair&&!old.accessible)||!valid(g.id,occupied.get(t.id),other)||!valid(other,occupied.get(old.id),g.id)||(g.family&&g.family===h.family))continue;if(!best||2<best.score)best={score:2,t,other:h}}
      }
      if(best){const remove=(guest,t)=>{occupied.get(t.id).delete(guest.id);if(guest.family){let f=families.get(t.id);f.set(guest.family,(f.get(guest.family)||0)-1)}};remove(g,old);if(best.other){remove(best.other,best.t);add(best.other,old)}add(g,best.t)}
    }
    const unassigned=guests.filter(g=>!assignments[g.id]).map(g=>g.id);let moved=Object.entries(previous).filter(([id,tid])=>guestMap.has(id)&&assignments[id]!==tid).length,cold=0;const fs=new Map();
    for(const [gid,tid] of Object.entries(assignments)){let g=guestMap.get(gid);if(g.senior&&!tableMap.get(tid).warm)cold++;if(g.family){if(!fs.has(g.family))fs.set(g.family,new Set());fs.get(g.family).add(tid)}}
    const splits=[...fs.values()].reduce((n,s)=>n+Math.max(0,s.size-1),0),score=unassigned.length*1000000000+moved*100000+20*cold+8*splits;
    const result={assignments,unassigned,metrics:{seated:Object.keys(assignments).length,moved,cold_seniors:cold,family_splits:splits,capacity:tables.reduce((n,t)=>n+Math.max(0,Number(t.capacity)),0),hard_violations:0,warm_seniors:guests.filter(g=>g.senior&&tableMap.get(assignments[g.id])?.warm).length,accessible_guests:guests.filter(g=>g.wheelchair&&assignments[g.id]).length},status:unassigned.length?'partial':'complete'};
    if(!best||score<best.score)best={score,result};
  }return best.result;
}
