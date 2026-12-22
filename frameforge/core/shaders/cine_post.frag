in vec2 uv;out vec4 o;
uniform sampler2D raw,ao,cl,bl;uniform sampler3D nz;
uniform mat3 rays;uniform vec2 px;uniform float focus,apert,expo,cbase,ctop,cover,far;uniform vec2 cwind,dir;uniform int cq;
#ifdef AO
uniform float unit;
void main(){
 float z=texture(raw,uv).a;if(z>90.*unit){o=vec4(1);return;}
 vec2 k=vec2(rays[0].x,rays[1].y);
 #define VP(q,d) vec3((q*2.-1.)*k*d,-d)
 vec3 p=VP(uv,z);
 float zx=texture(raw,uv+vec2(px.x,0)).a,zy=texture(raw,uv+vec2(0,px.y)).a,zX=texture(raw,uv-vec2(px.x,0)).a,zY=texture(raw,uv-vec2(0,px.y)).a;
 vec3 dx=abs(zx-z)<abs(zX-z)?VP(uv+vec2(px.x,0),zx)-p:p-VP(uv-vec2(px.x,0),zX);
 vec3 dy=abs(zy-z)<abs(zY-z)?VP(uv+vec2(0,px.y),zy)-p:p-VP(uv-vec2(0,px.y),zY);
 vec3 n=normalize(cross(dx,dy));
 float R=clamp(z*.07,.05*unit,.45*unit),s=0.,a=h1(gl_FragCoord.xy)*6.28;
 for(int i=0;i<9;i++){float f=(float(i)+.6)/9.,t=a+float(i)*2.4;vec2 q=uv+vec2(cos(t),sin(t))*f*R/(z*k*2.);
  float d=texture(raw,q).a;vec3 u=VP(q,d)-p;float l=length(u);s+=max(0.,dot(u/max(l,1e-4),n)-.12)*smoothstep(R*1.6,R*.3,l);}
 o=vec4(clamp(1.-s/9.*2.1,0.,1.));}
#endif
#ifdef CLOUD
float dens(vec3 p,bool fine){
 float h=(p.y-cbase)/(ctop-cbase);if(h<0.||h>1.)return 0.;
 vec3 q=(p+vec3(cwind.x,0.,cwind.y))/(ctop-cbase);
 float b=texture(nz,q*.115+vec3(.1,0.,.3)).r;
 float prof=smoothstep(0.,.08,h)*(1.-smoothstep(.25,1.,h));
 float d=(b-(1.-cover))*2.1*prof-h*.10;
 d*=smoothstep(0.,.05,h);
 if(d<=0.)return 0.;
 if(fine){float e=texture(nz,q*.62).g*.62+texture(nz,q*1.9).g*.38;d-=(1.-e)*.42*(1.-min(d,1.));}
 return clamp(d*3.2,0.,1.);}
void main(){
 vec3 r=normalize(rays*vec3(uv*2.-1.,1.));vec3 fwd=normalize(rays*vec3(0.,0.,1.));
 float z=texture(raw,uv).a;float tm=z>=far*.5?1e6:z/dot(r,fwd);
 o=vec4(0,0,0,1);
 float t0,t1;if(abs(r.y)<1e-4)r.y=1e-4;
 float ta=(cbase-eye.y)/r.y,tb=(ctop-eye.y)/r.y;t0=max(0.,min(ta,tb));t1=min(max(ta,tb),tm);
 float mx=(ctop-cbase)*26.;t1=min(t1,mx);
 if(t1<=t0)return;
 float t=t0,H=ctop-cbase,st=H*.02+t*.03;t+=st*h1(gl_FragCoord.xy);
 float T=1.;vec3 S=vec3(0);float mu=dot(r,sun);
 float ph=mix(.55+.45*mu*mu,1.9*pow(max(mu,0.),8.)+.7,.5);
 float sg=9./(ctop-cbase);
 for(int i=0;i<cq;i++){if(t>t1||T<.02)break;vec3 p=eye+r*t;float d=dens(p,true);
  if(d>0.){float l=0.;float q=(ctop-cbase)*.06;for(int j=0;j<4;j++){l+=dens(p+sun*q,j<1)*q;q*=1.9;}
   float be=max(exp(-l*sg*.75),.32*exp(-l*sg*.16));float h=clamp((p.y-cbase)/(ctop-cbase),0.,1.);
   vec3 c=sunCol*be*ph*.40+mix(vec3(.33,.40,.52),vec3(.56,.69,.88),h)*ambS/vec3(.36,.47,.66)*.72;
   float at=exp(-d*sg*st);float fa=exp(-t/((ctop-cbase)*13.));c=mix(skyc(vec3(r.x,abs(r.y)*.5+.03,r.z)),c,fa);
   S+=T*c*(1.-at);T*=at;}
  t+=st;st=H*.02+(t-t0*.5)*.045;}
 o=vec4(S,T);}
#endif
#ifdef SHAFT
// Light shafts: air lit by the sun, tested against the real shadow map.
uniform sampler2DShadow smap;uniform mat4 lv;uniform float shaft,unit;
void main(){
 vec3 r=normalize(rays*vec3(uv*2.-1.,1.)),fwd=normalize(rays*vec3(0.,0.,1.));float L=min(texture(raw,uv).a/dot(r,fwd),42.*unit),st=L/30.,t=st*h1(gl_FragCoord.xy),s=0.;
 for(int i=0;i<30;i++){vec3 q=(lv*vec4(eye+r*t,1.)).xyz*.5+.5;float k=any(greaterThan(abs(q-.5),vec3(.495)))?.55:texture(smap,vec3(q.xy,q.z-.0004));s+=k*exp(-t/unit*.035);t+=st;}
 float mu=dot(r,sun),g=.68,ph=(1.-g*g)/pow(max(1.+g*g-2.*g*mu,1e-3),1.5);
 o=vec4(sunCol*s*st/unit*ph*shaft*.02,1.);}
#endif
#ifdef COMB
uniform sampler2D sh;uniform float shaft;
void main(){
 vec4 c=texture(raw,uv);
 float a=0.;for(int i=0;i<4;i++)a+=texture(ao,uv+(vec2(i&1,i>>1)-.5)*px*4.).r;
 c.rgb*=mix(1.,a*.25,.8);
 vec4 k=vec4(0);for(int i=0;i<4;i++)k+=texture(cl,uv+(vec2(i&1,i>>1)-.5)*px*5.);k*=.25;
 c.rgb=c.rgb*k.a+k.rgb;
 if(shaft>0.){vec3 q=vec3(0.);float w=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){float g=exp(-float(i*i+j*j)*.22);q+=g*texture(sh,uv+vec2(i,j)*px*4.).rgb;w+=g;}c.rgb+=q/w;}
 o=c;}
#endif
#ifdef MOTION
uniform mat4 pvp;uniform float shut;
void main(){ // shutter blur from the camera path: each pixel is swept back to where it stood one frame ago
 vec4 c=texture(raw,uv);vec4 q=pvp*vec4(eye+rays*vec3(uv*2.-1.,1.)*c.a,1.);
 vec2 vel=q.w>1e-4?(uv-(q.xy/q.w*.5+.5))*shut:vec2(0.);float l=length(vel/px);vel*=min(1.,46./max(l,1e-3));
 if(l<.6){o=c;return;}
 vec3 s=c.rgb;float w=1.,j=h1(gl_FragCoord.xy)-.5;
 for(int i=0;i<10;i++){float f=(float(i)+.5+j*.9)/10.-.5;vec4 t=texture(raw,uv+vel*f);float k=t.a>c.a*.93?1.:.35;s+=min(t.rgb,vec3(7.))*k;w+=k;}
 o=vec4(s/w,c.a);}
#endif
#ifdef BRIGHT
void main(){vec3 s=vec3(0);for(int i=0;i<4;i++)s+=min(texture(raw,uv+(vec2(i&1,i>>1)-.5)*px*4.).rgb,vec3(9.));o=vec4(max(s*.25-1.15,0.)+s*.012,1);}
#endif
#ifdef BLUR
void main(){vec3 s=vec3(0);float w=0.;for(int i=-9;i<=9;i++){float g=exp(-float(i*i)/34.);s+=g*texture(raw,uv+dir*float(i)).rgb;w+=g;}o=vec4(s/w,1);}
#endif
#if defined(FINAL)||defined(LENS)
float coc(float z){return clamp((z-focus)/max(z,.01)*apert,-.012,.012);}
#endif
#ifdef LENS
void main(){
 vec4 c=texture(raw,uv);float r0=coc(c.a);vec3 s=min(c.rgb,vec3(6.));float w=1.;float asp=px.x/px.y;
 float mr=abs(r0);for(int i=0;i<6;i++){float a=float(i)*1.047;float r=coc(texture(raw,uv+vec2(cos(a)*asp,sin(a))*.007).a);if(r<0.)mr=max(mr,-r);}
 if(mr>.0006)for(int i=1;i<22;i++){float f=sqrt(float(i)/22.),a=float(i)*2.39996+h1(gl_FragCoord.xy)*.5;
  vec4 t=texture(raw,uv+vec2(cos(a)*asp,sin(a))*f*mr);float rt=coc(t.a);
  float k=t.a>c.a+.02?min(abs(rt),abs(r0)):abs(rt);float g=smoothstep(f*mr*.75,f*mr*1.05+1e-5,k+.0002);s+=min(t.rgb,vec3(6.))*g;w+=g;}
 o=vec4(s/w,mr);}
#endif
#ifdef FINAL
uniform sampler2D ln;uniform vec3 toneLo,toneHi;uniform vec2 toneK;
vec4 crisp(vec2 u){ // Catmull-Rom reconstruction in five bilinear reads, clamped against ringing
 vec2 ts=1./px,p=u*ts,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,a=(c-1.)*px,b=(c+w2/w)*px,d=(c+2.)*px;
 vec4 m=texture(raw,b),q=texture(raw,vec2(b.x,a.y))*w.x*w0.y+texture(raw,vec2(a.x,b.y))*w0.x*w.y+m*w.x*w.y+texture(raw,vec2(d.x,b.y))*w3.x*w.y+texture(raw,vec2(b.x,d.y))*w.x*w3.y;
 q/=w.x*w0.y+w0.x*w.y+w.x*w.y+w3.x*w.y+w.x*w3.y;return vec4(clamp(q.rgb,m.rgb*.55,m.rgb*1.6+.02),texture(raw,u).a);}
void main(){
 vec4 c=crisp(uv);vec4 l=(texture(ln,uv+vec2(px.x,px.y)*.5)+texture(ln,uv-vec2(px.x,px.y)*.5))*.5;
 float m=smoothstep(.0007,.0017,max(abs(coc(c.a)),l.a*step(coc(c.a),l.a)*step(.0009,l.a)));vec3 s=mix(c.rgb,l.rgb,m);float w=1.;
 vec3 x=s/w+texture(bl,uv).rgb*.20;
 x*=expo;x*=1.-.62*dot(uv-.5,uv-.5);
 // filmic curve with gentle warm highlights
 x=mix(x,vec3(dot(x,vec3(.21,.71,.08))),-.06);x=max(x,0.);
 x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);x=clamp(x,0.,1.);
 if(toneK.x!=1.||toneK.y!=1.||toneLo!=vec3(1.)||toneHi!=vec3(1.)){float y=dot(x,vec3(.21,.71,.08));x=mix(vec3(y),x,toneK.y)*mix(toneLo,toneHi,smoothstep(.02,.55,y));x=clamp(x,0.,1.);x=mix(x,x*x*(3.-2.*x),toneK.x-1.);}
 x=pow(max(x,0.),vec3(.4545));x+=(h1(gl_FragCoord.xy+fract(clock*7.13)*917.)-.5)*.012;
 o=vec4(x,1);}
#endif
