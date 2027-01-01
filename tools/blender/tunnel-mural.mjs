import { Img } from "../arena/lib/img.mjs";

// A neutral pitch diagram on the six light boxes per approach. The model
// maps the whole panel (126 x 42 units) onto the full texture.
export function tunnelMural() {
  const img = new Img(1024,512,true);
  img.fill((x,y,u,v)=>{
    const grid = x%32===0 || y%48===0 ? 6 : 0;
    const c = 19 + 10*(1-v)+grid+15*Math.exp(-((u-.5)**2)*9);
    return [c-4,c,c+2];
  });
  const ink=[174,184,184], chalk=[240,237,222], gray=[78,91,97];
  function stroke(x0,y0,x1,y1,w,color) {
    const n=Math.ceil(Math.hypot(x1-x0,y1-y0)*1.6);
    for(let i=0;i<=n;i++) {
      const px=x0+(x1-x0)*i/n,py=1.5*(y0+(y1-y0)*i/n);
      for(let y=Math.floor(py-w*1.5);y<=py+w*1.5;y++) for(let x=Math.floor(px-w);x<=px+w;x++) {
        if(x<0||x>=1024||y<0||y>=512||Math.hypot(x-px,(y-py)/1.5)>w)continue;
        img.d.set(color,(y*1024+x)*4);
      }
    }
  }
  function ring(x,y,r,w,color) {
    let a=x+r,b=y;
    for(let j=1;j<=72;j++) {
      const u=x+r*Math.cos(j*Math.PI/36),v=y+r*Math.sin(j*Math.PI/36);
      stroke(a,b,u,v,w,color);a=u;b=v;
    }
  }
  function line(a,b,c,d){ stroke(a,b,c,d,1.8,ink); }
  for(const sign of [-1,1]) {
    const X=d=>512+sign*d;
    line(512,39,X(255),39);line(512,302,X(255),302);line(X(255),39,X(255),302);
    for (const [width,dist] of [[62,82],[28,34]]) {
      line(X(255),171-width,X(255-dist),171-width);
      line(X(255),171+width,X(255-dist),171+width);
      line(X(255-dist),171-width,X(255-dist),171+width);
    }
    for(let i=0;i<5;i++){
      const a=369+25*i;
      const col=i===0?chalk:gray;
      stroke(X(a),86,X(a-56),171,6,col);stroke(X(a-56),171,X(a),256,6,col);
    }
    for(const [x,y] of [[213,0],[137,59],[125,-65],[57,57],[34,-89],[-59,24]]) {
      const px=X(x),py=171+y*sign;
      if(sign===1)ring(px,py,9,3.8,chalk);
      else {
        stroke(px-8,py-8,px+8,py+8,3.8,chalk);
        stroke(px-8,py+8,px+8,py-8,3.8,chalk);
      }
    }
  }
  ring(512,171,44,1.8,ink);line(512,39,512,302);
  for(const [x,y,dx,dy] of [[398,230,138,-76],[362,108,105,1],[585,217,96,-45]]) {
    for(let i=0;i<8;i++) stroke(x+dx*i/8,y+dy*i/8,x+dx*(i+.54)/8,y+dy*(i+.54)/8,1.85,chalk);
    const a=Math.atan2(dy,dx);
    for(const k of [-.61,.61]) stroke(x+dx,y+dy,x+dx-12*Math.cos(a+k),y+dy-12*Math.sin(a+k),2,chalk);
  }
  return {color:img};
}
