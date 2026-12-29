import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,writeFile,rm,symlink} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {inspectArtifact} from '../src/artifact-gate.mjs';
function fixture(){
 const json=JSON.stringify({asset:{version:'2.0'},meshes:[{primitives:[]}]});
 const chunk=Buffer.from(json.padEnd(Math.ceil(json.length/4)*4,' '));
 const h=Buffer.alloc(20);h.write('glTF');h.writeUInt32LE(2,4);h.writeUInt32LE(20+chunk.length,8);h.writeUInt32LE(chunk.length,12);h.write('JSON',16);
 return Buffer.concat([h,chunk]);
}
test('artifact integrity and fail-closed rights gate',async()=>{
 const root=await mkdtemp(join(tmpdir(),'studio-'));
 try{
 const b=fixture();await writeFile(join(root,'a.glb'),b);
 const a={file:'a.glb',sha256:createHash('sha256').update(b).digest('hex'),source:'synthetic test',rights:'test fixture',rightsStatus:'approved',toolVersion:'fixture',sourceRevision:'test',importPreset:'test'};
 assert.deepEqual(await inspectArtifact(root,a),[]);
 assert.ok((await inspectArtifact(root,{...a,sha256:'0'.repeat(64)})).includes('Hash mismatch'));
 assert.ok((await inspectArtifact(root,{...a,rightsStatus:'pending'})).includes('Rights approval required'));
 assert.ok((await inspectArtifact(root,{...a,kind:'character'})).includes('Character requires skin and animation'));
 assert.ok((await inspectArtifact(root,{...a,file:'missing.glb'})).length);
 assert.ok((await inspectArtifact(root,{...a,file:'/tmp/a.glb'})).length);
 }finally{await rm(root,{recursive:true,force:true});}
});
