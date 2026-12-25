struct Prim{float m[12];float h[3];float r;float c[3];float rough;float e;int shape,mat,tex;};
struct Sky{float top[3];float hor[3];float glow[3];float g[3];float fog;};
struct Light{float p[3];float rad;float c[3];};
struct v3{float x,y,z;};
inline v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
inline v3 operator+(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
inline v3 operator-(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
inline v3 operator*(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
inline v3 operator*(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}
inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
inline v3 norm(v3 a){return a*rsqrt(dot(a,a)+1e-12);}
inline float lerp(float t,float a,float b){return a+(b-a)*t;}
inline float frac(float x){return x-floor(x);}
inline float rnd(varying unsigned int &s){s=s*1664525+1013904223;unsigned int t=s;t^=t>>16;t*=0x7feb352d;t^=t>>15;return (t>>8)*(1.f/16777216.f);}
inline float sdf(v3 q,uniform const Prim &p){float x,y,z;
 if(p.shape==0){x=abs(q.x)-p.h[0]+p.r;y=abs(q.y)-p.h[1]+p.r;z=abs(q.z)-p.h[2]+p.r;}
 else{x=sqrt(q.x*q.x+q.z*q.z)-p.h[0]+p.r;y=abs(q.y)-p.h[1]+p.r;z=-1;}
 float a=max(x,0.f),b=max(y,0.f),c=max(z,0.f);return sqrt(a*a+b*b+c*c)+min(max(x,max(y,z)),0.f)-p.r;}
inline v3 loc(v3 a,uniform const Prim &p,uniform float w){ // world to local, rotation is orthonormal
 v3 d=V(a.x-w*p.m[3],a.y-w*p.m[7],a.z-w*p.m[11]);
 return V(p.m[0]*d.x+p.m[4]*d.y+p.m[8]*d.z,p.m[1]*d.x+p.m[5]*d.y+p.m[9]*d.z,p.m[2]*d.x+p.m[6]*d.y+p.m[10]*d.z);}
inline float hit(v3 o,v3 d,uniform const Prim &p,float tmax){
 v3 lo=loc(o,p,1),ld=loc(d,p,0);v3 iv=V(1/ld.x,1/ld.y,1/ld.z);
 float ax=(-lo.x)*iv.x,ay=(-lo.y)*iv.y,az=(-lo.z)*iv.z,kx=abs(iv.x)*p.h[0],ky=abs(iv.y)*p.h[1],kz=abs(iv.z)*p.h[2];
 float tn=max(max(ax-kx,ay-ky),az-kz),tf=min(min(ax+kx,ay+ky),az+kz);float res=1e9;
 cif(tn<tf&&tf>1e-3&&tn<tmax){float t=max(tn,0.f);bool done=false;
  for(uniform int i=0;i<14;i++){float e=sdf(lo+ld*t,p);if(!done){if(e<4e-4)done=true;else t+=e;}if(t>tf)done=true;if(all(done))break;}
  if(t<=tf&&t>1e-3&&t<tmax)res=t;}
 return res;}
struct Grp{float lo[3],hi[3];int a,b;};
inline bool box(v3 o,v3 iv,uniform const Grp &g,float tmax){
 float x0=(g.lo[0]-o.x)*iv.x,x1=(g.hi[0]-o.x)*iv.x,y0=(g.lo[1]-o.y)*iv.y,y1=(g.hi[1]-o.y)*iv.y,z0=(g.lo[2]-o.z)*iv.z,z1=(g.hi[2]-o.z)*iv.z;
 float n=max(max(min(x0,x1),min(y0,y1)),min(z0,z1)),f=min(min(max(x0,x1),max(y0,y1)),max(z0,z1));return n<=f&&f>0&&n<tmax;}
float trace(v3 o,v3 d,uniform const Prim P[],uniform const Grp G[],uniform int ng,varying int &id,float tmax,uniform bool shadow){
 float t=tmax;id=-1;v3 iv=V(1/d.x,1/d.y,1/d.z);
 for(uniform int g=0;g<ng;g++){cif(box(o,iv,G[g],t)){
  for(uniform int i=G[g].a;i<G[g].b;i++){if(shadow&&P[i].e>0)continue;float u=hit(o,d,P[i],t);if(u<t){t=u;id=i;}}}
  if(shadow&&all(id>=0))break;}
 return t;}
inline float h2(float x,float y){float a=sin(x*127.1f+y*311.7f)*43758.5453f;return a-floor(a);}
inline float ns(float x,float y){float i=floor(x);float j=floor(y);float f=x-i;float g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);return lerp(g,lerp(f,h2(i,j),h2(i+1,j)),lerp(f,h2(i,j+1),h2(i+1,j+1)));}
inline v3 sky(v3 d,uniform const Sky &S){float h=max(d.y,0.f);float k=1-pow(1-h,3.5f);v3 a=V(S.hor[0],S.hor[1],S.hor[2]),b=V(S.top[0],S.top[1],S.top[2]);v3 c=a+(b-a)*k;
 float w=ns(d.x*5/(h+.15f)+3,d.z*9/(h+.15f))*.6f+ns(d.x*13/(h+.15f),d.z*24/(h+.15f))*.4f;w=max(w-.5f,0.f)*1.8f*min(1.f,h*7);c=c+V(S.glow[0],S.glow[1],S.glow[2])*(w*.35f);
 float m=max(d.x*S.g[0]+d.y*S.g[1]+d.z*S.g[2],0.f);return c+V(S.glow[0],S.glow[1],S.glow[2])*pow(m,10.f);}
void surf(v3 p,int id,uniform const Prim P[],uniform const float face[],uniform int fs,varying v3 &n,varying v3 &c,varying float &ro,varying float &em){
 foreach_unique(i in id){uniform const Prim &q=P[i];v3 l=loc(p,q,1);uniform float e=.0015;
  float s=sdf(l,q);v3 g=norm(V(sdf(l+V(e,0,0),q)-sdf(l-V(e,0,0),q),sdf(l+V(0,e,0),q)-sdf(l-V(0,e,0),q),sdf(l+V(0,0,e),q)-sdf(l-V(0,0,e),q)));
  c=V(q.c[0],q.c[1],q.c[2]);ro=q.rough;em=q.e;
  float u=l.x,v=l.y;if(abs(g.x)>.7){u=l.z;}if(abs(g.y)>.7){v=l.z;}
  if(q.mat==1){float r=floor(v*2.2f);float k=ns(u*1.1f+r*7.3f,v*26+ns(u*2,v*5)*3);float gap=abs(frac(v*2.2f)-.5f);c=c*(.62f+.55f*k)*(.85f+.3f*h2(r,3));if(gap>.485f)c=c*.25f;ro+=.15f*k;}
  if(q.mat==2){float a=u*58,b=v*46;float w=sin(a)*sin(b+(sin(a)>0?1.57f:0.f));g=norm(g+V(cos(a)*sin(b),sin(a)*cos(b),0)*.16f);c=c*(.86f+.16f*w);}
  if(q.mat==3){float w=sin(u*9);c=c*(w>0?1.f:.86f);c=c*(.93f+.1f*ns(u*30,v*30));}
  if(q.tex>=0&&g.z>.55f){float x=(l.x/q.h[0]*.5f+.5f)*(fs-1),y=(.5f-l.y/q.h[1]*.5f)*(fs-1);int xi=clamp((int)x,0,fs-1),yi=clamp((int)y,0,fs-1);int k=((q.tex*fs+yi)*fs+xi)*4;float a=face[k+3];c=c*(1-a)+V(face[k],face[k+1],face[k+2])*a;ro=lerp(a,ro,.95f);}
  if(q.mat==7){float f=l.y/q.h[1]*.5f+.5f;c=c*V(1.15f,1.1f-.45f*f,1-.75f*f);}
  if(q.mat==8){float a=ns(u*.9f,v*.9f),b=ns(u*9,v*9);c=c*(.75f+.3f*a+.2f*b);float sx=abs(frac(u*.5f)-.5f),sy=abs(frac(v*.5f)-.5f);}
  if(q.mat==9){float y=v*3.2f;float o=floor(y)*.5f;float x=u*2.2f+o;c=c*(.78f+.35f*h2(floor(x),floor(y)));float ed=frac(y);c=c*(ed<.12f?.45f:1.f);g=norm(g+V(0,(ed-.5f)*.25f,0));}
  if(q.mat==10){float ed=frac(v*2.6f);c=c*(ed<.08f?.6f:1.f);}
  if(q.mat==6){float w=ns(u*34+ns(u*3,v*2)*4,v*2.5f);c=c*(.6f+.7f*w);g=norm(g+V((w-.5f)*.35f,0,0));}
  n=norm(V(q.m[0]*g.x+q.m[1]*g.y+q.m[2]*g.z,q.m[4]*g.x+q.m[5]*g.y+q.m[6]*g.z,q.m[8]*g.x+q.m[9]*g.y+q.m[10]*g.z));}}
inline v3 sph(varying unsigned int &s){float z=1-2*rnd(s);float a=6.2831853f*rnd(s);float r=sqrt(max(0.f,1-z*z));return V(r*cos(a),r*sin(a),z);}
struct Res{v3 d,s;};
Res direct(v3 p,v3 n,v3 v,float ro,uniform const Prim P[],uniform const Grp G[],uniform int ng,uniform const Light L[],uniform int nl,varying unsigned int &s,uniform bool prim){
 Res o;o.d=V(0,0,0);o.s=V(0,0,0);int pick=prim?-1:min((int)(rnd(s)*nl),nl-1);
 for(uniform int i=0;i<nl;i++){cif(pick<0||pick==i){v3 q=V(L[i].p[0],L[i].p[1],L[i].p[2])+sph(s)*L[i].rad-p;float r2=dot(q,q)+.02f;float r=sqrt(r2);v3 l=q*(1/r);float c=dot(n,l);v3 C=V(L[i].c[0],L[i].c[1],L[i].c[2])*(1/r2);
  cif(c>0&&max(C.x,max(C.y,C.z))>.004f){int id;trace(p+n*3e-3f,l,P,G,ng,id,r-.03f,true);cif(id<0){float w=c*(prim?1.f:(float)nl);o.d=o.d+C*(w*.3183f);
   if(prim){float a=ro*ro;v3 h=norm(l+v);float nh=max(dot(n,h),0.f);float k=nh*nh*(a*a-1)+1;float f=a*a/(3.1416f*k*k)*(.04f+.96f*pow(1-max(dot(h,v),0.f),5.f))*.25f/max(.15f,dot(n,v));o.s=o.s+C*(c*f);}}}}}
 return o;}
task void row(uniform int W,uniform int H,uniform int spp,uniform int seed,uniform const Prim P[],uniform const Grp G[],uniform int ng,uniform const Light L[],uniform int nl,uniform const Sky &S,uniform const float cam[],uniform const float face[],uniform int fs,uniform float out[]){
 uniform v3 eye={cam[0],cam[1],cam[2]},X={cam[3],cam[4],cam[5]},Y={cam[6],cam[7],cam[8]},Z={cam[9],cam[10],cam[11]};uniform float f=cam[12],foc=cam[13],ap=cam[14];
 uniform int y0=taskIndex*8;uniform int y1=min(H,y0+8);
 foreach_tiled(y=y0...y1,x=0...W){v3 D=V(0,0,0),E=V(0,0,0),A=V(0,0,0),N=V(0,0,0);float zz=0;unsigned int s=(y*W+x)*747796405+2891336453+seed*2654435769;s^=s>>13;s*=1274126177;s^=s>>16;
  for(uniform int k=0;k<spp;k++){float u=(x+rnd(s)-.5f*W)/H*2*f,w=(.5f*H-y-rnd(s))/H*2*f;float a=6.2831853f*rnd(s),r=sqrt(rnd(s))*ap;
   v3 fp=(X*u+Y*w+Z)*foc,le=X*(r*cos(a))+Y*(r*sin(a));v3 o=eye+le,d=norm(fp-le);int id;float t=trace(o,d,P,G,ng,id,200,false);
   v3 dif=V(0,0,0),em3=V(0,0,0),alb=V(0,0,0),n=V(0,0,0);
   cif(id>=0){v3 p=o+d*t,c;float ro,em;surf(p,id,P,face,fs,n,c,ro,em);v3 v=d*-1.f;
    cif(em>0){em3=c*em;}else{alb=c;Res q=direct(p,n,v,ro,P,G,ng,L,nl,s,true);dif=q.d;em3=q.s;
     v3 b=norm(n+sph(s));int j;float qt=trace(p+n*3e-3f,b,P,G,ng,j,200,false);
     cif(j>=0){v3 m=p+b*qt,n2,c2;float r2,e2;surf(m,j,P,face,fs,n2,c2,r2,e2);if(e2>0)dif=dif+c2*min(e2,1.2f);else{Res q2=direct(m,n2,b,r2,P,G,ng,L,nl,s,false);dif=dif+c2*q2.d;}}
     else dif=dif+sky(b,S);}
    float fg=1-exp(-S.fog*max(0.f,t-6));cif(fg>.002f){v3 fc=sky(norm(V(d.x,.02f,d.z)),S);dif=dif*(1-fg);em3=em3*(1-fg)+fc*fg;}}
   else{em3=sky(d,S);t=200;}
   float m1=max(dif.x,max(dif.y,dif.z));if(m1>5)dif=dif*(5/m1);m1=max(em3.x,max(em3.y,em3.z));if(m1>6)em3=em3*(6/m1);
   D=D+dif;E=E+em3;A=A+alb;N=N+n;zz+=min(t,200.f);}
  float iv=1.f/spp;uniform float *varying q=out+(y*W+x)*13;q[0]=D.x*iv;q[1]=D.y*iv;q[2]=D.z*iv;q[3]=E.x*iv;q[4]=E.y*iv;q[5]=E.z*iv;q[6]=A.x*iv;q[7]=A.y*iv;q[8]=A.z*iv;q[9]=N.x*iv;q[10]=N.y*iv;q[11]=N.z*iv;q[12]=zz*iv;}}
export void render(uniform int W,uniform int H,uniform int spp,uniform int seed,uniform const Prim P[],uniform const Grp G[],uniform int ng,uniform const Light L[],uniform int nl,uniform const Sky *uniform S,uniform const float cam[],uniform const float face[],uniform int fs,uniform float out[]){launch[(H+7)/8] row(W,H,spp,seed,P,G,ng,L,nl,*S,cam,face,fs,out);}
