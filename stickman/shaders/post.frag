#version 330
in vec2 uv;out vec4 o;uniform sampler2D pic,soft,glow;uniform vec2 px;
uniform float focus,lens,bloom,ink,vig,shut;uniform vec3 lo,hi;uniform float con,sat;uniform mat4 was;uniform vec3 eye;
// A processor runs both sides of every branch, so what a frame does not use is left out when the shader is built.
#if PASS==2
in vec3 ray;uniform sampler2D vel,tile;
#endif
#if PASS==0
uniform float k; // quarter-size copy, with highlights in alpha
void main(){vec4 c=.25*(texture(pic,uv+px*vec2(1,1))+texture(pic,uv+px*vec2(-1,1))+texture(pic,uv+px*vec2(1,-1))+texture(pic,uv+px*vec2(-1,-1)));float m=max(c.r,max(c.g,c.b));o=vec4(c.rgb,smoothstep(.86,1.,m));}
#elif PASS==1
uniform vec2 dir;uniform float bright;
void main(){vec3 s=vec3(0);float w=0.;for(int i=-6;i<=6;i++){vec4 t=texture(pic,uv+dir*float(i));float g=exp(-float(i*i)*.075);s+=t.rgb*g*mix(1.,t.a,bright);w+=g;}o=vec4(s/w,1.);}
#else
#ifdef EXACT
#define AT(x,y) texelFetch(pic,clamp(ivec2(gl_FragCoord.xy)+ivec2(x,y),ivec2(0),textureSize(pic,0)-1),0)
#else
#define AT(x,y) texture(pic,uv+px*vec2(x,y))
#endif
// Edge filter: blend along the edge where brightness steps, leave everything else alone.
vec3 smooth_(vec3 m){
 const vec3 L=vec3(.3,.59,.11);vec3 a=AT(-1,-1).rgb,b=AT(1,-1).rgb,c=AT(-1,1).rgb,d=AT(1,1).rgb;
 float la=dot(a,L),lb=dot(b,L),lc=dot(c,L),ld=dot(d,L),lm=dot(m,L),mn=min(lm,min(min(la,lb),min(lc,ld))),mx=max(lm,max(max(la,lb),max(lc,ld)));
 if(mx-mn<.05)return m;
 vec2 g=vec2(-((la+lb)-(lc+ld)),(la+lc)-(lb+ld));float k=1./(min(abs(g.x),abs(g.y))+max((la+lb+lc+ld)*.03,.008));g=clamp(g*k,-6.,6.)*px;
 vec3 A=.5*(texture(pic,uv-g/6.).rgb+texture(pic,uv+g/6.).rgb),B=.5*A+.25*(texture(pic,uv-g*.5).rgb+texture(pic,uv+g*.5).rgb);float l=dot(B,L);return l<mn||l>mx?A:B;}
float dist(float a){return exp2(a*13.)/8.;}
void main(){
 vec4 c=AT(0,0);vec3 r=c.rgb;float z=dist(c.a);
#ifdef AA
 r=smooth_(r);
#endif
#ifdef SHUT
 { // An open shutter: average along the way each thing travels. What stands still on the screen stays sharp and leaves no smear.
  vec4 q=was*vec4(eye+normalize(ray)*z,1.);vec2 vb=q.w>.01?(uv-(q.xy/q.w*.5+.5))*shut:vec2(0),vc=vb,d;
#ifdef THINGS
  vec4 m=texture(vel,uv);if(m.a>.5&&abs(m.z-z)<.022*z+.02)vc=m.xy*shut;
  vec2 vt=texture(tile,uv).xy*shut;d=dot(vt/px,vt/px)>dot(vc/px,vc/px)?vt:vc;
#else
  d=vc;
#endif
  float l=length(d/px);
  if(l>1.2){
   d*=min(1.,48./l);l=min(l,48.);float own=length(vc/px)*.5;vec3 a=r*.5;float w=.5;
   for(int i=0;i<SHUT;i++){
    float k=(float(i)+.5)/float(SHUT)-.5,far=abs(k)*l;vec2 p=uv+d*k;vec4 t=texture(pic,p);float y=dist(t.a),other=length(vb/px)*.5;
#ifdef THINGS
    vec4 e=texture(vel,p);if(e.a>.5&&abs(e.z-y)<.022*y+.02)other=length(e.xy*shut/px)*.5;
#else
    // Without a motion picture nothing moves by itself: the way follows from the distance alone.
    if(y<z*.93){vec4 g=was*vec4(eye+normalize(ray)*y,1.);other=length((uv-(g.xy/g.w*.5+.5))*shut/px)*.5;}
#endif
    float A=clamp(other-far+1.,0.,1.),B=clamp(own-far+1.,0.,1.),g=y<z*.93?A:y>z*1.07?B:max(A,B);
    a+=t.rgb*g;w+=g;}
   r=a/w;}}
#endif
#ifdef LENS
 {float b=clamp(abs(1.-focus/z)*lens*(z<focus?.8:1.)-.08,0.,1.);if(b>0.)r=mix(r,texture(soft,uv).rgb,b);}
#endif
#ifdef INK
 {float e=0.;for(int i=0;i<4;i++){vec2 k=vec2(i&1,1-(i&1))*(i<2?1.:-1.)*px;e=max(e,texture(pic,uv+k).a-c.a);}r*=1.-ink*smoothstep(.022,.06,e)*smoothstep(60.,14.,z);}
#endif
 r+=texture(glow,uv).rgb*bloom*(1.-r*.6);
 float y=dot(r,vec3(.3,.59,.11));r=mix(vec3(y),r,sat);r=mix(r,r*r*(3.-2.*r),con);r*=mix(lo,hi,smoothstep(0.,.75,y));
 vec2 q=uv-.5;r*=1.-vig*dot(q,q)*1.3;
 o=vec4(r,1.);}
#endif
