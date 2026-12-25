'use strict';
/* Adapted from the local ninja study's CPU rasterizer. Screen Y points down.
   Keep a single pixel path for the ROM portrait, pose sheets and interactive view. */
function study(p) {
    function bytes(s) {
        const v=atob(s), b=new Uint8Array(v.length);
        for(let k=0;k<b.length;k++) b[k]=v.charCodeAt(k);
        return b;
    }
    const f32=s=>new Float32Array(bytes(s).buffer);
    for(const actor of p.actors) {
        const g=actor.mesh;
        g.verts=f32(g.verts);
        g.corners=f32(g.corners);
        g.material=bytes(g.material);
        for(const tile of g.atlas) tile.rgb=bytes(tile.rgb);
        for(const clip of Object.values(actor.clips)) clip.world=f32(clip.world);
        actor.projected=new Float32Array(g.verts.length/4*3);
    }
    const W=p.width,H=p.height,N=W*H,F=p.ground;
    const buf=new Float32Array(N);
    const backdrop=new Uint8ClampedArray(4*N);
    for(let y=0;y<H;y++) for(let x=0;x<W;x++) {
        let v=Math.floor(13*y/F);
        if(y>F) v=8;
        if(y===F||(y>F&&y<=F+5&&(x-W/2)%40===0)) v=57;
        const i=(y*W+x)*4;
        backdrop[i]=21+v;
        backdrop[i+1]=30+v;
        backdrop[i+2]=43+v;
        backdrop[i+3]=255;
    }
    function draw(id,slot,tick,angle,rgba) {
        const actor=p.actors[id],g=actor.mesh,clip=actor.clips[slot];
        if(tick<0 || tick>=clip.n || !Number.isInteger(tick)) throw new RangeError(slot);
        const m=clip.world,offset=tick*25*12;
        const theta=angle*Math.PI/180,cs=Math.cos(theta),sn=Math.sin(theta);
        const vertices=g.verts, pos=actor.projected,tri=g.corners;
        const scale=p.scale*g.scale;
        const origin=F;
        buf.fill(-Infinity); rgba.set(backdrop);
        for(let i=0;i<vertices.length;i+=4){
            const j=offset+12*vertices[i],x=vertices[i+1],y=vertices[i+2],z=vertices[i+3];
            const X=m[j]*x+m[j+1]*y+m[j+2]*z+m[j+3];
            const Y=m[j+4]*x+m[j+5]*y+m[j+6]*z+m[j+7];
            const Z=m[j+8]*x+m[j+9]*y+m[j+10]*z+m[j+11];
            const q=3*i/4;
            pos[q]=W/2+scale*(X*cs-Z*sn);pos[q+1]=origin-scale*Y;pos[q+2]=X*sn+Z*cs;
        }
        for(let i=0;i<tri.length;i+=18){
            const first=tri[i]*3,second=tri[i+6]*3,third=tri[i+12]*3;
            const ax=pos[first],ay=pos[first+1],az=pos[first+2];
            const bx=pos[second],by=pos[second+1],bz=pos[second+2];
            const cx=pos[third],cy=pos[third+1],cz=pos[third+2];
            const inv=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
            if(Math.abs(inv)<1e-7) continue;
            const xs=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-.5)), xe=Math.min(W-1,Math.floor(Math.max(ax,bx,cx)-.5));
            const ys=Math.max(0,Math.ceil(Math.min(ay,by,cy)-.5)), ye=Math.min(H-1,Math.floor(Math.max(ay,by,cy)-.5));
            const ux=(by-cy)/inv, uy=(cx-bx)/inv, vx=(cy-ay)/inv, vy=(ax-cx)/inv;
            const tile=g.atlas[g.material[i/18]],tex=tile.rgb,tw=tile.w,th=tile.h;
            for(let y=ys;y<=ye;y++) {
                const U=ux*(xs+.5-cx)+uy*(y+.5-cy),V=vx*(xs+.5-cx)+vy*(y+.5-cy);
                let u=U,v=V;
                for(let x=xs;x<=xe;x++,u+=ux,v+=vx){
                    const r=1-u-v;
                    if(u< -1e-8||v< -1e-8||r< -1e-8) continue;
                    const z=u*az+v*bz+r*cz,at=y*W+x;
                    if(z<buf[at]) continue;
                    buf[at]=z;
                    if(p.silhouette){
                        rgba[at*4]=233;rgba[at*4+1]=239;rgba[at*4+2]=246;
                        continue;
                    }
                    const s=Math.max(0,Math.min(tw-1,Math.floor(u*tri[i+1]+v*tri[i+7]+r*tri[i+13])));
                    const t=Math.max(0,Math.min(th-1,Math.floor(u*tri[i+2]+v*tri[i+8]+r*tri[i+14])));
                    const tileOffset=(t*tw+s)*3;
                    for(let channel=0;channel<3;channel++) {
                        rgba[at*4+channel]=tex[tileOffset+channel]*(u*tri[i+3+channel]+v*tri[i+9+channel]+r*tri[i+15+channel])/255;
                    }
                }
            }
        }

    }
    return draw;
}
if(typeof process!=='undefined' && typeof require==='function' && require.main===module) {
    const raw=require('fs').readFileSync(0,'utf8');
    const [meta,frames]=raw.split('\n').map(line=>JSON.parse(line));
    const raster=study(meta);
    const frame=new Uint8ClampedArray(meta.width*meta.height*4);
    let next=0;
    function pump(){
        while(next<frames.length) {
            const [actor,slot,tick,angle]=frames[next++];
            raster(actor,slot,tick,angle,frame);
            if(!process.stdout.write(Buffer.from(frame))){
                process.stdout.once('drain',pump);
                return;
            }
        }
    }
    pump();
}
