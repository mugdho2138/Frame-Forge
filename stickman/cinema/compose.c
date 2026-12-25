// Light and stack the ink layers of one person. Same sums as rig.relight and rig.compose, only where there is ink.
#include <math.h>
#include <stdint.h>
// smallest box with alpha above lim, in a BGRA picture; 0 when it is empty
int box(const uint8_t*p,int stride,int w,int h,int lim,int*b){
  int y0=h,y1=-1,x0=w,x1=-1;
  for(int y=0;y<h;y++){ const uint32_t*r=(const uint32_t*)(p+(long)y*stride); uint32_t any=0; for(int x=0;x<w;x++)any|=r[x]; if(!(any>>24))continue;
    int a=-1,z=-1; for(int x=0;x<w;x++)if((int)(r[x]>>24)>lim){a=x;break;} if(a<0)continue; for(int x=w-1;x>=a;x--)if((int)(r[x]>>24)>lim){z=x;break;}
    if(y<y0)y0=y; y1=y; if(a<x0)x0=a; if(z>x1)x1=z; }
  if(y1<0)return 0; b[0]=y0;b[1]=y1+1;b[2]=x0;b[3]=x1+1; return 1; }
void alphas(const uint8_t*p,int stride,int w,int h,uint8_t*mask,float*al){ for(int y=0;y<h;y++){ const uint8_t*r=p+(long)y*stride; for(int x=0;x<w;x++){uint8_t a=r[4*x+3]; al[(long)y*w+x]=a/255.f; mask[(long)(y+1)*(w+2)+x+1]=a>110;} } }
void dome(const float*d,int n,float R,float*h){ for(int i=0;i<n;i++){ float u=d[i]/R; u=u<1?u:1; u=1-u; float v=1-u*u; h[i]=sqrtf(v>0?v:0)*R; } }
// L: key xyz, key colour*.78, ambient, rim xyz (unit), rim colour, rim_k*1.9
// h is (h+2)x(w+2): the height with one mirrored pixel all round
void lit(const uint8_t*p,int stride,int w,int h,const float*H,const float*L,float*out,int ostride){
  int s=w+2;
  for(int y=0;y<h;y++){ const uint8_t*r=p+(long)y*stride; const float*u=H+(long)y*s+1,*m=u+s,*d=m+s; float*o=out+(long)y*ostride;
    int a=0,z=w; while(a<w&&!r[4*a+3])a++; while(z>a&&!r[4*z-1])z--;
    for(int x=a;x<z;x++){
      float A=r[4*x+3]*(1/255.f),cr=r[4*x+2]*(1/255.f),cg=r[4*x+1]*(1/255.f),cb=r[4*x]*(1/255.f);
      float gx=((u[x+1]-u[x-1])+2*(m[x+1]-m[x-1])+(d[x+1]-d[x-1]))*.125f, gy=((u[x-1]-d[x-1])+2*(u[x]-d[x])+(u[x+1]-d[x+1]))*.125f;
      float n=1/sqrtf(1+gx*gx+gy*gy),nx=-gx*n,ny=-gy*n,nz=n;
      float q=(nx*L[0]+ny*L[1]+nz*L[2]+.18f)*(1/1.18f); q=q<0?0:q>1?1:q;
      float t=nx*L[9]+ny*L[10]; t=t<0?0:t>1?1:t; float e=1-nz; e=e<0?0:e;
      float rm=powf(t+1e-12f,1.4f)*powf(e+1e-12f,1.1f)*L[14];
      float l=cr>cg?cr:cg; l=l>cb?l:cb; l*=1.6f; l=l<1?l:1; rm*=A*(.30f+.70f*l);
      float R=cr*(L[6]+q*L[3])+rm*L[11],G=cg*(L[7]+q*L[4])+rm*L[12],B=cb*(L[8]+q*L[5])+rm*L[13];
      R=R<A?R:A;G=G<A?G:A;B=B<A?B:A; float k=1-A; o[4*x]=R+o[4*x]*k;o[4*x+1]=G+o[4*x+1]*k;o[4*x+2]=B+o[4*x+2]*k;o[4*x+3]=A+o[4*x+3]*k; } } }
void dim(float*out,int ostride,const float*s,int w,int h){ for(int y=0;y<h;y++){ float*o=out+(long)y*ostride; const float*q=s+(long)y*w; for(int x=0;x<w;x++){ float k=1-.36f*q[x]; o[4*x]*=k;o[4*x+1]*=k;o[4*x+2]*=k; } } }
// writes the finished bytes and wipes the sums for the next person
void done(float*out,int ostride,int w,int h,uint8_t*o,int stride){ for(int y=0;y<h;y++){ float*q=out+(long)y*ostride; uint8_t*r=o+(long)y*stride; for(int x=0;x<4*w;x++){ float v=q[x]; v=v<0?0:v>1?1:v; r[x]=(uint8_t)(v*255+.5f); q[x]=0; } } }
