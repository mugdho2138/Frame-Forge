// From light to film for one picture: glow, curve, colour, edge, grain. Same sums as Film.develop, for moving pictures.
#include <math.h>
#include <stdint.h>
void develop(const float*im,const float*glow,const float*edge,const float*grain,int n,const float*g,uint8_t*o){
  float sat=g[0],con=g[1],bl=g[2]; const float*S=g+3,*H=g+6; float L[4097];
  for(int i=0;i<=4096;i++)L[i]=powf(i/4096.f,1/2.2f);
  for(int i=0;i<n;i++){ float c[3];
    for(int k=0;k<3;k++){ float a=(im[3*i+k]+glow[3*i+k]*bl)*.62f; a=(a*(2.51f*a+.03f))/(a*(2.43f*a+.59f)+.14f); a=a<0?0:a>1?1:a; if(a<.02f)c[k]=powf(a,1/2.2f); else{float q=a*4096;int j=(int)q; if(j>4095)j=4095; c[k]=L[j]+(L[j+1]-L[j])*(q-j);} }
    float l=.299f*c[0]+.587f*c[1]+.114f*c[2],d=(1-l)*(1-l),h=l*l;
    for(int k=0;k<3;k++){ float v=l+(c[k]-l)*sat+S[k]*d+H[k]*h; v=((v-.42f)*con+.42f)*edge[i]+grain[i]; v=v<0?0:v>1?1:v; o[3*i+k]=(uint8_t)(v*255+.5f);} }
}
