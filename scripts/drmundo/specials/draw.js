// Orthographic replay of decoded, native-joint, textured triangles. The world
// path is diagrammatic. Match camera, game lighting and collision are external.
function draw(actor,view){
  const {W,H,angle=-87,scale=.205,center=200,ground=H-22}=view
  let {slot,t,base=false}=view
  const key=(base?'old':'new')+slot, frames=actor.motion[key]
  const pose=frames[Math.min(t,frames.length-1)]
  let pixels=new Uint8ClampedArray(W*H*4),depth=new Float32Array(W*H).fill(-Infinity)
  const a=angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
  const project=(x,y,z)=>[W/2+(x*c-z*s-center)*scale,ground-y*scale,x*s+z*c]
  function transform(f,x,y,z){
    return [0,1,2].map(k=>x*f[k][0]+y*f[k][1]+z*f[k][2]+f[k][3])
  }
  const projectMesh=(i,x,y,z)=>project(...transform(pose[i],x,y,z))
  const thrown=slot.startsWith('BONESAW')&&t>=14&&t<84
  const v=actor.v.map(([i,x,y,z])=>projectMesh(i,x,y,z))
  function tri(A,B,C,tex,uv,color,alpha=null){
    const [ax,ay,az]=A,[bx,by,bz]=B,[cx,cy,cz]=C
    const area=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    if(Math.abs(area)<1e-5)return
    const l=Math.max(0,Math.floor(Math.min(ax,bx,cx))),r=Math.min(W-1,Math.ceil(Math.max(ax,bx,cx)))
    const lo=Math.max(0,Math.floor(Math.min(ay,by,cy))),hi=Math.min(H-1,Math.ceil(Math.max(ay,by,cy)))
    for(let y=lo;y<=hi;y++)for(let x=l;x<=r;x++){
      let h=y*W+x
      const u=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/area
      const w=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/area
      const q=1-u-w
      if(u<-.00001||w<-.00001||q<-.00001)continue
      let d=u*az+w*bz+q*cz
      if(d<depth[h])continue
      let idx=0
      if(tex){
        let X=u*uv[0]+w*uv[2]+q*uv[4],Y=u*uv[1]+w*uv[3]+q*uv[5]
        idx=4*(Math.min(31,Math.max(0,Y|0))*32+Math.min(31,Math.max(0,X|0)))
        if(tex[idx+3]<128)continue
      }
      if(alpha){
        const op=(u*alpha[0]+w*alpha[1]+q*alpha[2])/255
        const under=(1-op)*pixels[4*h+3]/255
        if(op+under>0)for(let ch=0;ch<3;ch++){
          const light=u*color[ch]+w*color[ch+3]+q*color[ch+6]
          pixels[h*4+ch]=(light*op+pixels[h*4+ch]*under)/(op+under)
        }
        pixels[h*4+3]=255*(op+under)
        continue
      }
      depth[h]=d
      for(let ch=0;ch<3;ch++)pixels[4*h+ch]=(u*color[ch]+w*color[ch+3]+q*color[ch+6])*(tex?tex[idx+ch]/255:1)
      pixels[4*h+3]=255
    }
  }
  for(let [i,j,k,texture,uv,color,isBlade] of actor.tris){
    if(isBlade&&thrown&&(!base||actor.embers))continue
    tri(v[i],v[j],v[k],actor.tex[texture],uv,color)
  }
  if(thrown){
    const p=transform(frames[14][12],...actor.center), theta=base?0:-(t-14)*Math.PI/6
    if(actor.embers){
      const [rx,ry,rz]=actor.roll[base?'old':'new'][s>0?'left':'right'][t-14]
      const side=s>0?-1:1
      for(const [pts,cols] of actor.blade){
        const blade=pts.map(([x,y,z])=>{
          const a=y*Math.cos(rx)-z*Math.sin(rx),b=y*Math.sin(rx)+z*Math.cos(rx)
          const c=x*Math.cos(ry)+b*Math.sin(ry),d=b*Math.cos(ry)-x*Math.sin(ry)
          return project(-side*d,p[1]+c*Math.sin(rz)+a*Math.cos(rz),p[2]+65*(t-14)+side*(c*Math.cos(rz)-a*Math.sin(rz)))
        })
        tri(...blade,null,null,cols)
      }
    }else for(const [pts,cols] of actor.blade){
      const flat=pts.map(([x,y,z])=>project(-z,p[1]+x*Math.sin(theta)+y*Math.cos(theta),p[2]+65*(t-14)+x*Math.cos(theta)-y*Math.sin(theta)))
      tri(...flat,null,null,cols)
    }
  }
  // Fire and heartbeat use the world's XY plane for either fighter facing.
  const side=s>0?-1:1
  if(actor.embers&&slot.startsWith('DOSAGE')&&t>=7&&t<187){
    const k=(t-7)%12
    if(base){
      // Reconstruct Jack's report: M08b's complete ellipse above the model.
      depth.fill(-Infinity)
      for(const [pts,cols] of actor.fire[k])tri(...pts.map(([x,y,z])=>project(-side*z,312+y,side*x)),null,null,cols)
    }else for(const face of actor.embers[k]){
      tri(...face.map(([x,y,z])=>project(-side*z,312+y,side*x)),null,null,face.flatMap(p=>p.slice(3,6)),face.map(p=>p[6]))
    }
  }else if(!base&&actor.fire&&slot.startsWith('DOSAGE')&&t>=7&&t<187){
      for(const [pts,cols] of actor.fire[(t-7)%12]){
        let pts2=pts.map(([dx,dy,dz])=>project(-side*dz,312+dy,side*dx))
        tri(...pts2,null,null,cols)
      }
  }
  if(!base&&actor.pulse&&slot.startsWith('USP')&&t>=7&&t<19){
    const n=t-7, rise=n*82-1.7*n*(n+1)
    for(const [pts,cols] of actor.pulse[t-7]){
      tri(...pts.map(([x,y,z])=>project(-side*z,y+448+36*n-rise,side*x)),null,null,cols)
    }
  }
  return pixels
}
if(typeof module!=='undefined' && require.main===module){
  const [actor,views]=JSON.parse(require('fs').readFileSync(0,'utf8'))
  for(let v of views)process.stdout.write(Buffer.from(draw(actor,v)))
}
