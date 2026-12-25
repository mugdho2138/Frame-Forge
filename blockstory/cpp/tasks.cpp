#include <thread>
#include <atomic>
#include <vector>
#include <cstdlib>
typedef void(*F)(void*,int,int,int,int,int,int,int,int,int,int);
extern "C"{void ISPCLaunch(void**h,void*f,void*d,int a,int b,int c){*h=(void*)1;int n=a*b*c;std::atomic<int>k{0};int T=std::thread::hardware_concurrency();std::vector<std::thread>v;for(int t=0;t<T;t++)v.emplace_back([&,t]{int i;while((i=k++)<n)((F)f)(d,t,T,i,n,i,0,0,n,1,1);});for(auto&x:v)x.join();}
void ISPCSync(void*){} void*ISPCAlloc(void**,int64_t s,int32_t a){return aligned_alloc(a<64?64:a,(s+63)/64*64);}}
#include <cmath>
#include <algorithm>
// Edge-aware a-trous clean-up. Light is filtered without the surface colour, so textures stay sharp.
template<class F>static void rows(int H,F f){std::atomic<int>k{0};std::vector<std::thread>v;int T=std::thread::hardware_concurrency();for(int t=0;t<T;t++)v.emplace_back([&]{int y;while((y=k++)<H)f(y);});for(auto&x:v)x.join();}
extern "C" void clean(int W,int H,const float*g,float*o,int passes,float sl){
 std::vector<float>a(W*H*6),b(W*H*6);for(int i=0;i<W*H;i++)for(int c=0;c<6;c++)a[i*6+c]=g[i*13+c];
 static const float K[5]={.0625f,.25f,.375f,.25f,.0625f};
 for(int s=0;s<passes;s++){int st=1<<s;float ls=sl/(1<<s);
  rows(H,[&](int y){for(int x=0;x<W;x++){int i=y*W+x;const float*G=g+i*13,*p=&a[i*6];float w1=0,w2=0,S[6]={0};float lp=p[0]+p[1]+p[2],lq=p[3]+p[4]+p[5];
   for(int v=0;v<5;v++){int Y=y+(v-2)*st;if(Y<0||Y>=H)continue;for(int u=0;u<5;u++){int X=x+(u-2)*st;if(X<0||X>=W)continue;int j=Y*W+X;const float*Q=g+j*13,*q=&a[j*6];
    float dn=0,da=0;for(int c=0;c<3;c++){float e=G[9+c]-Q[9+c];dn+=e*e;e=G[6+c]-Q[6+c];da+=e*e;}float dz=(G[12]-Q[12])/(.02f*G[12]+.02f*st);
    float k=K[u]*K[v]*std::exp(-dn*18-da*14-dz*dz*.12f);float l=q[0]+q[1]+q[2],m=q[3]+q[4]+q[5];
    float r=k*std::exp(-std::fabs(l-lp)/(ls*(.15f+std::min(l,lp)))),t=k*std::exp(-std::fabs(m-lq)/(ls*.6f*(.08f+std::min(m,lq))));w1+=r;w2+=t;for(int c=0;c<3;c++){S[c]+=r*q[c];S[3+c]+=t*q[3+c];}}}
   for(int c=0;c<3;c++){b[i*6+c]=S[c]/w1;b[i*6+3+c]=S[3+c]/w2;}}});std::swap(a,b);}
 rows(H,[&](int y){for(int x=0;x<W;x++){int i=y*W+x;for(int c=0;c<3;c++)o[i*3+c]=a[i*6+c]*g[i*13+6+c]+a[i*6+3+c];}});}
