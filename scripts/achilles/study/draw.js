// Self-contained orthographic triangle preview. Positive angle shows the shield arm.
function draw(actor, {slot='Guard',angle=-70,elevation=3,width:W,height:H,scale,ground,heat=0,offset=0,unlit=false}){
    const rgba=new Uint8ClampedArray(W*H*4), z=new Float32Array(W*H).fill(-Infinity);
    const t=angle*Math.PI/180, c=Math.cos(t),s=Math.sin(t);
    const p=elevation*Math.PI/180, b=Math.cos(p),d=Math.sin(p);
    const frame=actor.frames?.[slot];
    const raw=frame ? actor.v.map(([i,x,y,z])=>{
        const [a,b,c]=frame[i];
        return [a,b,c].map(m=>x*m[0]+y*m[1]+z*m[2]+m[3])
    }) : actor.poses ? actor.poses[slot] : actor.v;
    let q=raw.map(([x,y,h])=>{
        let u=x*c-h*s, depth=x*s+h*c;
        return [W/2+(u+offset)*scale,ground-(y*b-depth*d)*scale,(depth*b+y*d)*scale]
    });
    for(let [i,j,k,normal,hot,metal,paint] of actor.f){
        if(paint==='original' && actor.paint) continue;
        const image=paint==='face' && actor.paint;
        let [ax,ay,az]=q[i],[bx,by,bz]=q[j],[cx,cy,cz]=q[k];
        let area=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
        if(Math.abs(area)<1e-6) continue;
        let color=parseInt(normal.replace('#',''),16), high=hot?parseInt(hot,16):color;
        function channel(n){return ((color>>n)&255)*(1-heat)+((high>>n)&255)*heat}
        let r=channel(16),g=channel(8),blue=channel(0);
        if(hot&&!unlit){
            let lx=((by-cy)*(az-cz)-(ay-cy)*(bz-cz))/area;
            let ly=((cx-bx)*(az-cz)-(cx-ax)*(bz-cz))/area;
            let length=Math.sqrt(1+lx*lx+ly*ly);
            let l=(.4*lx+.75*ly+.525)/length;
            let shine=Math.pow(Math.max(0,(.24*lx+.42*ly+.874)/length),18)*metal;
            let shade=.74+.36*l+.06*Math.max(0,1-1/length);
            r=r*shade+105*shine;g=g*shade+83*shine;blue=blue*(shade+.045)+67*shine;
        }
        const start=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),end=Math.min(W-1,Math.floor(Math.max(ax,bx,cx)));
        const bot=Math.max(0,Math.ceil(Math.min(ay,by,cy))),top=Math.min(H-1,Math.floor(Math.max(ay,by,cy)));
        for(let y=bot;y<=top;y++)for(let x=start;x<=end;x++){
            const a=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/area;
            const b=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/area;
            if(a<-.00001||b<-.00001||a+b>1.00001)continue;
            let depth=cz+a*(az-cz)+b*(bz-cz),id=y*W+x;
            if(depth<=z[id])continue;
            z[id]=depth;
            id*=4;
            if(image){
                const [u,v]=actor.uv[i],[u1,v1]=actor.uv[j],[u2,v2]=actor.uv[k];
                const x0=Math.floor((a*u+b*u1+(1-a-b)*u2)*image.width);
                const y0=Math.floor((a*v+b*v1+(1-a-b)*v2)*image.height);
                const at=(y0*image.width+x0)*4;
                const alpha=image.data[at+3]/255;
                if(alpha>0){
                    const light=g/35;
                    rgba[id]=r*(1-alpha)+alpha*image.data[at]*light;
                    rgba[id+1]=g*(1-alpha)+alpha*image.data[at+1]*light;
                    rgba[id+2]=blue*(1-alpha)+alpha*image.data[at+2]*light;
                    rgba[id+3]=255;
                    continue;
                }
            }
            rgba[id]=r;rgba[id+1]=g;rgba[id+2]=blue;rgba[id+3]=255;
        }
    }
    return rgba;
}
if(typeof module!=='undefined'&&require.main===module){
    const [actors,views]=JSON.parse(require('fs').readFileSync(0,'utf8'));
    for(let view of views)process.stdout.write(Buffer.from(draw(actors[view.id||0],view)));
}
