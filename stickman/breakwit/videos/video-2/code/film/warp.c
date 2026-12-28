// forward warp of lit pictures with depth to a new camera; triangles, z-buffer, holes marked
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <pthread.h>
typedef unsigned char u8;
typedef struct{const float*M;const u8*c;const float*d;int w,h;const float*fr;int W,H;float*O;float*Z;int y0,y1;float cut;int fill;float*P;}J;
// key camera: e(3) r(3) u(3) f(3) tx ty ; new: same
static void tri(J*j,const float*a,const float*b,const float*c,const u8*ca,const u8*cb,const u8*cc,float bad){
 float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
 int X0=(int)ceilf(x0),X1=(int)floorf(x1),Y0=(int)ceilf(y0),Y1=(int)floorf(y1);if(X0<0)X0=0;if(X1>=j->W)X1=j->W-1;if(Y0<j->y0)Y0=j->y0;if(Y1>=j->y1)Y1=j->y1-1;if(X0>X1||Y0>Y1)return;
 float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-9f)return;float ia=1/ar;
 for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float w1=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))*ia,w2=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))*ia,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
  float iz=w0*a[2]+w1*b[2]+w2*c[2];int q=y*j->W+x;float*z=j->Z+q;float *o=j->O+4*q;
  if(bad>0){ if(o[3]>=1)continue; float far=fminf(a[2],fminf(b[2],c[2])); if(o[3]>0&&*z<=far)continue; *z=far; const u8*k=a[2]<=b[2]&&a[2]<=c[2]?ca:(b[2]<=c[2]?cb:cc);o[0]=k[0];o[1]=k[1];o[2]=k[2];o[3]=.02f;continue;}
  if(iz<=*z&&o[3]>=.5f)continue;*z=iz;o[0]=w0*ca[0]+w1*cb[0]+w2*cc[0];o[1]=w0*ca[1]+w1*cb[1]+w2*cc[1];o[2]=w0*ca[2]+w1*cb[2]+w2*cc[2];o[3]=1;}}
static void*pj(void*v){J*j=v;const float*k=j->fr,*n=j->fr+14;int w=j->w,h=j->h;for(int y=j->y0;y<j->y1;y++)for(int x=0;x<w;x++){float d=j->d[y*w+x],sx=((x+.5f)/w*2-1)*k[12],sy=(1-(y+.5f)/h*2)*k[13];float p[3];for(int i=0;i<3;i++)p[i]=k[i]+d*(k[9+i]+sx*k[3+i]+sy*k[6+i])-n[i];
 float X=p[0]*n[3]+p[1]*n[4]+p[2]*n[5],Y=p[0]*n[6]+p[1]*n[7]+p[2]*n[8],Z=p[0]*n[9]+p[1]*n[10]+p[2]*n[11];float*q=j->P+3*(y*w+x);if(Z<.03f){q[2]=-1;continue;}q[0]=(X/Z/n[12]*.5f+.5f)*j->W-.5f;q[1]=(.5f-Y/Z/n[13]*.5f)*j->H-.5f;q[2]=1/Z;}return 0;}
static void*rs(void*v){J*j=v;int w=j->w,h=j->h;for(int pass=0;pass<2;pass++)for(int y=0;y<h-1;y++){for(int x=0;x<w-1;x++){const float*P=j->P+3*(y*w+x),*a=P,*b=P+3,*c=P+3*w,*d=c+3;if(a[2]<=0||b[2]<=0||c[2]<=0||d[2]<=0)continue;
 float ym=fminf(fminf(a[1],b[1]),fminf(c[1],d[1])),yM=fmaxf(fmaxf(a[1],b[1]),fmaxf(c[1],d[1]));if(yM<j->y0||ym>=j->y1)continue;
 const float*D=j->d+y*w+x;float mn=fminf(fminf(D[0],D[1]),fminf(D[w],D[w+1])),mx=fmaxf(fmaxf(D[0],D[1]),fmaxf(D[w],D[w+1]));float bad=(mx-mn>j->cut*mn)?1:0;
 if(bad){ // a real edge or just a floor seen flat? second differences tell
  if(x>0&&y>0&&x<w-2&&y<h-2){float i0=1/D[0],ix=fabsf(1/D[1]-2*i0+1/D[-1]),iy=fabsf(1/D[w]-2*i0+1/D[-w]),i1=1/D[w+1],jx=fabsf(1/D[w+2]-2*i1+1/D[w]),jy=fabsf(1/D[2*w+1]-2*i1+1/D[1]);if(ix+iy+jx+jy<.012f*i0)bad=0;}}
 if((pass==0)==(bad>0))continue;const u8*C=j->c+3*(y*w+x);tri(j,a,b,c,C,C+3,C+3*w,bad);tri(j,b,d,c,C+3,C+3*w+3,C+3*w,bad);}}return 0;}
void warp(const u8*c,const float*d,int w,int h,const float*cams,int W,int H,float*O,float*Z,float cut,int nt){float*P=malloc(12ul*w*h);memset(O,0,16ul*W*H);memset(Z,0,4ul*W*H);J j[16];pthread_t t[16];
 for(int i=0;i<nt;i++){j[i]=(J){0,c,d,w,h,cams,W,H,O,Z,h*i/nt,h*(i+1)/nt,cut,0,P};pthread_create(t+i,0,pj,j+i);}for(int i=0;i<nt;i++)pthread_join(t[i],0);
 for(int i=0;i<nt;i++){j[i].y0=H*i/nt;j[i].y1=H*(i+1)/nt;pthread_create(t+i,0,rs,j+i);}for(int i=0;i<nt;i++)pthread_join(t[i],0);free(P);}
// two warps -> one picture. w: how much of the second
void blend(const float*A,const float*ZA,const float*B,const float*ZB,int n,float w,float*O,float*Z){for(int i=0;i<n;i++){float a=A[4*i+3],b=B[4*i+3];float ka=(1-w)*(a>.5f?1:a*.02f+1e-6f),kb=w*(b>.5f?1:b*.02f+1e-6f);
 if(a>.5f&&b>.5f){float r=ZA[i]/ZB[i];if(r>1.06f||r<.94f){ // they disagree: trust the nearer key more strongly
   float q=w*w/(w*w+(1-w)*(1-w));ka=1-q;kb=q;}}
 float s=ka+kb;if(s<=0){O[3*i]=O[3*i+1]=O[3*i+2]=0;Z[i]=0;continue;}ka/=s;kb/=s;for(int c=0;c<3;c++)O[3*i+c]=ka*A[4*i+c]+kb*B[4*i+c];Z[i]=ka>kb?ZA[i]:ZB[i];}}
// person or thing: premultiplied RGBA over the picture where nearer
void over(u8*U,const float*Z,int W,int H,const u8*S,int w,int h,int x0,int y0,float iz,const float*t){for(int y=0;y<h;y++){int Y=y+y0;if(Y<0||Y>=H)continue;for(int x=0;x<w;x++){int X=x+x0;if(X<0||X>=W)continue;const u8*s=S+4*(y*w+x);if(!s[3])continue;int q=Y*W+X;if(Z[q]>iz)continue;u8*u=U+3*q;float a=s[3]/255.f;for(int c=0;c<3;c++){float v=s[c]*a*t[c]+u[c]*(1-a);u[c]=v>255?255:v;}}}}
