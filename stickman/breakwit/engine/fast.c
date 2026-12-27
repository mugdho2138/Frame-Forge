// Fast film frames: see the set again from a new camera, but take the light from the saved pictures.
typedef struct{V e,r,u,f;float th;int w,h;float*d;}K; // d: light rgb, depth, normal xyz, 0
static K ks[64];static int nk;static float*FO,*FD,*FN;static float*BLUR;
void keys_set(int n,float*cams,int w,int h,float**data){nk=n;for(int i=0;i<n;i++){float*c=cams+13*i;ks[i]=(K){*(V*)c,*(V*)(c+3),*(V*)(c+6),*(V*)(c+9),tanf(c[12]*.5f),w,h,data[i]};}}
// light at a point, from every saved picture that really saw it. returns the total weight
static float light(V p,V n,V g,float fp,V vdir,V*out){V c=v3(0,0,0);float W0=0;
 for(int i=0;i<nk;i++){K*k=&ks[i];V q=sub(p,k->e);float z=dot(q,k->f);if(z<.02f)continue;float iz=1/(z*k->th);float X=dot(q,k->r)*iz*k->h/k->w,Y=-dot(q,k->u)*iz;if(fabsf(X)>=1||fabsf(Y)>=1)continue;
  float nv=-dot(g,q);if(nv<=0)continue;nv/=sqrtf(dot(q,q));float x=(X+1)*.5f*k->w-.5f,y=(Y+1)*.5f*k->h-.5f;int a=(int)floorf(x),b=(int)floorf(y);x-=a;y-=b;
  float kf=2*z*k->th/k->h;float tol=.006f*z+2.2f*kf/fmaxf(nv,.12f);float bd=fminf(1,fminf(1-fabsf(X),(1-fabsf(Y)))*12);
  float q1=fp/kf;q1=q1>1.2f?1:q1/1.2f;float base=bd*(q1*q1*q1+1e-3f)*(.15f+nv);{float vv=-dot(vdir,q)/sqrtf(dot(q,q));vv=cl(-vv,0,1);base*=.05f+vv*vv*vv*vv;}
  V s=v3(0,0,0);float ws=0;for(int j=0;j<4;j++){int xx=a+(j&1),yy=b+(j>>1);if(xx<0||yy<0||xx>=k->w||yy>=k->h)continue;float*d=k->d+8ul*(yy*(size_t)k->w+xx);float e=fabsf(d[3]-z)/tol;if(e>=1)continue;float dn=d[4]*n.x+d[5]*n.y+d[6]*n.z;float wn=sst(.35f,.85f,dn)+1e-5f;float w=((j&1)?x:1-x)*((j>>1)?y:1-y)*(1-e*e)*wn+1e-7f;s=add(s,sc(v3(d[0],d[1],d[2]),w));ws+=w;}
  if(ws>1e-6f){float w=base*fminf(ws*1.5f,1);c=add(c,sc(s,w/ws));W0+=w;}}
 if(W0>1e-9f)*out=sc(c,1/W0);return W0;}
static V holefill(V p,V n){V c=v3(0,0,0);float W0=1e-9f;for(int i=0;i<nk;i++){K*k=&ks[i];V q=sub(p,k->e);float z=dot(q,k->f);if(z<.02f)continue;float iz=1/(z*k->th);float X=cl(dot(q,k->r)*iz*k->h/k->w,-.98f,.98f),Y=cl(-dot(q,k->u)*iz,-.98f,.98f);int x=(X+1)*.5f*k->w,y=(Y+1)*.5f*k->h;for(int j=0;j<16;j++){float r=.012f*k->h*(1+j*.35f),an=j*2.4f;int a=cl(x+r*cosf(an),0,k->w-1),b=cl(y+r*sinf(an),0,k->h-1);float*d=k->d+8ul*(b*(size_t)k->w+a);float dn=d[4]*n.x+d[5]*n.y+d[6]*n.z,e=(d[3]-z)/(.05f*z+.05f);float w=(fmaxf(dn,0)+.02f)/(1+e*e);c=add(c,sc(v3(d[0],d[1],d[2]),w));W0+=w;}}return sc(c,.55f/W0);}
static V RL={0,.5f,.85f};static float RK=.75f;void relief(float x,float y,float z,float k){RL=nrm(v3(x,y,z));RK=k;}
static float holes;static int COV;
static void*fw(void*_){struct RTCIntersectArguments ar;rtcInitIntersectArguments(&ar);ar.flags=RTC_RAY_QUERY_FLAG_COHERENT;static const float jx[4]={.375f,.875f,.125f,.625f},jy[4]={.125f,.375f,.625f,.875f};float ho=0;
 for(;;){int y0=__sync_fetch_and_add(&nextrow,2);if(y0>=H)break;float th=tanf(fov*.5f),px=2*th/H;
 for(int x0=0;x0<W;x0+=2){struct RTCRayHit16 r __attribute__((aligned(64)));int va[16] __attribute__((aligned(64)));V ds[16];
  for(int i=0;i<16;i++){int x=x0+((i>>2)&1),y=y0+(i>>3);va[i]=(x<W&&y<H&&(!COV||(i&3)==0))?-1:0;V d=nrm(add(cf,add(sc(cr,(2*(x+jx[i&3])/W-1)*th*W/H),sc(cu,(1-2*(y+jy[i&3])/H)*th))));ds[i]=d;r.ray.org_x[i]=eye.x;r.ray.org_y[i]=eye.y;r.ray.org_z[i]=eye.z;r.ray.dir_x[i]=d.x;r.ray.dir_y[i]=d.y;r.ray.dir_z[i]=d.z;r.ray.tnear[i]=1e-3f;r.ray.tfar[i]=1e9f;r.ray.time[i]=0;r.ray.mask[i]=1;r.ray.id[i]=i;r.ray.flags[i]=0;r.hit.geomID[i]=-1;r.hit.instID[0][i]=-1;}
  rtcIntersect16(va,sn,&r,&ar);
  for(int p4=0;p4<4;p4++){int x=x0+(p4&1),y=y0+(p4>>1);if(x>=W||y>=H)continue;int done=0;V c=v3(0,0,0),nn=c;float dp=1e4;float bw=0;int o=p4*4,ns=COV?1:4;
   for(int s=0;s<ns;s++){if(done>>s&1)continue;int i=o+s;if(r.hit.geomID[i]==-1u){int cnt=0;for(int q=s;q<ns;q++)if(!(done>>q&1)&&r.hit.geomID[o+q]==-1u){done|=1<<q;cnt++;}if(!COV)c=add(c,sc(sky(ds[i],0),cnt));if(cnt>bw){bw=cnt;nn=v3(0,0,0);}continue;}
    V g=nrm(v3(r.hit.Ng_x[i],r.hit.Ng_y[i],r.hit.Ng_z[i]));unsigned pr=r.hit.primID[i];int cnt=0;float t=r.ray.tfar[i];
    for(int q=s;q<ns;q++){int j=o+q;if(done>>q&1||r.hit.geomID[j]==-1u)continue;if(j!=i){if(MI[r.hit.primID[j]]!=MI[pr])continue;if(fabsf(SD[2*I[3*r.hit.primID[j]]]-SD[2*I[3*pr]])>1e-7f)continue;V g2=nrm(v3(r.hit.Ng_x[j],r.hit.Ng_y[j],r.hit.Ng_z[j]));if(fabsf(dot(g,g2))<.97f)continue;}done|=1<<q;cnt++;}
    S S_;float cs=fabsf(dot(g,ds[i]));FPX=t*px/sqrtf(fmaxf(cs,.06f));desc(&S_,eye,ds[i],t,pr,r.hit.u[i],r.hit.v[i],g);float z=t*dot(ds[i],cf);
    V L;M*m=S_.m;if(COV){V tmp;if(m->em<=0&&light(S_.p,S_.g,S_.g,z*px,ds[i],&tmp)<.004f)ho+=1;continue;}
    if(m->em>0&&m->kind!=4)L=S_.em;else{V E;float w=light(S_.p,S_.g,S_.g,z*px,ds[i],&E);if(w<.004f){V q=holefill(S_.p,S_.g);float k=w/.004f;E=w>1e-9f?mixv(q,E,k):q;ho+=cnt*.25f;}V a=v3(fmaxf(S_.a.x,.02f),fmaxf(S_.a.y,.02f),fmaxf(S_.a.z,.02f));{float A=.22f,q=(fmaxf(dot(S_.n,RL),0)+A)/(fmaxf(dot(S_.n0,RL),0)+A);q=cl(1+(q-1)*RK,.45f,1.7f);E=sc(E,q);}L=mul(E,a);if(m->em>0)L=add(L,S_.em);}
    if(fog>0){float f=1-expf(-t*fog);L=add(sc(L,1-f),sc(fogc,f));}
    c=add(c,sc(L,cnt));dp=fminf(dp,z);if(cnt>bw){bw=cnt;nn=S_.g;}}
   if(!COV){size_t k=y*(size_t)W+x;*(V*)(FO+3*k)=sc(c,.25f);FD[k]=dp;*(V*)(FN+3*k)=nn;}}}}
 FPX=0;pthread_mutex_lock(&mx);holes+=ho;pthread_mutex_unlock(&mx);return 0;}
static void go(void*(*f)(void*)){nextrow=0;pthread_t t[64];for(int i=0;i<NT;i++)pthread_create(t+i,0,f,0);for(int i=0;i<NT;i++)pthread_join(t[i],0);}
float fast_frame(float*cam,int w,int h,float*o,float*d,float*n,int cov){look(cam);W=w;H=h;FO=o;FD=d;FN=n;COV=cov;holes=0;go(fw);return holes/(w*(float)h);}
// tone, colour, the painter's edge line, vignette -> 8 bit
static float*Fo,*Fb;static unsigned char*F8;static float Pex,Psat,Pink,Pvig,Plut[4097];static int bw_,bh_;
static void*pw(void*_){for(;;){int y=__sync_fetch_and_add(&nextrow,1);if(y>=H)return 0;for(int x=0;x<W;x++){size_t k=y*(size_t)W+x;float*q=Fo+3*k;float fx=cl((x+.5f)*bw_/W-.5f,0,bw_-1.001f),fy=cl((y+.5f)*bh_/H-.5f,0,bh_-1.001f);int a=fx,b=fy;fx-=a;fy-=b;float c[3],g=0;
  for(int j=0;j<3;j++){float bl=(Fb[3*(b*bw_+a)+j]*(1-fx)+Fb[3*(b*bw_+a+1)+j]*fx)*(1-fy)+(Fb[3*((b+1)*bw_+a)+j]*(1-fx)+Fb[3*((b+1)*bw_+a+1)+j]*fx)*fy;float v=(q[j]*Pex+bl)*.75f;v=cl(v*(2.51f*v+.03f)/(v*(2.43f*v+.59f)+.14f),0,1);v=Plut[(int)(sqrtf(v)*4096)];c[j]=v;g+=v*(j==0?.3f:j==1?.59f:.11f);}
  float e=0;if(x>0&&y>0&&x<W-1&&y<H-1){float l=4*logf(fmaxf(FD[k],.05f))-logf(fmaxf(FD[k-1],.05f))-logf(fmaxf(FD[k+1],.05f))-logf(fmaxf(FD[k-W],.05f))-logf(fmaxf(FD[k+W],.05f));e=cl((fabsf(l)-.012f)*22,0,1);V nx=sub(*(V*)(FN+3*k+3),*(V*)(FN+3*k-3)),ny=sub(*(V*)(FN+3*(k+W)),*(V*)(FN+3*(k-W)));e=fmaxf(e,.7f*cl((sqrtf(dot(nx,nx))+sqrtf(dot(ny,ny))-.55f)*.9f,0,1));}
  float X=(x+.5f)/W-.5f,Y=(y+.5f)/H-.47f;float m=(1-Pink*e)*(1-Pvig*cl((X*X*1.7f+Y*Y*1.6f)*2.1f,0,1))*255;for(int j=0;j<3;j++)F8[3*k+j]=cl(g+(c[j]-g)*Psat,0,1)*m+.5f;}}}
void fast_post(float*o,float*bl,int bw,int bh,unsigned char*u8,float ex,float sat,float ink,float vig){Fo=o;Fb=bl;bw_=bw;bh_=bh;F8=u8;Pex=ex;Psat=sat;Pink=ink;Pvig=vig;for(int i=0;i<=4096;i++){float v=powf((i/4096.f)*(i/4096.f),1/2.2f);Plut[i]=v*.80f+.20f*v*v*(3-2*v);}go(pw);}
// ink sprite (cairo ARGB, premultiplied) over the frame, hidden by what stands in front
void over(unsigned char*u8,int w,int h,unsigned char*s,int sw,int sh,int st,int x0,int y0,float*dep,float Z,float*li,float fy,float hh){for(int y=0;y<sh;y++){int Y=y+y0;if(Y<0||Y>=h)continue;float v=hh>0?.90f+.14f*cl((fy-Y)/hh,0,1):1;for(int x=0;x<sw;x++){int X=x+x0;if(X<0||X>=w)continue;unsigned char*p=s+y*st+4*x;if(!p[3])continue;if(dep&&dep[Y*(size_t)w+X]<Z)continue;unsigned char*q=u8+3*(Y*(size_t)w+X);float a=1-p[3]/255.f;for(int j=0;j<3;j++)q[j]=cl(q[j]*a+p[2-j]*v*li[j],0,255);}}}
