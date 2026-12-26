"""A film renderer for real-looking places: fields, houses, water, weather.

Everything stands in metres, y up. Geometry is plain numpy (see nature.py); light comes from a sky picture, a sun or moon
and up to three lamps that all throw shadows, also through the fog. The people are pictures that stand in the place, so
grass covers their feet and fog lies before them. Runs on any graphics card, or slowly on a processor.
"""
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np, cv2, moderngl as gl
from math import radians, tan, pi
TEX=Path(__file__).with_name("textures")
F="3f 3f 2f 3f 1f 1f 1f"; N=("p","n","uv","col","mat","ao","tr"); W=14  # one vertex
GROUND,PLAIN,PLANT,BARK,WOOD,CLAY,TIN,GLOW,WATER,STRAW,TAR=range(11)
SKIN=11

def look(e,a,up=(0,1,0)):
    e,a=np.array(e,float),np.array(a,float); f=a-e; f/=np.linalg.norm(f); s=np.cross(f,up); s/=np.linalg.norm(s); u=np.cross(s,f); M=np.eye(4); M[0,:3],M[1,:3],M[2,:3]=s,u,-f; M[:3,3]=-M[:3,:3]@e; return M
def persp(fov,asp,n=.08,f=400.):
    t=1/tan(radians(fov)/2); return np.array([[t/asp,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def ortho(w,h,n,f): return np.array([[2/w,0,0,0],[0,2/h,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])

@dataclass
class Lamp:
    """kind: sun (pos is the direction it comes from) or spot. cone: half angle in degrees. haze: how much it lights the fog."""
    kind: str; pos: tuple; aim: tuple=(0,0,0); color: tuple=(1,1,1); cone: float=30; soft: float=.35; size: float=14; haze: float=1.0; blur: float=1.6; reach: float=60
@dataclass
class Sheet:
    """A picture of a person, premultiplied RGBA. at: the ground under the feet, high: metres of the whole picture, foot: metres under the feet."""
    pic: np.ndarray; at: tuple; high: float; foot: float; glow: float=1.0
@dataclass
class Place:
    meshes: list; lamps: list; sheets: list=field(default_factory=list)
    eye: tuple=(0,1.2,5); at: tuple=(0,1,0); fov: float=32
    sky: object=None; sky_gain: float=1.0; sky_turn: float=0.0; ambient: float=1.0
    fog: float=.05; fog_top: float=2.5; fog_floor: float=0.0; fog_color: tuple=(.5,.55,.62); fog_sky: float=.35
    water: float=None; wet: float=.3; focus: float=6; blur: float=.8; exposure: float=1.0; grade: dict=field(default_factory=dict)

VS="""#version 330
in vec3 p,n;in vec2 uv;in vec3 col;in float mat,ao,tr;in vec4 i0;in vec4 i1;in vec2 i2;
uniform mat4 VP;uniform vec3 off;uniform float clipy,clips;out vec3 P,Nn,C;out vec2 U;flat out float M;out float A,T;out float gl_ClipDistance[1];
void main(){float c=cos(i0.w),s=sin(i0.w);mat3 R=mat3(c,0,-s,0,1,0,s,0,c);vec3 q=R*(p*i1.w);q.xz+=i2*q.y*(.6+.4*q.y/max(i1.w,.01));
P=q+i0.xyz+off;Nn=R*n;U=uv;C=col*i1.rgb;M=mat;A=ao;T=tr;gl_Position=VP*vec4(P,1);gl_ClipDistance[0]=clips==0.?1.:(P.y-clipy)*clips;}"""
COMMON="""
uniform sampler2D tN;uniform sampler2DShadow sm0,sm1,sm2,sm3;uniform mat4 LM[4];uniform vec4 LP[4];uniform vec3 LD[4],LC[4];uniform vec4 LQ[4];uniform int NL;
float shv(int i,vec3 q,float b){vec3 u=vec3(q.xy,q.z-b);return i==0?texture(sm0,u):i==1?texture(sm1,u):i==2?texture(sm2,u):texture(sm3,u);}
vec3 lamp(int i,vec3 P,out vec3 L,out vec3 S){ // S: place in the shadow picture
 vec3 c=LC[i];if(LP[i].w<.5)L=LP[i].xyz;else{vec3 d=LP[i].xyz-P;float r=length(d);L=d/r;float a=dot(-L,LD[i]);c*=smoothstep(LQ[i].x,LQ[i].y,a)/(r*r+.05);}
 vec4 h=LM[i]*vec4(P,1);S=h.xyz/max(h.w,1e-3)*.5+.5;return c;}
"""
FS="""#version 330
#extension GL_ARB_shading_language_420pack:enable
in vec3 P,Nn,C;in vec2 U;flat in float M;in float A,T;layout(location=0) out vec4 O;layout(location=1) out vec4 G;
uniform vec3 eye;uniform sampler2D tS,tSn,tSh,tE,tEn,tG,tGn,tB,tBn,tV,tR;uniform vec3 SH[9];uniform vec2 px;uniform float skyg,skyt,amb,wet,time;uniform int mirror;uniform vec3 fogc;uniform float fogd;
"""+COMMON+"""
const vec2 PD[12]=vec2[](vec2(-.33,-.41),vec2(.62,.17),vec2(-.70,.31),vec2(.12,-.86),vec2(.21,.58),vec2(-.15,.95),vec2(.90,-.31),vec2(-.91,-.36),vec2(.42,-.42),vec2(-.45,-.83),vec2(.72,.66),vec2(-.18,.14));
float h1(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
float shade(int i,vec3 S,float nl){if(S.x<0.||S.x>1.||S.y<0.||S.y>1.||S.z>1.)return LP[i].w<.5?1.:0.;float a=h1(P*91.)*6.283,s=0.;mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a));for(int k=0;k<12;k++)s+=shv(i,vec3(S.xy+R*PD[k]*LQ[i].z,S.z),LQ[i].w*(1.+2.*(1.-nl)));return s/12.;}
vec3 irr(vec3 n){return max(vec3(0),SH[0]+SH[1]*n.y+SH[2]*n.z+SH[3]*n.x+SH[4]*n.x*n.y+SH[5]*n.y*n.z+SH[6]*(3.*n.z*n.z-1.)+SH[7]*n.x*n.z+SH[8]*(n.x*n.x-n.y*n.y));}
vec3 sky(vec3 d,float l){float a=atan(d.x,-d.z)/6.28318+.5+skyt;return textureLod(tV,vec2(a,.5-asin(clamp(d.y,-1.,1.))/3.14159),l).rgb*skyg;}
vec4 nz(vec2 p){return texture(tN,p);}
vec3 bump(vec3 n,vec3 t,vec3 m,float k){t=normalize(t-n*dot(n,t));vec3 b=cross(n,t);m=m*2.-1.;return normalize(n+(t*m.x+b*m.y)*k);}
vec3 tri(sampler2D s,vec3 p,vec3 n,float k){vec3 w=pow(abs(n),vec3(4));w/=w.x+w.y+w.z;return texture(s,p.zy*k).rgb*w.x+texture(s,p.xz*k).rgb*w.y+texture(s,p.xy*k).rgb*w.z;}
void main(){
 vec3 V=normalize(eye-P),n=normalize(Nn);bool leaf=M>1.5&&M<2.5||(M>8.5&&M<9.5);if(dot(n,V)<0.&&M>.5)n=-n;vec3 a=C;float ro=.85,sp=.04,tr=T,ao=A;
 if(M<.5){ // earth: C.r grass and moss, C.g wetness, C.b trodden
  vec4 m=nz(P.xz*.11),m2=nz(P.xz*.83+.3),m3=nz(P.xz*3.1);vec2 q=P.xz*.62;vec2 q2=mat2(.8,.6,-.6,.8)*P.xz*.47+.37;
  float mixr=smoothstep(.40,.60,m.b);
  vec3 moss=mix(texture(tS,q).rgb,texture(tS,q2).rgb,mixr);moss*=moss;vec3 gs=mix(texture(tG,P.xz*.9).rgb,texture(tG,q2*1.7).rgb,mixr);gs*=gs;vec3 e=mix(texture(tE,P.xz*1.3).rgb,texture(tE,q2*2.1).rgb,mixr);e*=e;
  float hh=mix(texture(tSh,q).r,texture(tSh,q2).r,mixr);
  e=e*mix(vec3(.72,.60,.46),vec3(1.05,.90,.70),m2.r)*(.62+.75*m3.g)*(.8+.4*m.r);
  float gm=smoothstep(.35,.65,C.r+(hh-.5)*.55+(m2.b-.5)*.5);a=mix(e,mix(gs*vec3(.86,.80,.62),moss*vec3(.80,.86,.58),smoothstep(.3,.7,m.g))*(.75+.5*m2.g),gm);
  vec3 nt=mix(mix(texture(tEn,P.xz*1.3).rgb,texture(tEn,q2*2.1).rgb,mixr),mix(texture(tSn,q).rgb,texture(tSn,q2).rgb,mixr),gm);n=bump(n,vec3(1,0,0),nt,1.0);
  float w=clamp(C.g+wet*(.55+.9*(m2.a-.5)),0.,1.);a*=mix(1.,.42,w);ro=mix(.92,.30,w*w);sp=mix(.03,.045,w);float pud=smoothstep(.80,.97,C.g);n=normalize(mix(n,vec3(0,1,0),pud*.985));ro=mix(ro,.05,pud);a=mix(a,a*.45,pud);sp=mix(sp,.05,pud);
 }else if(M<1.5){ro=clamp(1.-T,.05,1.);tr=0.;}
 else if(M<2.5){a*=.75+.5*nz(P.xz*.7+P.y).r;ro=mix(.62,.34,wet);sp=.045;}
 else if(M<3.5){vec3 b=texture(tB,U).rgb;b*=b;a=b*C*2.;n=bump(n,vec3(0,1,0),texture(tBn,U).rgb,1.2);ro=.9;}
 else if(M<4.5){vec4 g=nz(vec2(U.x*.05,U.y*1.7));vec4 g2=nz(vec2(U.x*.4,U.y*9.));float pl=abs(fract(U.y*T)-.5);a*=(.45+.9*g.r)*(.65+.7*g2.g)*mix(.18,1.,smoothstep(.485,.455,pl));n=normalize(n+(g2.xyz-.5)*.35);ro=.86-.3*wet;tr=0.;}
 else if(M<5.5){vec4 g=nz(U*.23),g2=nz(U*1.9),g3=nz(U*7.);a*=(.55+.9*g.r)*(.72+.5*g2.g)*(.8+.4*g3.b);float dx=nz(U*1.9+vec2(.002,0)).g-g2.g,dy=nz(U*1.9+vec2(0,.002)).g-g2.g;n=normalize(n+vec3(dx,dy,dx)*4.*(1.-T*1.25));float cr=smoothstep(.012,.0,abs(nz(U*.5+g2.rg*.03).a-.5));a*=1.-.5*cr*step(.52,g.b)*(1.-T);ro=.95-T*(.6+.8*nz(P.xz*.31).g);tr=0.;}
 else if(M<6.5){vec4 g=nz(U*.35),g2=nz(vec2(U.x*2.,U.y*.3));float ru=smoothstep(.42,.70,g.r*.6+g2.g*.5);a=mix(a,vec3(.16,.065,.028)*(.6+g2.b),ru);ro=mix(.38,.9,ru);sp=mix(.35,.04,ru);tr=0.;}
 else if(M<7.5){O=vec4(C*T,1);G=vec4(n*.5+.5,length(eye-P));return;}
 else if(M<8.5){ // water
  vec2 q=P.xz;vec3 r1=nz(q*.21+time*.004).rgb-.5,r2=nz(q*.83-time*.006).rgb-.5;n=normalize(vec3((r1.x*.05+r2.x*.022),1,(r1.z*.05+r2.z*.022)));vec3 R=reflect(-V,n);
  vec2 s=gl_FragCoord.xy*px;vec3 rf=texture(tR,vec2(s.x+n.x*.35,s.y+n.z*.55)).rgb;float fr=.02+.98*pow(1.-max(dot(n,V),0.),5.);vec3 c=C*(irr(n)*amb*.8);for(int i=0;i<NL;i++){vec3 L,S;vec3 lc=lamp(i,P,L,S);if(LP[i].w<.5){vec3 H=normalize(L+V);c+=lc*shade(i,S,1.)*pow(max(dot(n,H),0.),700.)*9.;}}
  O=vec4(mix(c,rf,clamp(fr*1.0+.03,0.,1.)),1);G=vec4(n*.5+.5,length(eye-P));return;}
 else if(M>10.5){
  // Skin: fine surface variation with warmer diffuse falloff near the terminator.
  vec2 coord=P.xy+P.z*vec2(.43,.77);
  vec3 pores=nz(coord*1.5).rgb-.5;
  float tone=nz(coord*.038).g-.5;
  n=normalize(n+.064*pores);
  a*=1.+tone*vec3(.09,.15,.18)+.055*pores.r;
  sp=.029;ro=.48+.12*pores.g;tr=0.;
 }
 else if(M>9.5){ // an old tar road: small stones, cracks, patches, dust at the edges; C.g damp in the wheel tracks, C.b dust
  vec2 q=P.xz;vec4 g=nz(q*.16),g2=nz(q*1.3),g3=nz(q*5.3+.2),g4=nz(mat2(.8,.6,-.6,.8)*q*7.3+.7);float st=smoothstep(.52,.70,g4.b*.6+g3.a*.4);a=vec3(.100,.097,.093)*(.70+.6*g.r)*(.75+.5*g2.g);a=mix(a,vec3(.26,.24,.215)*(.6+.8*g3.r),st*.55);
  float pt=smoothstep(.565,.575,nz(q*.055+.31).r);a=mix(a,a*.45,pt*.8);float w=nz(q*.7).r*.05;float cr=smoothstep(.010,.002,abs(nz(q*.19+w).b-.5))+.7*smoothstep(.012,.003,abs(nz(q*.43+w+.4).g-.46))*step(.50,g.a);cr=clamp(cr*(1.-pt),0.,1.);a*=1.-.72*cr;
  a=mix(a,vec3(.21,.16,.11)*(.6+.7*g2.r),clamp(C.b*(.45+1.1*g3.g),0.,1.));float dm=clamp(C.g*(.35+1.3*g.a)+wet*.18,0.,1.)*(1.-C.b);a*=mix(1.,.55,dm);ro=mix(.88,.42,dm);sp=.05;
  vec2 e=vec2(.003,0);float h0=nz(q*5.3+.2).a+nz(mat2(.8,.6,-.6,.8)*q*7.3+.7).b;vec3 d=vec3(nz((q+e.xy)*5.3+.2).a+nz(mat2(.8,.6,-.6,.8)*(q+e.xy)*7.3+.7).b-h0,0,nz((q+e.yx)*5.3+.2).a+nz(mat2(.8,.6,-.6,.8)*(q+e.yx)*7.3+.7).b-h0);n=normalize(n-d*mix(1.3,.38,dm)-vec3(cr*.10,0,0));tr=0.;}
 else{a*=.7+.6*nz(vec2(U.x*3.,U.y*.2)+P.xz*.3).g;ro=mix(.6,.4,wet);sp=.05;}
 float nv=max(dot(n,V),.02);vec3 R=reflect(-V,n);vec3 F0=vec3(sp);if(M>5.5&&M<6.5)F0=mix(F0,a,.6);
 vec3 up=irr(n)*amb;if(leaf)up=mix(up,irr(vec3(0,1,0))*amb,.35)+irr(-n)*amb*tr*.35;
 vec3 c=a*up*ao;vec3 Fr=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);c+=sky(R,ro*8.)*amb*Fr*ao*(R.y<0.?.35:1.)*(M>9.5&&M<10.5?.22:1.);
 for(int i=0;i<NL;i++){vec3 L,S;vec3 lc=lamp(i,P,L,S);if(max(lc.r,max(lc.g,lc.b))<1e-5)continue;float d=dot(n,L),nl=max(d,0.);float s=shade(i,S,abs(d));if(s<=0.)continue;
  vec3 H=normalize(L+V);float nh=max(dot(n,H),0.),al=ro*ro,q=nh*nh*(al*al-1.)+1.,D=al*al/(3.14159*q*q),k=(ro+1.)*(ro+1.)/8.,g=1./((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.);vec3 f=F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.);
  vec3 dif=a*nl;
  if(M>10.5){
    vec3 wrap=vec3(.32,.155,.095);
    dif=a*max((d+wrap)/(1.+wrap),0.);
    dif+=a*vec3(.38,.07,.025)*pow(max(-d,0.),2.)*pow(1.-nv,2.);
  }
  if(leaf)dif=a*mix(nl,abs(d)*.55+.2,.5)+a*vec3(1.15,1.2,.6)*tr*max(-d,0.)*.75+a*tr*pow(max(dot(-V,L),0.),6.)*1.2;c+=lc*s*(dif*mix(ao,1.,.45)+min(D*g,30.)*f*nl*ao);}
 if(mirror==1){float r=length(eye-P);c=mix(fogc,c,exp(-r*fogd));}
 if(!(dot(c,c)<1e8))c=a*up;O=vec4(c,1);G=vec4(n*.5+.5,length(eye-P));}"""
SHV="""#version 330
in vec3 p;in vec4 i0;in vec4 i1;in vec2 i2;uniform mat4 VP;uniform vec3 off;void main(){float c=cos(i0.w),s=sin(i0.w);vec3 q=mat3(c,0,-s,0,1,0,s,0,c)*(p*i1.w);q.xz+=i2*q.y*(.6+.4*q.y/max(i1.w,.01));gl_Position=VP*vec4(q+i0.xyz+off,1);}"""
QV="""#version 330
in vec2 q;out vec2 u;void main(){u=q*.5+.5;gl_Position=vec4(q,0,1);}"""
CV="""#version 330
in vec2 q;uniform mat4 VP;uniform vec3 at,rt;uniform vec3 sz;out vec2 u;out vec3 P;void main(){u=vec2(q.x*.5+.5,.5-q.y*.5);P=at+rt*q.x*.5*sz.x+vec3(0,(q.y*.5+.5)*sz.y-sz.z,0);gl_Position=VP*vec4(P,1);}"""
CF="""#version 330
in vec2 u;in vec3 P;uniform sampler2D pic;uniform vec3 eye,mul;uniform float cut;layout(location=0) out vec4 O;layout(location=1) out vec4 G;void main(){vec4 c=texture(pic,u);if(c.a<cut)discard;vec3 k=c.rgb/max(c.a,1e-3);k=pow(k,vec3(2.2));O=vec4(k*mul*c.a,c.a);G=vec4(.5,.5,1.,length(eye-P));}"""
SKY="""#version 330
in vec2 u;out vec4 O;uniform mat4 IV;uniform sampler2D tV;uniform float skyg,skyt;uniform vec3 eye;void main(){vec4 h=IV*vec4(u*2.-1.,1,1);vec3 d=normalize(h.xyz/h.w-eye);float a=atan(d.x,-d.z)/6.28318+.5+skyt;O=vec4(textureLod(tV,vec2(a,.5-asin(clamp(d.y,-1.,1.))/3.14159),0).rgb*skyg,1);}"""
AO="""#version 330
in vec2 u;out float O;uniform sampler2D tG;uniform vec2 px;uniform float f;uniform vec2 jt;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
void main(){vec4 g=texture(tG,u);float d=g.w;if(d<=0.||d>60.){O=1.;return;}float o=0.,a=h(gl_FragCoord.xy+jt)*6.28;for(int k=0;k<2;k++){float R=(k==0?.10:.45)*f/d;R=clamp(R,.002,.12);for(int i=0;i<10;i++){float r=(float(i)+.5)/10.;vec2 s=vec2(cos(a+float(i)*2.4),sin(a+float(i)*2.4))*sqrt(r)*R;s.y*=px.y/px.x;float q=texture(tG,u+s).w;float z=d-q,w=k==0?.10:.45;o+=(q>0.&&z>.012*d*.2+.008)?smoothstep(w*3.,w*.6,z):0.;}}O=1.-o/20.*.95;}"""
FOG="""#version 330
in vec2 u;layout(location=0) out vec4 O;uniform sampler2D tG;uniform mat4 IV;uniform vec3 eye,fogc;uniform float dens,top,flr,far,time;uniform vec4 HZ;uniform int steps;uniform vec2 jt;"""+COMMON+"""
float ns(vec3 p){vec2 q=p.xz*.045+vec2(time*.004,0);return texture(tN,q+p.y*.03).r*.6+texture(tN,p.xz*.17-p.y*.11+vec2(0,time*.007)).g*.4;}
float hs(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec4 h=IV*vec4(u*2.-1.,1,1);vec3 d=normalize(h.xyz/h.w-eye);float D=texture(tG,u).w;if(D<=0.)D=far;D=min(D,far);float j=hs(gl_FragCoord.xy+jt),T=1.;vec3 S=vec3(0);float t0=.15;
 for(int i=0;i<steps;i++){float a=(float(i)+j)/float(steps),t=D*a*a*.75+D*a*.25,dt=D*(1.5*a+.25)/float(steps);vec3 p=eye+d*t;float k=dens*exp(-max(p.y-flr,0.)/top)*(.25+1.5*smoothstep(.30,.72,ns(p)));vec3 l=fogc;
  for(int n=0;n<NL;n++){if(HZ[n]<=0.||LP[n].w>.5)continue;vec3 L,s;vec3 c=lamp(n,p,L,s);float e=dot(d,L),ph=mix((1.-.45)/pow(1.45-1.27*e*.98,1.5)*.30,.28,.35);float v=(s.x<0.||s.x>1.||s.y<0.||s.y>1.)?(LP[n].w<.5?1.:0.):shv(n,s,LQ[n].w*.5);l+=c*v*ph*HZ[n]*(LP[n].w<.5?1.:min(1.,dot(LP[n].xyz-p,LP[n].xyz-p)*1.6+.10));}
  float q=exp(-k*dt);S+=T*(1.-q)*l;T*=q;}
 for(int n=0;n<NL;n++){if(HZ[n]<=0.||LP[n].w<.5)continue;vec3 q=LP[n].xyz-eye;float m=dot(q,d),R=max(length(q-d*m),.004),a=atan((t0-m)/R),b=atan((D-m)/R);const int K=72; // samples gather where the lamp is near
  for(int i=0;i<K;i++){float x=R*tan(clamp(mix(a,b,(float(i)+j)/float(K)),-1.5705,1.5705)),t=m+x,dt=(b-a)/float(K)*(R*R+x*x)/R;if(!(abs(x)<200.)||!(dt<50.))continue;vec3 p=eye+d*t;float k=dens*exp(-max(p.y-flr,0.)/top)*(.25+1.5*smoothstep(.30,.72,ns(p)));vec3 L,s;vec3 c=lamp(n,p,L,s);float r2=dot(LP[n].xyz-p,LP[n].xyz-p),e=dot(d,L),ph=mix(.55/pow(max(1.45-1.24*e,.05),1.5)*.30,.28,.35);vec3 z=exp(-dens*.7*t)*k*dt*c*shv(n,s,LQ[n].w*.5)*ph*HZ[n]*min(1.,r2*1.6+.05);if(dot(z,z)<1e8)S+=z;}}
 O=vec4(S,T);}"""
END="""#version 330
in vec2 u;out vec4 O;uniform sampler2D tC,tA,tF,tG;uniform vec2 px;uniform float focus,blur,ex;
vec3 at(vec2 q){vec4 f=texture(tF,q);return texture(tC,q).rgb*mix(1.,texture(tA,q).r,.80)*f.a+f.rgb;}
void main(){float d=texture(tG,u).w;d=d<=0.?200.:d;float r=clamp(abs(1.-focus/d)*blur*4.,0.,5.);if(r<.6){O=vec4(at(u)*ex,1);return;}vec3 c=vec3(0);float w=0.;for(int i=0;i<28;i++){float k=sqrt((float(i)+.5)/28.)*r,a=float(i)*2.39996;vec2 q=clamp(u+vec2(cos(a),sin(a))*k*px,px*3.,1.-px*3.);float e=texture(tG,q).w;e=e<=0.?200.:e;float z=clamp(abs(1.-focus/e)*blur*4.,0.,5.);float m=e>=d-.05*d?1.:smoothstep(k-1.,k,z);c+=at(q)*m;w+=m;}O=vec4(c/max(w,.01)*ex,1);}"""

# one of many slightly shifted pictures; bright specks weigh less, so a shining blade of grass cannot flash
ACC="""#version 330
in vec2 u;out vec4 O;uniform sampler2D tC;void main(){vec3 c=min(max(texture(tC,u).rgb,0.),vec3(40.));if(!(dot(c,c)<1e8))c=vec3(0);float w=1./(1.+max(c.r,max(c.g,c.b)));O=vec4(c*w,w);}"""
RES="""#version 330
in vec2 u;out vec4 O;uniform sampler2D tC;void main(){vec4 c=texture(tC,u);O=vec4(c.rgb/max(c.a,1e-5),1);}"""
def halton(i,b):
    f,r=1.0,0.0
    while i: f/=b; r+=f*(i%b); i//=b
    return r

def inst(rows):
    """rows of x, y, z, yaw, scale, tint r g b, lean x z"""
    r=np.atleast_2d(np.asarray(rows,"f4")); return np.concatenate([r[:,:4],r[:,5:8],r[:,4:5],r[:,8:10]],1).astype("f4")
ONE=inst([[0,0,0,0,1,1,1,1,0,0]])

def tile_noise(n=1024,seed=1):
    r=np.random.default_rng(seed); o=[]
    for b in(2.4,1.8,2.9,3.2):
        f=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.rfftfreq(n)[None]); f[0,0]=1; z=np.fft.irfft2((r.normal(size=f.shape)+1j*r.normal(size=f.shape))/f**(b/2+.5)*(f>2/n),(n,n)); z=(z-z.mean())/z.std(); o.append(np.clip(.5+z*.19,0,1))
    return np.stack(o,-1).astype("f4")

def sh(env):
    """Light from every side of a sky picture, for surfaces turned any way."""
    e=cv2.resize(env,(128,64),interpolation=cv2.INTER_AREA).astype(float); th=(np.arange(64)+.5)/64*pi; ph=((np.arange(128)+.5)/128-.5)*2*pi; y=np.cos(th)[:,None]*np.ones(128); s=np.sin(th)[:,None]; x=s*np.sin(ph); z=-s*np.cos(ph); w=s*(pi/64)*(2*pi/128)
    B=[(.282095*np.ones_like(x),pi),(.488603*y,2*pi/3),(.488603*z,2*pi/3),(.488603*x,2*pi/3),(1.092548*x*y,pi/4),(1.092548*y*z,pi/4),(.315392*(3*z*z-1),pi/4),(1.092548*x*z,pi/4),(.546274*(x*x-y*y),pi/4)]; K=[.282095,.488603,.488603,.488603,1.092548,1.092548,.315392,1.092548,.546274]
    return np.array([(e*(b*w)[...,None]).sum((0,1))*a*k/pi for (b,a),k in zip(B,K)],"f4")

class Kept(dict):
    """What lies on the graphics card. Emptying it gives the memory back; a plain dict only forgets where it was."""
    def clear(s):
        done=set()
        for v in s.values():
            for x in v:
                if hasattr(x,"release") and id(x) not in done: done.add(id(x)); x.release()
        super().clear(); s.__dict__.pop("used",None)
    def rest(s,now,k=None,most=45):
        """rest(now,k): picture k is in use. rest(now): pictures not seen for a while go; a film makes thousands of them."""
        u=s.__dict__.setdefault("used",{})
        if k is not None: u[k]=now; return
        for k in [k for k,t in u.items() if now-t>most]:
            u.pop(k); v=s.pop(k,None)
            for x in v or ():
                if hasattr(x,"release"): x.release()

class Film:
    def __init__(s,W_=1920,H_=1080,ss=1.6,ctx=None,shadow=3072,steps=96):
        s.sh,s.steps,s.quick,s.many,s.grass_shadow=shadow,steps,False,1,False  # quick: grass throws no shadows; many: pictures laid over each other for one calm frame
        if ctx is None:
            from stickman.render import context; ctx=context()
        c=s.c=ctx; s.W,s.H,s.w,s.h=W_,H_,int(W_*ss),int(H_*ss); s.P=c.program(vertex_shader=VS,fragment_shader=FS); s.S=c.program(vertex_shader=SHV,fragment_shader="#version 330\nvoid main(){}")
        s.quad=c.buffer(np.array([-1,-1,3,-1,-1,3],"f4").tobytes()); s.sq=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],"f4").tobytes())
        for k,f in(("Sk",SKY),("Ao",AO),("Fg",FOG),("En",END),("Ac",ACC),("Re",RES)): setattr(s,k,c.program(vertex_shader=QV,fragment_shader=f))
        s.Cd=c.program(vertex_shader=CV,fragment_shader=CF); s.va={k:c.vertex_array(getattr(s,k),[(s.quad,"2f","q")]) for k in("Sk","Ao","Fg","En","Ac","Re")}; s.cq=c.vertex_array(s.Cd,[(s.sq,"2f","q")])
        def tx(n,srgb=False):
            i=cv2.imread(str(TEX/n))[...,::-1].copy(); t=c.texture(i.shape[1::-1],3,i.tobytes()); t.build_mipmaps(); t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); t.anisotropy=8; return t
        s.T=dict(tS=tx("moss_soil.jpg"),tSn=tx("moss_soil_n.jpg"),tSh=tx("moss_soil_h.jpg"),tE=tx("earth.jpg"),tEn=tx("earth_n.jpg"),tG=tx("grass_soil.jpg"),tGn=tx("grass_soil_n.jpg"),tB=tx("bark.jpg"),tBn=tx("bark_n.jpg"))
        n=tile_noise(); t=c.texture((1024,1024),4,(n*255).astype("u1").tobytes()); t.build_mipmaps(); t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); s.T["tN"]=t
        ht=lambda a,b,k,d="f2":c.texture((a,b),k,dtype=d)
        s.col,s.g=ht(s.w,s.h,4),ht(s.w,s.h,4,"f4"); s.fb=c.framebuffer([s.col,s.g],c.depth_renderbuffer((s.w,s.h))); s.rc=ht(W_,H_,4); s.rg=ht(W_,H_,4,"f4"); s.rf=c.framebuffer([s.rc,s.rg],c.depth_renderbuffer((W_,H_)))
        s.ao=ht(s.w//2,s.h//2,1); s.af=c.framebuffer([s.ao]); s.fo=ht(W_,H_,4); s.ff=c.framebuffer([s.fo]); s.ou=ht(s.w,s.h,4); s.of=c.framebuffer([s.ou]); s.sm=[]
        for t in(s.col,s.g,s.rc,s.rg,s.ao,s.fo): t.repeat_x=t.repeat_y=False
        for t in(s.g,s.rg): t.filter=(gl.NEAREST,gl.NEAREST)  # never mix the depth of a leaf with the sky behind it
        for _ in range(4): d=c.depth_texture((shadow,shadow)); d.compare_func="<="; d.filter=(gl.LINEAR,gl.LINEAR); s.sm.append((d,c.framebuffer(depth_attachment=d)))
        s.kept=Kept(); s.n=0
    def load(s,m):
        k=(id(m[0]),id(m[2]))
        if k not in s.kept:
            v,i,r=m[:3]; a=s.c.buffer(v.astype("f4").tobytes()); b=s.c.buffer(i.astype("u4").tobytes()); q=s.c.buffer(r.tobytes()); 
            s.kept[k]=(m,s.c.vertex_array(s.P,[(a,F,*N),(q,"4f 4f 2f/i","i0","i1","i2")],b),s.c.vertex_array(s.S,[(a,"3f 44x","p"),(q,"4f 4f 2f/i","i0","i1","i2")],b),len(r),a,b,q)
        if len(m[2])==1: s.kept.rest(s.n,k)   # doors and wheels get a new place every frame; the old ones go
        return s.kept[k][:4]+((m[3] if len(m)>3 else (0,0,0)),)
    def set(s,p,**kw):
        for k,v in kw.items():
            if k in p:
                if isinstance(v,(int,float)): p[k].value=v
                elif isinstance(v,np.ndarray): p[k].write(v.astype("f4").tobytes())
                else: p[k].value=v
    def bind(s,p,tex):
        for i,(k,t) in enumerate(tex.items()):
            if k in p: t.use(i); p[k].value=i
    def cards(s,L,VP,eye,rt,cut,shadow=False):
        for q in sorted(L.sheets,key=lambda q:-np.linalg.norm(np.subtract(q.at,L.eye))):
            k=id(q.pic)
            if k not in s.kept: h,w=q.pic.shape[:2]; t=s.c.texture((w,h),4,q.pic.tobytes()); t.build_mipmaps(); t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); t.repeat_x=t.repeat_y=False; s.kept[k]=(q.pic,t)
            s.kept.rest(s.n,k); t=s.kept[k][1]; h,w=q.pic.shape[:2]; t.use(15); g=q.glow; s.set(s.Cd,VP=VP.T,at=tuple(q.at),rt=tuple(rt),sz=(q.high*w/h,q.high,q.foot),pic=15,eye=tuple(eye),mul=(g,g,g) if isinstance(g,(int,float)) else tuple(g),cut=cut); s.cq.render(gl.TRIANGLE_STRIP)
    def shot(s,L,time=0.0,later=False):
        """later: does not wait for the card. Returns a ticket; fetch(ticket) gives the raw light and develops it, best a frame or two after."""
        s.n+=1; s.kept.rest(s.n); c=s.c; c.enable(gl.DEPTH_TEST); M=[s.load(m) for m in L.meshes]; eye=np.array(L.eye,float); asp=s.W/s.H; V=look(eye,L.at); VP=persp(L.fov,asp)@V
        env=L.sky.astype("f4"); k=id(L.sky)
        if k not in s.kept: t=c.texture(env.shape[1::-1],3,env.tobytes(),dtype="f4"); t.build_mipmaps(); t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); t.repeat_y=False; s.kept[k]=(L.sky,t)
        tv=s.kept[k][1]; lm,lp,ld,lc,lq,hz=[np.zeros(x,"f4") for x in((4,16),(4,4),(4,3),(4,3),(4,4),4)]
        for i,l in enumerate(L.lamps):
            if l.kind=="sun":
                d=np.array(l.pos,float); d/=np.linalg.norm(d); a=np.array(l.aim,float); m=ortho(l.size,l.size,.1,120)@look(a+d*60,a,(0,1,0) if abs(d[1])<.95 else (1,0,0)); lp[i]=(*d,0); lq[i]=(0,0,l.blur/s.sh*20/l.size*3,.0009)
            else:
                a=np.array(l.aim,float)-l.pos; a/=np.linalg.norm(a); m=persp(min(150,l.cone*2+6),1,.06,l.reach)@look(l.pos,l.aim,(0,1,0) if abs(a[1])<.95 else (1,0,0)); lp[i]=(*l.pos,1); ld[i]=a; co=np.cos(radians(l.cone)); lq[i]=(co,co+(1-co)*l.soft+1e-4,l.blur/s.sh*3,.0006)
            lm[i]=m.T.ravel(); lc[i]=l.color; hz[i]=l.haze; d,f=s.sm[i]; f.use(); f.clear(depth=1.0); s.S["VP"].write(m.T.astype("f4").tobytes()); c.disable(gl.CULL_FACE)
            for _,_,va,n,o in M:
                if s.quick and not s.grass_shadow and n>300: continue
                s.S['off'].value=tuple(o); va.render(instances=n)
            r=np.cross((0,1,0),(np.array(l.pos,float) if l.kind=="sun" else np.array(l.pos,float)-l.aim)); r/=max(np.linalg.norm(r),1e-6); r=np.array([V[0,0],0,V[0,2]]) if np.linalg.norm(r)<.1 else r
            f.color_mask=(); s.cards(L,m,eye,r,.5)
        ligh=dict(LM=lm,LP=lp,LD=ld,LC=lc,LQ=lq,NL=len(L.lamps)); fogc=np.array(L.fog_color)*L.fog_sky
        tex={**s.T,"tV":tv,**{f"sm{i}":s.sm[i][0] for i in range(4)}}; S=sh(env)*L.sky_gain
        if L.sky_turn: r=L.sky_turn*2*pi; e2=np.roll(env,-int(round(L.sky_turn*env.shape[1])),1); S=sh(e2)*L.sky_gain
        def scene(fb,VP,eye,V,mir,size):
            fb.use(); fb.clear(0,0,0,0); c.disable(gl.DEPTH_TEST); c.disable(gl.BLEND); tv.use(0); s.set(s.Sk,IV=np.linalg.inv(VP).T,tV=0,skyg=L.sky_gain,skyt=L.sky_turn,eye=tuple(eye)); fb.color_mask=((True,)*4,(False,)*4); s.va["Sk"].render(); fb.color_mask=((True,)*4,(True,)*4); c.enable(gl.DEPTH_TEST)
            if mir: c.enable_direct(0x3000)
            p=s.P; t=dict(tex); t["tR"]=s.rc if not mir else s.T["tN"]; s.bind(p,t); s.set(p,VP=VP.T,eye=tuple(eye),SH=S,px=(1/size[0],1/size[1]),skyg=L.sky_gain,skyt=L.sky_turn,amb=L.ambient,wet=L.wet,time=time,mirror=int(mir),fogc=tuple(fogc),fogd=L.fog*.8,clipy=(L.water or 0)+.0,clips=1.0 if mir else 0.0,**ligh)
            for m,va,_,n,o in M:
                if mir and m[0][0,11]==WATER: continue
                p['off'].value=tuple(o); va.render(instances=n)
            if mir: c.disable_direct(0x3000)
            c.enable(gl.BLEND); c.blend_func=(gl.ONE,gl.ONE_MINUS_SRC_ALPHA); fb.color_mask=((True,)*4,(False,)*4); fb.depth_mask=False; s.cards(L,VP,eye,(V[0,0],0,V[0,2]),.004); fb.depth_mask=True; c.disable(gl.BLEND);  # glass and breath leave no depth behind
            fb.color_mask=((False,)*4,(True,)*4); c.depth_func="<="; s.cards(L,VP,eye,(V[0,0],0,V[0,2]),.5); c.depth_func="<"; fb.color_mask=((True,)*4,(True,)*4)
        for k_ in range(s.many):
            J=np.eye(4); jt=(0.0,0.0)
            if s.many>1:  # shifts of up to 0.6 of a finished pixel, always the same ones, so nothing swims from frame to frame
                J[0,3],J[1,3]=(halton(k_+1,2)-.5)*2.4/s.W,(halton(k_+1,3)-.5)*2.4/s.H; jt=(5.588238*k_,3.141*k_)
            Pj=J@persp(L.fov,asp) if s.many==1 else persp(L.fov,asp); VPj=(J@Pj@V) if s.many>1 else VP
            if L.water is not None:
                e=eye.copy(); e[1]=2*L.water-e[1]; Fm=np.diag([1,-1,1,1.]); Fm[1,3]=2*L.water; Vm=V@Fm; scene(s.rf,VPj@Fm,e,V,True,(s.W,s.H))
            scene(s.fb,VPj,eye,V,False,(s.w,s.h)); c.disable(gl.DEPTH_TEST)
            s.af.use(); s.g.use(0); s.set(s.Ao,tG=0,px=(1/s.w,1/s.h),f=.5/tan(radians(L.fov)/2),jt=jt); s.va["Ao"].render()
            s.ff.use(); s.bind(s.Fg,{"tG":s.g,"tN":s.T["tN"],**{f"sm{i}":s.sm[i][0] for i in range(4)}}); s.set(s.Fg,IV=np.linalg.inv(VPj).T,eye=tuple(eye),fogc=tuple(fogc),dens=L.fog,top=L.fog_top,flr=L.fog_floor,far=90.0,time=time,HZ=hz,steps=s.steps,jt=jt,**ligh); s.va["Fg"].render()
            s.of.use(); s.bind(s.En,dict(tC=s.col,tA=s.ao,tF=s.fo,tG=s.g)); s.set(s.En,px=(1/s.w,1/s.h),focus=L.focus,blur=L.blur*s.h/1080,ex=L.exposure); s.va["En"].render()
            if s.many>1:
                if not hasattr(s,"ac"): s.ac=c.texture((s.w,s.h),4,dtype="f4"); s.acf=c.framebuffer([s.ac])
                s.acf.use()
                if k_==0: s.acf.clear(0,0,0,0)
                c.enable(gl.BLEND); c.blend_func=(gl.ONE,gl.ONE); s.ou.use(0); s.set(s.Ac,tC=0); s.va["Ac"].render(); c.disable(gl.BLEND)
        if s.many>1: s.of.use(); s.ac.use(0); s.set(s.Re,tC=0); s.va["Re"].render()
        if later and s.quick:
            if not hasattr(s,"boxes"): s.boxes=[]
            b=s.boxes.pop() if s.boxes else c.buffer(reserve=s.w*s.h*8); s.ou.read_into(b); return b,L.grade
        if s.quick: return s.quick_develop(s.ou.read(),L.grade)
        im=np.frombuffer(s.ou.read(),"f2").reshape(s.h,s.w,4)[::-1,:,:3].astype("f4"); return s.develop(im,L.grade)
    def fetch(s,ticket): b,g=ticket; raw=b.read(); s.boxes.append(b); return raw,g   # on the thread that draws; quick_develop(*...) may run on another
    def forget(s,pics):
        """Throws pictures away that are drawn anew for every frame."""
        for q in pics:
            k=s.kept.pop(id(q),None)
            if k: k[1].release()
    def quick_develop(s,raw,g):
        """The same as develop, about twenty times faster: wide glows at a small size, the sums in C, grain and edge kept."""
        import ctypes, subprocess, tempfile, os
        P=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        if not hasattr(Film,"_c") and __import__("shutil").which("gcc") is None: return s.develop(np.frombuffer(raw,"f2").reshape(s.h,s.w,4)[::-1,:,:3].astype("f4"),g)   # no compiler, such as on Windows: slower, the same picture
        if not hasattr(Film,"_c"):
            so=os.path.join(tempfile.mkdtemp(),"develop.so"); src=os.path.join(os.path.dirname(os.path.abspath(__file__)),"develop.c"); subprocess.run(["gcc","-O3","-march=native","-ffast-math","-shared","-fPIC",src,"-o",so,"-lm"],check=True); Film._c=ctypes.CDLL(so)
        im=np.frombuffer(raw,np.int16).reshape(s.h,s.w,4)[::-1,:,:3]; im=cv2.convertFp16(np.ascontiguousarray(im)) if hasattr(cv2,"convertFp16") else np.frombuffer(im.tobytes(),"f2").reshape(s.h,s.w,3).astype("f4")
        if not np.isfinite(im.sum()): bad=~np.isfinite(im).all(-1); im=np.nan_to_num(im,posinf=50); im[bad]=cv2.blur(im,(5,5))[bad]
        im=cv2.min(im,(30.,30.,30.,30.)); im[:,-2:]=im[:,-3:-2]; im[:,:2]=im[:,2:3]; im[:2]=im[2:3]; im[-2:]=im[-3:-2]; im=cv2.resize(im,(s.W,s.H),interpolation=cv2.INTER_AREA)
        k=g.get("knee",.9); b=cv2.max(cv2.subtract(im,(k,k,k,k)),0.0); q=cv2.resize(b,(s.W//4,s.H//4),interpolation=cv2.INTER_AREA); e=cv2.resize(q,(s.W//16,s.H//16),interpolation=cv2.INTER_AREA); up=lambda a,z:cv2.resize(a,z,interpolation=cv2.INTER_LINEAR)
        z=s.H/1080; q=cv2.GaussianBlur(q,(0,0),5/4*z)*.35+cv2.GaussianBlur(q,(0,0),18/4*z)*.30+up(cv2.GaussianBlur(e,(0,0),60/16*z)*.35,(s.W//4,s.H//4)); q=np.ascontiguousarray(up(q,(s.W,s.H)))
        key=(g.get("edge",.28),g.get("grain",.007))
        if getattr(s,"_ek",None)!=key: y,x=np.mgrid[-1:1:s.H*1j,-1:1:s.W*1j]; s._ek=key; s._e=np.ascontiguousarray((1-key[0]*np.clip((x*x*.9+y*y*.7)/1.6,0,1)**1.4).astype("f4")); s._g=np.ascontiguousarray(np.random.default_rng(1).normal(0,key[1],(s.H,s.W)).astype("f4"))
        a=np.array([g.get("sat",1.05),g.get("contrast",1.0),g.get("bloom",.5),*g.get("shadow",(0,0,0)),*g.get("light",(0,0,0))],"f4"); o=np.empty((s.H,s.W,3),"u1"); im=np.ascontiguousarray(im); Film._c.develop(P(im),P(q),P(s._e),P(s._g),s.H*s.W,P(a),o.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))); return o
    def develop(s,im,g):
        """From light to film: size, glow round lamps, curve, colour, grain."""
        bad=~np.isfinite(im).all(-1); im=np.nan_to_num(im,posinf=50); im[bad]=cv2.blur(im,(5,5))[bad] if bad.any() else 0; im=np.minimum(im,30); im[:,-2:]=im[:,-3:-2]; im[:,:2]=im[:,2:3]; im[:2]=im[2:3]; im[-2:]=im[-3:-2]; im=cv2.resize(im,(s.W,s.H),interpolation=cv2.INTER_AREA); b=np.maximum(im-g.get("knee",.9),0); q=0
        for r,k in((5,.35),(18,.30),(60,.35)): q=q+cv2.GaussianBlur(b,(0,0),r)*k
        im=im+q*g.get("bloom",.5); a=im*.62; im=np.clip((a*(2.51*a+.03))/(a*(2.43*a+.59)+.14),0,1); im=im**(1/2.2)
        l=im@np.array([.299,.587,.114],"f4"); im=l[...,None]+(im-l[...,None])*g.get("sat",1.05); sh_,hi=np.array(g.get("shadow",(0,0,0)),"f4"),np.array(g.get("light",(0,0,0)),"f4"); im=im+sh_*(1-l[...,None])**2+hi*l[...,None]**2; c=g.get("contrast",1.0); im=(im-.42)*c+.42
        y,x=np.mgrid[-1:1:s.H*1j,-1:1:s.W*1j]; im=im*(1-g.get("edge",.28)*np.clip((x*x*.9+y*y*.7)/1.6,0,1)**1.4)[...,None]; im=im+np.random.default_rng(1).normal(0,g.get("grain",.007),(s.H,s.W,1)); return (np.clip(im,0,1)*255+.5).astype("u1")
