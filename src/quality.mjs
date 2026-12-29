export class FrameStats{
  constructor(capacity=120){this.capacity=Math.max(1,Math.floor(capacity));this.frames=[]}
  record(ms){if(Number.isFinite(ms)&&ms>0){this.frames.push(ms);if(this.frames.length>this.capacity)this.frames.shift()}}
  report(){if(!this.frames.length)return {fps:0,p95Ms:0,samples:0};const sorted=[...this.frames].sort((a,b)=>a-b);return {fps:1000/(this.frames.reduce((a,b)=>a+b,0)/this.frames.length),p95Ms:sorted[Math.ceil(sorted.length*.95)-1],samples:sorted.length}}
}
export function validateManifest(manifest){
  const errors=[];const ids=new Set();
  if(!manifest||manifest.version!==1||!Array.isArray(manifest.assets))return ['Expected manifest version 1 and assets array'];
  for(const a of manifest.assets){
    if(!a||typeof a.id!=='string'||!a.id.trim()||ids.has(a.id)){errors.push('Missing or duplicate asset ID');continue} ids.add(a.id);
    if(!['planned','review','approved'].includes(a.status))errors.push(a.id+': invalid status');
    if(a.status!=='planned'){
      if(!a.file?.endsWith('.glb'))errors.push(a.id+': GLB required');
      if(!a.source||!a.rights)errors.push(a.id+': provenance and rights required');
      if(a.units!=='metres')errors.push(a.id+': units must be metres');
    }
    if(a.status==='approved'&&(!a.reviewer||!a.reviewedOn))errors.push(a.id+': approval requires reviewer and date');
  } return errors;
}
