import test from 'node:test';
import assert from 'node:assert/strict';
import {createNavigator,collides,FrameStats,validateManifest} from '../src/index.mjs';
const wall=[[1,-2],[2,-2],[2,2],[1,2]];
test('held input moves smoothly, without diagonal speed boost',()=>{
  let nav=createNavigator({spawn:[0,0],bounds:[-10,-10,10,10],speed:2});
  const p=nav.step({forward:1,strafe:1},.1);assert.ok(Math.abs(Math.hypot(p.x,p.z)-.2)<1e-8);
});
test('collision prevents entry and bounds prevent escape',()=>{
  let nav=createNavigator({spawn:[0,0],bounds:[-3,-3,3,3],obstacles:[wall],speed:5});
  for(let i=0;i<30;i++)nav.step({strafe:1},.1);assert.ok(nav.state.x<=.68+1e-8);assert.ok(!collides(nav.state.x,nav.state.z,[wall]));
  for(let i=0;i<30;i++)nav.step({strafe:-1},.1);assert.ok(nav.state.x>=-2.68);
});
test('look and reset',()=>{let n=createNavigator({spawn:[0,0],bounds:[-5,-5,5,5]});n.look(1,8);assert.equal(n.state.pitch,1.2);n.reset();assert.deepEqual(n.state,{x:0,z:0,yaw:0,pitch:0})});
test('frame stats and manifest validation',()=>{let f=new FrameStats(3);[20,20,20].forEach(t=>f.record(t));assert.equal(f.report().fps,50);assert.deepEqual(validateManifest({version:1,assets:[{id:'a',status:'planned'}]}),[]);assert.ok(validateManifest({version:1,assets:[{id:'a',status:'approved'}]}).length>0)});
