// World units are metres, with Y up; navigation is on X/Z.
export const clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
export function pointInPolygon(x,z,poly){
  let inside=false;
  for(let i=0,j=poly.length-1;i<poly.length;j=i++){
    const [a,b]=poly[i], [c,d]=poly[j];
    if((b>z)!==(d>z)&&x<(c-a)*(z-b)/(d-b)+a) inside=!inside;
  }
  return inside;
}
function segmentDistance(x,z,a,b){
  const dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz;
  const t=l?clamp(((x-a[0])*dx+(z-a[1])*dz)/l,0,1):0;
  return Math.hypot(x-a[0]-t*dx,z-a[1]-t*dz);
}
export function collides(x,z,obstacles,radius=.32){
  return obstacles.some(poly=>pointInPolygon(x,z,poly)||poly.some((p,i)=>segmentDistance(x,z,p,poly[(i+1)%poly.length])<radius));
}
export function createNavigator({spawn,bounds,obstacles=[],radius=.32,speed=2.2,sprintSpeed=4.2}){
  if(!Array.isArray(spawn)||spawn.length!==2||!spawn.every(Number.isFinite)||!Array.isArray(bounds)||bounds.length!==4||!bounds.every(Number.isFinite)||bounds[2]-bounds[0]<=2*radius||bounds[3]-bounds[1]<=2*radius||spawn[0]<bounds[0]+radius||spawn[0]>bounds[2]-radius||spawn[1]<bounds[1]+radius||spawn[1]>bounds[3]-radius||collides(...spawn,obstacles,radius))throw Error('Invalid or obstructed spawn');
  let x=spawn[0],z=spawn[1],yaw=0,pitch=0;
  return {
    get state(){return {x,z,yaw,pitch}},
    look(deltaYaw,deltaPitch){yaw+=deltaYaw;pitch=clamp(pitch+deltaPitch,-1.2,1.2)},
    step({forward=0,strafe=0,sprint=false}={},dt){
      const seconds=clamp(dt||0,0,.1),norm=Math.max(1,Math.hypot(forward,strafe));
      const distance=seconds*(sprint?sprintSpeed:speed)/norm;
      const dx=(Math.sin(yaw)*forward+Math.cos(yaw)*strafe)*distance;
      const dz=(-Math.cos(yaw)*forward+Math.sin(yaw)*strafe)*distance;
      const n=Math.max(1,Math.ceil(Math.hypot(dx,dz)/Math.max(.05,radius/2)));
      for(let i=0;i<n;i++){
        const nx=clamp(x+dx/n,bounds[0]+radius,bounds[2]-radius);
        if(!collides(nx,z,obstacles,radius))x=nx;
        const nz=clamp(z+dz/n,bounds[1]+radius,bounds[3]-radius);
        if(!collides(x,nz,obstacles,radius))z=nz;
      }
      return {x,z,yaw,pitch};
    },
    reset(){x=spawn[0];z=spawn[1];yaw=0;pitch=0;}
  };
}
