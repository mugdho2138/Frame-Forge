// Shared by the light baker and the live view: materials, rays, lights.
const float PI=3.14159265;
layout(std430,binding=0) readonly buffer Nodes{vec4 nodes[];};
layout(std430,binding=1) readonly buffer Tris{vec4 tris[];};      // p0+uv0, e1+uv1, e2+uv2
layout(std430,binding=2) readonly buffer TriMat{int trimat[];};
layout(std430,binding=3) readonly buffer Mats{vec4 mats[];};      // 10 each
layout(std430,binding=4) readonly buffer Lights{vec4 lights[];};  // 5 each
uniform sampler2D noise_tex;   // r: fBm 0..1, gb: its slope per cell, a: rougher fBm; 8 cells wide
uniform sampler2D sky_tex; uniform vec4 sky_rot; uniform vec3 world; // sky_rot: cos sin has_map 0
uniform int n_lights;

uint rng;
uint pcg(uint v){uint s=v*747796405u+2891336453u; uint w=((s>>((s>>28u)+4u))^s)*277803737u; return (w>>22u)^w;}
float rnd(){rng=pcg(rng); return float(rng>>8)*(1./16777216.);}
float hash1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z);}
mat3 frame(vec3 n){float s=n.z>=0.?1.:-1.,a=-1./(s+n.z),b=n.x*n.y*a; return mat3(vec3(1.+s*n.x*n.x*a,s*b,-s*n.x),vec3(b,s+n.y*n.y*a,-n.y),n);}
vec3 cosdir(vec3 n,vec2 u){float r=sqrt(u.x),a=2.*PI*u.y; return frame(n)*vec3(r*cos(a),r*sin(a),sqrt(max(0.,1.-u.x)));}

vec3 sky(vec3 d){
  if(sky_rot.z<.5) return world;
  vec2 q=vec2(d.x*sky_rot.x-d.y*sky_rot.y,d.x*sky_rot.y+d.y*sky_rot.x);
  return textureLod(sky_tex,vec2(.5-atan(q.y,q.x)/(2.*PI),acos(clamp(d.z,-1.,1.))/PI),0.).rgb*world;
}
struct Hit{float t; int tri; vec2 b; bool back;};
float slab(vec3 lo,vec3 hi,vec3 o,vec3 q,float tm){vec3 a=(lo-o)*q,b=(hi-o)*q,l=min(a,b),h=max(a,b); float n=max(max(l.x,l.y),max(l.z,0.)),f=min(min(h.x,h.y),min(h.z,tm)); return n<=f?n:1e30;}
bool trace(vec3 o,vec3 d,float tm,bool any,out Hit h){
  h.t=tm; h.tri=-1; h.b=vec2(0); h.back=false; vec3 q=1./(d+vec3(equal(d,vec3(0)))*1e-9); int st[28]; int sp=0,n=0;
  for(int guard=0;guard<4000;guard++){
    vec4 A=nodes[n*2],B=nodes[n*2+1]; int c=floatBitsToInt(B.w),f=floatBitsToInt(A.w);
    if(c>0){
      for(int i=f;i<f+c;i++){
        vec3 p0=tris[i*3].xyz,e1=tris[i*3+1].xyz,e2=tris[i*3+2].xyz,pv=cross(d,e2); float det=dot(e1,pv);
        if(abs(det)<1e-12) continue; float iv=1./det; vec3 tv=o-p0; float u=dot(tv,pv)*iv; if(u<0.||u>1.) continue;
        vec3 qv=cross(tv,e1); float v=dot(d,qv)*iv; if(v<0.||u+v>1.) continue; float t=dot(e2,qv)*iv;
        if(t>0.&&t<h.t){h.t=t; h.tri=i; h.b=vec2(u,v); h.back=det<0.; if(any) return true;}
      }
      if(sp==0) break; n=st[--sp]; continue;
    }
    float a=slab(nodes[f*2].xyz,nodes[f*2+1].xyz,o,q,h.t),b=slab(nodes[f*2+2].xyz,nodes[f*2+3].xyz,o,q,h.t);
    bool sw=b<a; float nr=min(a,b),fr=max(a,b);
    if(nr>1e29){if(sp==0) break; n=st[--sp]; continue;}
    if(fr<1e29&&sp<28) st[sp++]=sw?f:f+1;
    n=sw?f+1:f;
  }
  return h.tri>=0;
}
vec2 hit_uv(Hit h){int i=h.tri*3; vec2 a=unpackUnorm2x16(floatBitsToUint(tris[i].w)),b=unpackUnorm2x16(floatBitsToUint(tris[i+1].w)),c=unpackUnorm2x16(floatBitsToUint(tris[i+2].w)); return a*(1.-h.b.x-h.b.y)+b*h.b.x+c*h.b.y;}
vec3 hit_n(Hit h){int i=h.tri*3; return normalize(cross(tris[i+1].xyz,tris[i+2].xyz));}

// flat direction a surface is painted along
vec2 plane(vec3 p,vec3 n,out int ax){vec3 a=abs(n); if(a.z>=a.x&&a.z>=a.y){ax=2; return p.xy;} if(a.x>a.y){ax=0; return p.yz;} ax=1; return p.xz;}
vec3 unplane(vec2 g,int ax){return ax==2?vec3(g,0):ax==0?vec3(0,g):vec3(g.x,0,g.y);}
struct Surf{vec3 col; float rough; float metal; vec3 emit; vec3 slope; float coat; float clear;};
float rmap(float v,float a,float b,float c,float d){return mix(c,d,clamp((v-a)/(b-a),0.,1.));}
#ifdef FLAT_TEX
#define NOISE(uv) textureLod(noise_tex,uv,3.)
#else
#define NOISE(uv) texture(noise_tex,uv)
#endif
Surf surf(int m,vec3 p,vec3 n,bool bumps){
  int i=m*10; vec4 A=mats[i],B=mats[i+1],C=mats[i+2],D=mats[i+3],X=mats[i+7],Y=mats[i+8],Z=mats[i+9]; int kind=int(D.w),ax; vec2 q=plane(p,n,ax);
  Surf s; s.col=A.rgb; s.rough=A.w; s.metal=B.w; s.emit=D.rgb; s.slope=vec3(0); s.coat=Y.w; s.clear=Z.x; vec2 g=vec2(0); float wide=0.;
  if(kind==0){
    if(Z.z>.5){float f=clamp((NOISE(q*C.x/8.).a-C.y)/(C.z-C.y),0.,1.); s.col=mix(A.rgb,B.rgb,f); if(B.w>.5){s.metal=mix(B.w,.1,f); s.rough=mix(A.w,.85,f);}}
    if(C.w>0.){float w=textureLod(noise_tex,q*C.w/8.+.37+Z.w,5.).r; s.rough=rmap(w,.47,.56,s.rough,.06);}
  }else if(kind==1){
    vec2 u=ax==2?p.xy:vec2(p.x+p.y,p.z); float row=floor(u.y/X.y); u.x+=mod(row,2.)*X.x*.5; vec2 c=vec2(floor(u.x/X.x),row),r=u-c*X.xy; vec2 e=min(r,X.xy-r); float w=max(fwidth_(u.x),fwidth_(u.y));
    float d=min(e.x,e.y),k=1.-smoothstep(X.z*.6-w*.5,X.z+w*.5,d); s.col=mix(mix(A.rgb,B.rgb,hash1(c)),Y.rgb,k)*rmap(NOISE(q*C.x/8.).a,.32,.62,.55,1.05);
    if(bumps&&d<X.z*1.4&&d>X.z*.5&&w<X.z) g+=(e.x<e.y?vec2(r.x<e.x+1e-5?1.:-1.,0.):vec2(0.,r.y<e.y+1e-5?1.:-1.))*.5;
  }else if(kind==2){
    vec3 c=floor((p+vec3(.013,.017,.11))/X.x); float f=mod(abs(c.x+c.y+c.z),2.),v=NOISE(q*C.x/8.).r; s.col=mix(A.rgb,B.rgb,f)*rmap(v,.3,.65,.6,1.05); s.rough=rmap(v,.35,.65,A.w+.25,A.w);
    vec2 r=mod(q+vec2(.013,.017),X.x); float d=min(min(r.x,r.y),min(X.x-r.x,X.x-r.y)); s.col*=mix(.45,1.,smoothstep(.001,.004+fwidth_(q.x),d));
  }
  if(bumps){for(int k=0;k<3;k++){vec4 b=mats[i+4+k]; if(b.y>0.){vec2 t=q*b.x/8.+.13*float(k); float h=b.x*b.z*b.y; g+=NOISE(t).gb*h;
    // bumps too small to see from here make the surface rougher instead of making it sparkle
    float lod=log2(max(max(fwidth_(t.x),fwidth_(t.y))*2048.,1.)); wide+=.06*h*h*(1.-exp(-lod*.28));}}
    s.rough=sqrt(sqrt(min(pow(s.rough,4.)+2.*wide,1.)));}
  s.slope=unplane(g,ax); return s;
}
// one light at a point: light reaching it (no shadow), its direction and distance; u: a random spot on the lamp
vec3 lamp(int k,vec3 p,vec2 u,vec2 u2,out vec3 l,out float d){
  vec4 a=lights[k*5],b=lights[k*5+1],c=lights[k*5+2],e=lights[k*5+3],f=lights[k*5+4]; int kind=int(a.w); vec3 at=a.xyz;
  if(kind==2) at+=e.xyz*(u.x*2.-1.)+f.xyz*(u.y*2.-1.);
  else{float z=1.-2.*u.x,r=sqrt(max(0.,1.-z*z)),t=6.2831853*u.y; at+=b.w*pow(u2.x,.3333)*vec3(r*cos(t),r*sin(t),z);}
  vec3 v=at-p; float d2=max(dot(v,v),1e-4); d=sqrt(d2); l=v/d; float w=1./d2;
  if(kind==1){float q=dot(-l,b.xyz); w*=smoothstep(0.,1.,clamp((q-c.w)/e.w,0.,1.));}
  if(kind==2) w*=c.w*max(0.,dot(-l,b.xyz));
  return c.rgb*w;
}
