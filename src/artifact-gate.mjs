import {readFile,realpath,stat} from 'node:fs/promises';
import {resolve,relative,isAbsolute,sep} from 'node:path';
import {createHash} from 'node:crypto';
export async function inspectArtifact(root, asset) {
  const errors=[];
  if (!asset || typeof asset !== 'object') return ['Asset object required'];
  if (typeof asset.file !== 'string' || !asset.file.endsWith('.glb') || isAbsolute(asset.file)) return ['Relative GLB path required'];
  if (!/^[a-f0-9]{64}$/.test(asset.sha256 ?? '')) errors.push('SHA-256 required');
  for (const key of ['source','rights','toolVersion','sourceRevision','importPreset']) {
    if(typeof asset[key] !== 'string' || !asset[key].trim()) errors.push(key+' required');
  }
  if(asset.rightsStatus !== 'approved') errors.push('Rights approval required');
  try {
    const base=await realpath(root), file=await realpath(resolve(base,asset.file));
    const rel=relative(base,file);
    if(!rel || rel==='..' || rel.startsWith('..'+sep) || isAbsolute(rel)) return [...errors,'Artifact outside workspace'];
    const info=await stat(file);
    if(!info.isFile() || info.size>64*1024*1024) return [...errors,'Expected regular file within 64 MiB fixture limit'];
    const bytes=await readFile(file);
    if(createHash('sha256').update(bytes).digest('hex')!==asset.sha256) errors.push('Hash mismatch');
    if(bytes.length<20 || bytes.toString('ascii',0,4)!=='glTF' || bytes.readUInt32LE(4)!==2 || bytes.readUInt32LE(8)!==bytes.length) return [...errors,'Invalid GLB header'];
    const length=bytes.readUInt32LE(12);
    if(length%4 || length>bytes.length-20 || bytes.toString('ascii',16,20)!=='JSON') return [...errors,'Invalid JSON chunk'];
    const json=JSON.parse(bytes.toString('utf8',20,20+length));
    if(json.asset?.version!=='2.0' || !Array.isArray(json.meshes) || !json.meshes.length) errors.push('Expected glTF 2.0 mesh');
    if(asset.kind==='character' && (!json.skins?.length || !json.animations?.length)) errors.push('Character requires skin and animation');
    if([...json.buffers??[],...json.images??[]].some(x=>x.uri)) errors.push('External or embedded URI disallowed in fixture GLB');
  } catch(e) {errors.push('Artifact inspection failed: '+e.message);}
  return errors;
}
