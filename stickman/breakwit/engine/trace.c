// studio3d: light tracer for stick worlds. Embree finds the hits, everything else is here.
#include <embree4/rtcore.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
typedef struct{float x,y,z;}V;
#define INL static inline __attribute__((always_inline))
INL V v3(float x,float y,float z){V r={x,y,z};return r;}
INL V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);} INL V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
INL V mul(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);} INL V sc(V a,float k){return v3(a.x*k,a.y*k,a.z*k);}
INL float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} INL V cross(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
INL V nrm(V a){return sc(a,1.f/sqrtf(dot(a,a)+1e-20f));} INL V mixv(V a,V b,float t){return add(sc(a,1-t),sc(b,t));}
INL float cl(float x,float a,float b){return x<a?a:x>b?b:x;} INL float sst(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
typedef struct{unsigned s;}R; INL float rnd(R*r){unsigned x=r->s;r->s=x*747796405u+2891336453u;unsigned w=((x>>((x>>28)+4))^x)*277803737u;return ((w>>22)^w)*(1.f/4294967808.f);}
// noise
INL unsigned hh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
INL float vn(V p){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float x=p.x-X,y=p.y-Y,z=p.z-Z;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r=0;
 for(int i=0;i<8;i++)r+=(hh(X+(i&1),Y+(i>>1&1),Z+(i>>2))&65535)/65535.f*((i&1)?x:1-x)*((i>>1&1)?y:1-y)*((i>>2)?z:1-z);return r;}
static __thread float FPX=0;static int NB=0;void bumps(int off){NB=off;}
static float fbm(V p,int o){float a=.5f,s=0,t=0;for(int i=0;i<o;i++){s+=a*vn(p);t+=a;a*=.5f;p=add(sc(p,2.03f),v3(17.1f,3.7f,9.2f));}return s/t;}
static float fbs(V p,int o,float k){float a=.5f,s=0,t=0;k*=FPX;for(int i=0;i<o;i++){float w=1-sst(.30f,.75f,k);s+=a*(w>0?.5f+(vn(p)-.5f)*w:.5f);t+=a;a*=.5f;k*=2.03f;p=add(sc(p,2.03f),v3(17.1f,3.7f,9.2f));}return s/t;}
static float vns(V p,float k){float w=1-sst(.30f,.75f,k*FPX);return w>0?.5f+(vn(p)-.5f)*w:.5f;}
typedef struct{float c[3],ro,me,kind,tex,em,wear,sc,cl,pad;}M; // kind:0 paint 1 wood 2 concrete 3 steel 4 picture 5 soil 6 grass 7 glow 8 cloth/plain 9 rock
typedef struct{int w,h;unsigned char*p;int nl;float*lv[14];int lw[14],lh[14];}T;
static int nv,nt,nm,ntx,W,H,SPP;static float*P,*N,*UV,*SD;static unsigned*I;static int*MI;static M*ms;static T tx[4096];static int nl;static int*LT;static float*LA,LAt;
static V eye,cr,cu,cf,sund,sunc,zen,hor,fogc;static float frost;static float fov,ap,foc,skyg,fog,sunr,expo;static float*O,*AL,*NO,*DP;static RTCScene sn;static int nextrow;static pthread_mutex_t mx=PTHREAD_MUTEX_INITIALIZER;
#define VP(i) (*(V*)(P+3*(i)))
#define VN(i) (*(V*)(N+3*(i)))
static V sky(V d,int sun){float u=cl(d.y,0,1);V c=mixv(hor,zen,1-expf(-u*3.2f));
 if(d.y>.015f&&skyg>0){float k=1.f/(d.y+.20f);V q=v3(d.x*k*2.2f+4,1.3f-d.y*9,d.z*k*1.1f+9);float f=fbm(q,6);float m=sst(.47f,.60f,f)*sst(.0f,.05f,d.y);float f2=fbm(add(q,v3(sund.x*.22f,.1f,sund.z*.22f)),4);float l=cl(.75f+(f-f2)*2.2f,.45f,1.05f);c=mixv(c,v3(1.02f*l,1.02f*l,1.05f*(l*.8f+.2f)),m*.92f);}
 if(d.y<0)c=sc(hor,.8f);c=sc(c,skyg);if(sun&&dot(d,sund)>.9996f)c=add(c,v3(20,18,15));return c;}
INL void onb(V n,V*a,V*b){*a=fabsf(n.y)>.9f?nrm(cross(n,v3(1,0,0))):nrm(cross(n,v3(0,1,0)));*b=cross(n,*a);}
static void tap(int t,float u,float v,float*o){T*x=&tx[t];float fx=cl(u,0,1)*(x->w-1),fy=cl(1-v,0,1)*(x->h-1);int a=(int)fx,b=(int)fy;int a1=a+1<x->w?a+1:a,b1=b+1<x->h?b+1:b;fx-=a;fy-=b;for(int k=0;k<4;k++){float p=x->p[(b*x->w+a)*4+k]*(1-fx)+x->p[(b*x->w+a1)*4+k]*fx,q=x->p[(b1*x->w+a)*4+k]*(1-fx)+x->p[(b1*x->w+a1)*4+k]*fx;o[k]=(p*(1-fy)+q*fy)/255.f;}for(int k=0;k<3;k++)o[k]=powf(o[k],2.2f);}
static void mips(int i){T*x=&tx[i];int w=x->w,h=x->h;x->nl=1;x->lw[0]=w;x->lh[0]=h;x->lv[0]=malloc(12ul*w*h);for(int k=0;k<w*h;k++)for(int c=0;c<3;c++)x->lv[0][3*k+c]=powf(x->p[4*k+c]/255.f,2.2f);
 while((w>1||h>1)&&x->nl<14){int a=(w+1)/2,b=(h+1)/2;float*s=x->lv[x->nl-1],*q=malloc(12ul*a*b);for(int Y=0;Y<b;Y++)for(int X=0;X<a;X++)for(int c=0;c<3;c++){int x1=2*X+1<w?2*X+1:w-1,y1=2*Y+1<h?2*Y+1:h-1;q[3*(Y*a+X)+c]=.25f*(s[3*(2*Y*w+2*X)+c]+s[3*(2*Y*w+x1)+c]+s[3*(y1*w+2*X)+c]+s[3*(y1*w+x1)+c]);}x->lv[x->nl]=q;x->lw[x->nl]=w=a;x->lh[x->nl]=h=b;x->nl++;}}
static void tapl(T*x,int l,float u,float v,float*o){int w=x->lw[l],h=x->lh[l];float*p=x->lv[l];float fx=cl(cl(u,0,1)*w-.5f,0,w-1),fy=cl(cl(1-v,0,1)*h-.5f,0,h-1);int a=fx,b=fy,a1=a+1<w?a+1:a,b1=b+1<h?b+1:b;fx-=a;fy-=b;for(int c=0;c<3;c++)o[c]=(p[3*(b*w+a)+c]*(1-fx)+p[3*(b*w+a1)+c]*fx)*(1-fy)+(p[3*(b1*w+a)+c]*(1-fx)+p[3*(b1*w+a1)+c]*fx)*fy;}
static void tapm(int i,float u,float v,float*o,float lod){T*x=&tx[i];lod=cl(lod,0,x->nl-1.001f);int l=lod;float f=lod-l,b[3];tapl(x,l,u,v,o);tapl(x,l+1<x->nl?l+1:l,u,v,b);for(int c=0;c<3;c++)o[c]=o[c]*(1-f)+b[c]*f;}
static unsigned OFF[64];static float wtm=0;void water_time(float t){wtm=t;}
static void filt(const struct RTCFilterFunctionNArguments*a){int n=a->N;for(int i=0;i<n;i++){if(a->valid[i]!=-1)continue;unsigned pr=((unsigned*)a->hit)[5*n+i]+OFF[((unsigned*)a->hit)[6*n+i]&63];M*m=&ms[MI[pr]];if(m->kind!=4)continue;unsigned*t=I+3*pr;float u=((float*)a->hit)[3*n+i],v=((float*)a->hit)[4*n+i],w=1-u-v,o[4];T*x=&tx[(int)m->tex];float U=w*UV[2*t[0]]+u*UV[2*t[1]]+v*UV[2*t[2]],Q=w*UV[2*t[0]+1]+u*UV[2*t[1]+1]+v*UV[2*t[2]+1];int X=cl(U,0,1)*(x->w-1),Y=cl(1-Q,0,1)*(x->h-1);o[3]=x->p[4*(Y*x->w+X)+3]/255.f;if(o[3]<.5f)a->valid[i]=0;}}
static void filtO(const struct RTCFilterFunctionNArguments*a){int n=a->N;for(int i=0;i<n;i++){if(a->valid[i]!=-1)continue;unsigned pr=((unsigned*)a->hit)[5*n+i]+OFF[((unsigned*)a->hit)[6*n+i]&63];M*m=&ms[MI[pr]];if(m->kind>=10){a->valid[i]=0;continue;}if(m->kind!=4)continue;unsigned*t=I+3*pr;float u=((float*)a->hit)[3*n+i],v=((float*)a->hit)[4*n+i],w=1-u-v,o[4];T*x=&tx[(int)m->tex];float U=w*UV[2*t[0]]+u*UV[2*t[1]]+v*UV[2*t[2]],Q=w*UV[2*t[0]+1]+u*UV[2*t[1]+1]+v*UV[2*t[2]+1];int X=cl(U,0,1)*(x->w-1),Y=cl(1-Q,0,1)*(x->h-1);o[3]=x->p[4*(Y*x->w+X)+3]/255.f;if(o[3]<.5f)a->valid[i]=0;}}
typedef struct{V p,n,n0,g,a;float edge,seed;float ro,me,t;M*m;V em;}S;
static __thread int INW=0;static V wsig={.30f,.075f,.060f},wcol={.02f,.23f,.30f};static float wlev=-999,wcau=1;void water_set(float*q){wsig=*(V*)q;wcol=*(V*)(q+3);wlev=q[6];wcau=q[7];}
static void desc(S*s,V o,V d,float tf,unsigned q,float u,float v,V NG){
 unsigned*t=I+3*q;float w=1-u-v;M*m=&ms[MI[q]];s->m=m;s->t=tf;s->p=add(o,sc(d,s->t));V g=nrm(NG);if(dot(g,d)>0)g=sc(g,-1);
 V n=nrm(add(add(sc(VN(t[0]),w),sc(VN(t[1]),u)),sc(VN(t[2]),v)));if(dot(n,g)<0)n=sc(n,-1);s->n0=n;float seed=SD[2*t[0]],edge=w*SD[2*t[0]+1]+u*SD[2*t[1]+1]+v*SD[2*t[2]+1];
 float U=w*UV[2*t[0]]+u*UV[2*t[1]]+v*UV[2*t[2]],Vv=w*UV[2*t[0]+1]+u*UV[2*t[1]+1]+v*UV[2*t[2]+1];
 V a=v3(m->c[0],m->c[1],m->c[2]);float ro=m->ro,me=m->me;V p=s->p,z=add(p,v3(seed*7.3f,seed*3.1f,seed*5.7f));int k=(int)m->kind;float bk=0;V bn=v3(0,0,0);float f;
 #define GRAD(e,F,amt) if(!NB){float e0=e;V q0=z;float h0=(F);z=add(q0,v3(e0,0,0));float hx=(F);z=add(q0,v3(0,e0,0));float hy=(F);z=add(q0,v3(0,0,e0));float hz=(F);z=q0;V gr=sc(v3(hx-h0,hy-h0,hz-h0),(amt)/e0);gr=sub(gr,sc(n,dot(gr,n)));n=nrm(sub(n,gr));}
 switch(k){
 case 0:{f=fbs(sc(z,3.f*m->sc),4,3.f*m->sc);float f2=fbs(sc(z,22*m->sc),3,22*m->sc);a=sc(a,.88f+.24f*f);// painted metal: dirt that runs down, chips on edges
   float run=fbs(v3(z.x*14*m->sc,z.y*1.1f*m->sc,z.z*14*m->sc),3,14*m->sc);a=sc(a,1-.20f*sst(.52f,.78f,run)*m->wear);
   float chip=sst(.60f,.66f,f2*.55f+f*.25f+edge*.30f*m->wear);if(m->wear>0&&chip>0){V prim=mixv(v3(.16f,.12f,.10f),v3(.32f,.17f,.09f),sst(.4f,.6f,f));a=mixv(a,prim,chip*cl(m->wear,0,1));ro+=chip*.25f;}
   a=mixv(a,v3(1,1,1),edge*.10f);ro=cl(ro+(f2-.5f)*.25f,.08f,1);GRAD(.004f,fbs(sc(z,34*m->sc),2,34*m->sc),.0016f);break;}
 case 1:{V g1=v3(z.x*m->sc,z.y*m->sc,z.z*m->sc);// grain along uv.x
   V q=v3(U*1.3f*m->sc+seed*31,Vv*24*m->sc,seed*9);f=fbs(q,4,24*m->sc);float l=fbs(v3(U*3*m->sc+seed*11,Vv*95*m->sc,seed),3,95*m->sc);float rg=.5f+.5f*sinf((Vv*30*m->sc+f*7)+seed*40);a=sc(a,(.62f+.42f*f+.16f*rg)*(.82f+.36f*l)*(.80f+.4f*(seed-floorf(seed))));a=mixv(a,sc(a,.45f),cl(edge,0,1)*.45f);ro=cl(ro+.2f*(l-.5f),.2f,1);(void)g1;break;}
 case 2:{f=fbs(sc(z,1.7f),5,1.7f);float f2=fbs(sc(z,30),2,30),st=fbs(v3(z.x*5,z.y*.5f,z.z*5),4,5);a=sc(a,.70f+.5f*f+.14f*(f2-.5f));a=sc(a,1-.38f*sst(.50f,.74f,st)*m->wear);float hole=sst(.77f,.83f,vns(sc(z,42),42))*sst(.45f,.6f,f);a=sc(a,1-.5f*hole);
   float ck=1-sst(0,.010f,fabsf(fbs(sc(z,1.3f),4,1.3f)-.5f));a=sc(a,1-.45f*ck*sst(.5f,.6f,fbs(sc(z,.6f),2,.6f))*m->wear);GRAD(.006f,fbs(sc(z,18),3,18)-.35f*sst(.77f,.83f,vns(sc(z,42),42)),.012f);break;}
 case 3:{f=fbs(v3(z.x*3,z.y*60*m->sc,z.z*3),3,60*m->sc);float f2=fbs(sc(z,5*m->sc),4,5*m->sc);a=sc(a,.75f+.35f*f2+.15f*f);ro=cl(ro+(f-.5f)*.3f+(f2-.5f)*.3f,.08f,1);break;}
 case 4:{float o4[4];if(FPX>0){V A=VP(t[0]);V cg=cross(sub(VP(t[1]),A),sub(VP(t[2]),A));float wa=sqrtf(dot(cg,cg)),ua=fabsf((UV[2*t[1]]-UV[2*t[0]])*(UV[2*t[2]+1]-UV[2*t[0]+1])-(UV[2*t[2]]-UV[2*t[0]])*(UV[2*t[1]+1]-UV[2*t[0]+1]));T*x=&tx[(int)m->tex];tapm((int)m->tex,U,Vv,o4,log2f(fmaxf(1,0.62f*FPX*sqrtf(ua/wa*x->w*x->h))));}else tap((int)m->tex,U,Vv,o4);a=v3(o4[0],o4[1],o4[2]);if(m->wear>0){f=fbs(sc(z,9),4,9);a=sc(a,.82f+.3f*f);}break;}
 case 5:{f=fbs(sc(z,1.1f),5,1.1f);float f2=fbs(sc(z,9),4,9),f3=vns(sc(z,33),33);float lay=fbs(v3(z.x*.35f,z.y*3.2f,z.z*.35f),4,3.2f);a=sc(a,(.55f+.6f*f)*(.72f+.55f*f2)*(.75f+.5f*lay));float st=sst(.80f,.86f,f3)*sst(.5f,.6f,f2);a=mixv(a,v3(.42f,.36f,.30f),st*.8f);GRAD(.02f,fbs(sc(z,5),5,5)+.25f*fbs(sc(z,22),2,22),.09f);break;}
 case 6:{f=fbs(sc(z,.6f),4,.6f);float f2=fbs(sc(z,7),3,7);a=mixv(sc(a,.7f+.6f*f2),mul(a,v3(1.7f,1.15f,.6f)),sst(.42f,.65f,f));break;}
 case 9:{f=fbs(sc(z,4),4,4);a=sc(a,.6f+.8f*f);GRAD(.01f,fbs(sc(z,9),4,9),.05f);break;}
 default:{f=fbs(sc(z,6*m->sc),3,6*m->sc);a=sc(a,.90f+.2f*f);}}
 if(frost>0&&k!=7&&k!=4&&m->cl>0){float q=.64f*fbs(sc(p,4.2f),4,4.2f)+.28f*fbs(sc(p,22),3,22)+.08f*vns(sc(p,90),90);float up=n.y>0?n.y*.15f:n.y*.05f;float fr=sst(.555f,.70f,q+up+edge*.05f+(frost*m->cl-1)*.16f);float cr=.93f+.1f*vns(sc(p,150),150);a=mixv(a,v3(.80f*cr,.90f*cr,.99f*cr),fr*.92f);ro=ro*(1-fr)+.62f*fr;me*=1-fr;}
 (void)bk;(void)bn;if(m->sc==7){V q=nrm(add(add(sc(VN(t[0]),w),sc(VN(t[1]),u)),sc(VN(t[2]),v)));float k=dot(q,d);if(k>-.05f)q=nrm(sub(q,sc(d,k+.05f)));n=q;g=q;s->n0=q;a=sc(a,.62f+.76f*seed);}s->n=n;s->g=g;s->edge=edge;s->seed=seed;s->a=v3(cl(a.x,0,.95f),cl(a.y,0,.95f),cl(a.z,0,.95f));s->ro=ro;s->me=me;s->em=sc(v3(m->c[0],m->c[1],m->c[2]),m->em);if(k==4)s->em=sc(s->a,m->em);}
static int hit(V o,V d,float tn,S*s){struct RTCRayHit r;memset(&r,0,sizeof r);r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=1e9f;r.ray.mask=1;r.hit.geomID=-1;r.hit.instID[0]=-1;rtcIntersect1(sn,&r,NULL);if(r.hit.geomID==-1u)return 0;desc(s,o,d,r.ray.tfar,r.hit.primID+OFF[r.hit.geomID&63],r.hit.u,r.hit.v,v3(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z));return 1;}
static int vis(V o,V d,float t){struct RTCRay r;memset(&r,0,sizeof r);r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=0;r.tfar=t;r.mask=2;rtcOccluded1(sn,&r,NULL);return r.tfar>=0;}
INL float D(float nh,float a){float a2=a*a,q=nh*nh*(a2-1)+1;return a2/(3.14159f*q*q+1e-9f);}
static V bsdf(S*s,V v,V l){float nl=dot(s->n,l),nv=fmaxf(dot(s->n,v),.02f);if(nl<=0||dot(s->g,l)<=0)return v3(0,0,0);V h=nrm(add(v,l));float a=fmaxf(s->ro*s->ro,.012f),nh=fmaxf(dot(s->n,h),0),vh=fmaxf(dot(v,h),0);V F0=mixv(v3(.04f,.04f,.04f),s->a,s->me);float q=powf(1-vh,5);V F=add(F0,sc(sub(v3(1,1,1),F0),q));float k=a*.5f;float G=1/((nl*(1-k)+k)*(nv*(1-k)+k)*4);V sp=sc(F,fminf(D(nh,a)*G,40));V df=sc(s->a,(1-s->me)*(1-F.y)/3.14159f);return sc(add(df,sp),nl);}
static float net(V p){p.x+=wtm*.10f;p.z+=wtm*.07f+.06f*sinf(wtm*1.3f+p.x*1.7f);float k=1;for(int i=0;i<2;i++){V q=v3(p.x*(1.5f+i*.9f)+i*7+.5f*vn(sc(p,2.1f)),i*3.3f,p.z*(1.5f+i*.9f)+.5f*vn(add(sc(p,2.3f),v3(5,1,2))));k*=1-fabsf(2*vn(q)-1);}return k;}
static V direct(S*s,V v,R*r){V c=v3(0,0,0),o=add(s->p,sc(s->g,6e-4f)),dim=v3(1,1,1);if(INW){float h=fmaxf(0,wlev-s->p.y);dim=v3(expf(-wsig.x*h),expf(-wsig.y*h),expf(-wsig.z*h));if(wcau>0){float q=net(v3(s->p.x-s->p.y*sund.x/fmaxf(sund.y,.2f),0,s->p.z-s->p.y*sund.z/fmaxf(sund.y,.2f)));dim=sc(dim,.40f+wcau*4.2f*q*q*q);}}
 if(sunc.x>0){V a,b;onb(sund,&a,&b);float ph=6.2832f*rnd(r),q=sunr*sqrtf(rnd(r));V l=nrm(add(sund,add(sc(a,q*cosf(ph)),sc(b,q*sinf(ph)))));V f=bsdf(s,v,l);if(f.x+f.y+f.z>0&&vis(o,l,1e9f))c=add(c,mul(mul(f,sunc),dim));}
 if(nl)for(int it=0;it<2;it++){float x=rnd(r)*LAt;int a=0,b=nl-1;while(a<b){int m=(a+b)/2;if(LA[m]<x)a=m+1;else b=m;}int q=LT[a];unsigned*t=I+3*q;V A=VP(t[0]),e1=sub(VP(t[1]),A),e2=sub(VP(t[2]),A);float u=rnd(r),w=rnd(r);if(u+w>1){u=1-u;w=1-w;}V y=add(A,add(sc(e1,u),sc(e2,w)));V g=cross(e1,e2);float ar=.5f*sqrtf(dot(g,g));g=nrm(g);V d=sub(y,o);float d2=dot(d,d),di=sqrtf(d2);V l=sc(d,1/di);float cs=fabsf(dot(g,l));V f=bsdf(s,v,l);if(f.x+f.y+f.z<=0)continue;if(!vis(o,l,di*.998f))continue;M*m=&ms[MI[q]];V L=sc(v3(m->c[0],m->c[1],m->c[2]),m->em);float lum=m->em*ar;c=add(c,sc(mul(f,L),fminf(cs/fmaxf(d2,.01f)*ar*LAt/lum,60)*.5f));}
 return c;}
static int INW0=1;void water_eye(int a){INW0=a;}
static V trace(V o,V d,R*r,V*al,V*no,float*dp){V c=v3(0,0,0),b=v3(1,1,1);float spec=1,acc=0;int first=1;INW=0;if(eye.y<wlev&&wcau>=0&&wlev>-900)INW=INW0;
 for(int k0=0,k=0;k0<11&&k<5;k0++){S s;int hh_=hit(o,d,k0?0:1e-3f,&s);if(INW){float t=hh_?s.t:30,h=fmaxf(0,wlev-(o.y+d.y*fminf(t,3)*.5f));V Tm=v3(expf(-wsig.x*t),expf(-wsig.y*t),expf(-wsig.z*t));V L=sc(wcol,(.35f+.65f*expf(-.16f*h))*(.75f+.5f*cl(d.y,-1,1)));c=add(c,mul(b,mul(L,sub(v3(1,1,1),Tm))));b=mul(b,Tm);}
  if(!hh_){if(INW){if(first){*al=v3(.2f,.5f,.6f);*dp=1e4;}break;}V q=sky(d,spec>.5f&&k0>0);if(first){*al=sc(q,1.f/(1+q.y));*dp=1e4;}c=add(c,mul(b,k0?v3(fminf(q.x,7),fminf(q.y,7),fminf(q.z,7)):q));break;}
  if(s.m->kind>9.5f){int gl=s.m->kind>10.5f;V n=s.n;float foam=0;
   if(!gl){float e=.012f;V q=add(sc(s.p,3.1f),v3(wtm*.55f,wtm*.9f,wtm*.35f));float h0=fbm(q,4),hx=fbm(add(q,v3(e*3.1f,0,0)),4),hz=fbm(add(q,v3(0,0,e*3.1f)),4);n=nrm(sub(n,v3((hx-h0)/e*.045f,0,(hz-h0)/e*.045f)));foam=s.edge>.001f?sst(.50f,.62f,.55f*fbm(sc(s.p,3.4f),4)+.25f*fbm(sc(s.p,14),3)+s.edge*.42f):0;}
   if(rnd(r)>=foam){float cs=fmaxf(-dot(d,n),.001f),eta=INW?1.33f:.752f;float k2=1-eta*eta*(1-cs*cs);float Fr;if(!gl&&k2<=0)Fr=1;else{float x=1-(INW&&!gl?sqrtf(fmaxf(k2,0)):cs);Fr=(gl?.05f:.022f)+(gl?.95f:.978f)*x*x*x*x*x;}
    if(first&&!gl){*al=v3(.25f,.5f,.55f);*no=n;*dp=s.t;first=0;}
    if(first)acc+=s.t;if(rnd(r)<Fr){if(first){*al=v3(.8f,.8f,.8f);*no=n;*dp=1e4;first=0;}d=nrm(add(d,sc(n,2*cs)));if(!gl&&!INW){V q=sky(v3(d.x,fmaxf(d.y,.05f),d.z),0);c=add(c,mul(b,mul(sc(q,.72f),v3(.55f,.80f,1.f))));b=mul(b,v3(.16f,.26f,.34f));}if(dot(d,s.g)<.001f)d=nrm(add(d,sc(s.g,.02f-dot(d,s.g))));o=add(s.p,sc(s.g,6e-4f));}
    else{if(!gl){d=nrm(add(sc(d,eta),sc(n,eta*cs-sqrtf(k2))));INW^=1;}else b=mul(b,v3(.93f,.97f,.96f));o=sub(s.p,sc(s.g,6e-4f));}
    if(k==0)spec=1;continue;}
   s.a=v3(.86f,.94f,.96f);s.ro=.9f;s.me=0;s.n=n;}
  if(first){*al=s.m->em>0?v3(1,1,1):s.a;*no=s.n;*dp=s.t+acc;first=0;}
  if(fog>0&&k==0){float f=1-expf(-s.t*fog);c=add(c,sc(fogc,f));b=sc(b,1-f);}
  if(s.m->em>0){if(k==0||spec>.5f||s.m->kind==4)c=add(c,mul(b,sc(s.em,k?1:1)));if(s.m->kind!=4)break;}
  V v=sc(d,-1);V L=direct(&s,v,r);if(k){float mxl=fmaxf(L.x,fmaxf(L.y,L.z));if(mxl>6)L=sc(L,6/mxl);}c=add(c,mul(b,L));
  float nv=fmaxf(dot(s.n,v),.02f);V F0=mixv(v3(.04f,.04f,.04f),s.a,s.me);float Fr=F0.y+(1-F0.y)*powf(1-nv,5)*(1-s.ro*.8f);float ps=cl(s.me>.5f?1:Fr*1.5f+.05f,.05f,1);V x,y;
  if(rnd(r)<ps){float a=fmaxf(s.ro*s.ro,.012f),u=rnd(r),ph=6.2832f*rnd(r),ct=sqrtf((1-u)/(1+(a*a-1)*u)),st=sqrtf(fmaxf(0,1-ct*ct));onb(s.n,&x,&y);V h=add(sc(s.n,ct),add(sc(x,st*cosf(ph)),sc(y,st*sinf(ph))));d=sub(sc(h,2*dot(v,h)),v);if(dot(d,s.g)<=0)break;float q=powf(1-fmaxf(dot(v,h),0),5);V F=add(F0,sc(sub(v3(1,1,1),F0),q*(1-s.ro*.6f)));b=sc(mul(b,F),1/ps);spec=s.ro<.12f?1:0;}
  else{float u=rnd(r),ph=6.2832f*rnd(r),q=sqrtf(u);onb(s.n,&x,&y);d=nrm(add(sc(s.n,sqrtf(1-u)),add(sc(x,q*cosf(ph)),sc(y,q*sinf(ph)))));if(dot(d,s.g)<=0)break;b=sc(mul(b,s.a),(1-s.me)*(1-Fr)/(1-ps));spec=0;}
  o=add(s.p,sc(s.g,6e-4f));float m=fmaxf(b.x,fmaxf(b.y,b.z));if(k>1){float q=cl(m,.05f,.95f);if(rnd(r)>q)break;b=sc(b,1/q);}k++;}
 if(!(c.x+c.y+c.z<1e6f))c=v3(0,0,0);return c;}
static unsigned SEEDF=0;static void*work(void*_){for(;;){pthread_mutex_lock(&mx);int y=nextrow++;pthread_mutex_unlock(&mx);if(y>=H)return 0;R r={(y*7919u+13)^SEEDF};float th=tanf(fov*.5f);
 for(int x=0;x<W;x++){V c=v3(0,0,0),A=c,Nn=c;float dn=1e9f;for(int s=0;s<SPP;s++){float jx=rnd(&r),jy=rnd(&r);float a=(2*(x+jx)/W-1)*th*W/H,b=(1-2*(y+jy)/H)*th;V d=add(cf,add(sc(cr,a),sc(cu,b))),o=eye;if(ap>0){V fp=add(eye,sc(d,foc));float ph=6.2832f*rnd(&r),q=ap*sqrtf(rnd(&r));o=add(o,add(sc(cr,q*cosf(ph)),sc(cu,q*sinf(ph))));d=sub(fp,o);}d=nrm(d);V al=v3(0,0,0),no=al;float dp=1e4;V L=trace(o,d,&r,&al,&no,&dp);float mm=fmaxf(L.x,fmaxf(L.y,L.z));if(mm>25)L=sc(L,25/mm);c=add(c,L);A=add(A,al);Nn=add(Nn,no);dn=fminf(dn,dp*dot(d,cf));}
  int i=y*W+x;float k=1.f/SPP;O[3*i]=c.x*k;O[3*i+1]=c.y*k;O[3*i+2]=c.z*k;AL[3*i]=A.x*k;AL[3*i+1]=A.y*k;AL[3*i+2]=A.z*k;NO[3*i]=Nn.x*k;NO[3*i+1]=Nn.y*k;NO[3*i+2]=Nn.z*k;DP[i]=dn;}}}
// cam: eye3 right3 up3 fwd3 fov aperture focus | sun3 suncol3 sunradius | zenith3 horizon3 gain | fogcol3 fog
static RTCDevice dv;static int NT=2;
void scene_open(int _nv,float*p,float*n,float*uv,float*sd,int _nt,unsigned*ix,int*mi,char*hid,M*m,int _ntx,int*tw,int*thh,unsigned char**tp,int threads){NT=threads;
 nv=_nv;P=p;N=n;UV=uv;SD=sd;nt=_nt;I=ix;MI=mi;ms=m;ntx=_ntx;for(int i=0;i<ntx;i++){tx[i].w=tw[i];tx[i].h=thh[i];tx[i].p=tp[i];}
 nl=0;LT=malloc(4*nt);LA=malloc(4*nt);LAt=0;for(int i=0;i<nt;i++)if(ms[mi[i]].em>0&&ms[mi[i]].kind==7){V g=cross(sub(VP(ix[3*i+1]),VP(ix[3*i])),sub(VP(ix[3*i+2]),VP(ix[3*i])));LAt+=.5f*sqrtf(dot(g,g))*ms[mi[i]].em;LA[nl]=LAt;LT[nl++]=i;}
 dv=rtcNewDevice("threads=2");sn=rtcNewScene(dv);int nh=0;for(int i=0;i<nt;i++)nh+=hid[i]!=0;
 RTCGeometry g=rtcNewGeometry(dv,RTC_GEOMETRY_TYPE_TRIANGLE);float*vb=rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,nv);memcpy(vb,p,12*(size_t)nv);unsigned*ib=rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,nt);memcpy(ib,ix,12*(size_t)nt);for(int i=0;i<nt;i++)if(hid[i])ib[3*i]=ib[3*i+1]=ib[3*i+2]=0;
 rtcSetGeometryMask(g,1|2);rtcSetGeometryIntersectFilterFunction(g,filt);rtcSetGeometryOccludedFilterFunction(g,filtO);rtcCommitGeometry(g);rtcAttachGeometry(sn,g);
 if(nh){RTCGeometry q=rtcNewGeometry(dv,RTC_GEOMETRY_TYPE_TRIANGLE);vb=rtcSetNewGeometryBuffer(q,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,nv);memcpy(vb,p,12*(size_t)nv);ib=rtcSetNewGeometryBuffer(q,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,nt);memcpy(ib,ix,12*(size_t)nt);for(int i=0;i<nt;i++)if(!hid[i])ib[3*i]=ib[3*i+1]=ib[3*i+2]=0;rtcSetGeometryMask(q,2);rtcSetGeometryOccludedFilterFunction(q,filt);rtcCommitGeometry(q);rtcAttachGeometry(sn,q);}
 rtcCommitScene(sn);for(int i=0;i<ntx;i++)mips(i);}
void scene_close(){rtcReleaseScene(sn);rtcReleaseDevice(dv);free(LT);free(LA);for(int i=0;i<ntx;i++)for(int k=0;k<tx[i].nl;k++)free(tx[i].lv[k]);}
void look(float*cam){V*c=(V*)cam;eye=c[0];cr=c[1];cu=c[2];cf=c[3];fov=cam[12];ap=cam[13];foc=cam[14];sund=nrm(*(V*)(cam+15));sunc=*(V*)(cam+18);sunr=cam[21];zen=*(V*)(cam+22);hor=*(V*)(cam+25);skyg=cam[28];fogc=*(V*)(cam+29);fog=cam[32];frost=cam[33];}
void scene_trace(float*cam,int w,int h,int spp,float*o,float*al,float*no,float*dp){look(cam);W=w;H=h;SPP=spp;O=o;AL=al;NO=no;DP=dp;nextrow=0;pthread_t t[64];for(int i=0;i<NT;i++)pthread_create(t+i,0,work,0);for(int i=0;i<NT;i++)pthread_join(t[i],0);}
void render(int _nv,float*p,float*n,float*uv,float*sd,int _nt,unsigned*ix,int*mi,char*hid,M*m,int _ntx,int*tw,int*thh,unsigned char**tp,float*cam,int w,int h,int spp,float*o,float*al,float*no,float*dp){scene_open(_nv,p,n,uv,sd,_nt,ix,mi,hid,m,_ntx,tw,thh,tp,2);scene_trace(cam,w,h,spp,o,al,no,dp);scene_close();}

static RTCGeometry GM[64];static int NG_=0,G0[65],GON[64];
void dyn_open(int _nv,float*p,float*n,float*uv,float*sd,int _nt,unsigned*ix,int*mi,M*m,int _ntx,int*tw,int*thh,unsigned char**tp,int threads,int ng,int*st){NT=threads;nv=_nv;P=p;N=n;UV=uv;SD=sd;nt=_nt;I=ix;MI=mi;ms=m;ntx=_ntx;for(int i=0;i<ntx;i++){tx[i].w=tw[i];tx[i].h=thh[i];tx[i].p=tp[i];mips(i);}
 LT=malloc(4*(nt+1));LA=malloc(4*(nt+1));char cf[64];sprintf(cf,"threads=%d",threads);dv=rtcNewDevice(cf);sn=rtcNewScene(dv);rtcSetSceneFlags(sn,RTC_SCENE_FLAG_DYNAMIC);NG_=ng;for(int k=0;k<=ng;k++)G0[k]=st[k];
 for(int k=0;k<ng;k++){RTCGeometry g=rtcNewGeometry(dv,RTC_GEOMETRY_TYPE_TRIANGLE);int c=st[k+1]-st[k];OFF[k]=st[k];rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,p,0,12,nv);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,ix,12ul*st[k],12,c);rtcSetGeometryMask(g,1|2);rtcSetGeometryIntersectFilterFunction(g,filt);rtcSetGeometryOccludedFilterFunction(g,filtO);if(k)rtcSetGeometryBuildQuality(g,RTC_BUILD_QUALITY_LOW);rtcCommitGeometry(g);rtcAttachGeometryByID(sn,g,k);GM[k]=g;GON[k]=1;}}
void dyn_part(int k,int on,int ch){if(on!=GON[k]){if(on)rtcEnableGeometry(GM[k]);else rtcDisableGeometry(GM[k]);GON[k]=on;ch=ch||on;}if(on&&ch){rtcUpdateGeometryBuffer(GM[k],RTC_BUFFER_TYPE_VERTEX,0);rtcUpdateGeometryBuffer(GM[k],RTC_BUFFER_TYPE_INDEX,0);rtcCommitGeometry(GM[k]);}}
void dyn_commit(){nl=0;LAt=0;for(int k=0;k<NG_;k++)if(GON[k])for(int i=G0[k];i<G0[k+1];i++){M*m=&ms[MI[i]];if(m->em>0&&m->kind==7){V g=cross(sub(VP(I[3*i+1]),VP(I[3*i])),sub(VP(I[3*i+2]),VP(I[3*i])));float a=.5f*sqrtf(dot(g,g))*m->em;if(a<=1e-9f)continue;LAt+=a;LA[nl]=LAt;LT[nl++]=i;}}rtcCommitScene(sn);}
void seedf(int f){SEEDF=f*2654435761u;}
#include "fast.c"
