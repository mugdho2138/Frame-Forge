in vec2 uv;out vec4 o;uniform mat3 rays;uniform vec4 storm;
// storm = (mode/strength, spin, azimuth or drift, lightning). 0..1: one storm mass standing on the horizon. 2: the hurricane from high above.
mat2 rot(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}
float mass(vec3 p){                                                  // >0 inside; p.y up, axis at the origin
 float r=length(p.xz),a=atan(p.x,-p.z),y=p.y/1.25;
 float R=mix(.78,1.02,smoothstep(.05,.16,y))+.30*smoothstep(.17,.27,y)+.30*smoothstep(.32,.44,y)+.42*smoothstep(.50,.66,y);
 float tw=a*1.+storm.y*.6+y*5.;
 R+=.045*sin(y*52.+a*2.+storm.y)*smoothstep(.75,.45,y);
 R+=(fbm(vec2(tw*1.9,y*6.))-.5)*.34+(fbm(vec2(tw*6.,y*17.))-.5)*.15+(fbm(vec2(tw*17.,y*44.))-.5)*.05;
 float base=.070+.030*fbm(vec2(tw*3.,2.));
 return min(R-r,min((y-base)*1.6,(.74+.14*fbm(p.xz*1.6)-y)*1.25));}
vec3 ground(vec3 d,vec3 c){
 vec2 h=rot(-storm.z)*d.xz;vec3 q=vec3(h.x,max(d.y,0.),h.y);vec3 C=vec3(0,0,3.4);
 vec2 sz=rot(-storm.z)*sun.xz;vec3 L=normalize(vec3(sz.x,sun.y+.12,sz.y));
 float az=atan(q.x,q.z);
 // rain curtain between the base and the sea
 float rc=smoothstep(.235,.165,abs(az))*smoothstep(.052,.030,q.y)*(.60+.40*fbm(vec2(az*60.+q.y*9.,1.)));c=mix(c,ambS*.42+skyL*.10,rc*.90);
 float b=dot(q.xz,C.xz),k=dot(q.xz,q.xz),R=2.35,D=b*b-k*(dot(C.xz,C.xz)-R*R);
 if(D>0.){float t0=(b-sqrt(D))/k,t1=(b+sqrt(D))/k;t1=min(t1,1.2/max(q.y,1e-3));t0=max(t0,.05/max(q.y,1e-3));
  float dt=(t1-t0)/56.,t=t0;bool hit=false;
  if(dt>0.)for(int i=0;i<56;i++){if(mass(q*t-C)>0.){hit=true;break;}t+=dt;}
  if(hit){float a=t-dt,e=t;for(int i=0;i<6;i++){float m=(a+e)*.5;if(mass(q*m-C)>0.)e=m;else a=m;}vec3 p=q*e-C;
   float s0=mass(p),E=.022;vec3 n=-normalize(vec3(mass(p+vec3(E,0,0))-s0,mass(p+vec3(0,E,0))-s0,mass(p+vec3(0,0,E))-s0)+1e-5);
   float y=p.y/1.25,ao=smoothstep(.02,.62,y);float lam=clamp(dot(n,L)*.75+.25,0.,1.);
   vec3 col=mix(ambS*.20,ambS*.80+skyL*.16,ao)*(.62+.38*n.y)+sunCol*lam*lam*mix(.10,.62,ao);
   float g=exp(-dot(p.xy-vec2(.25*sin(floor(clock*.38)*2.7),.42),p.xy-vec2(.25*sin(floor(clock*.38)*2.7),.42))*9.);col+=vec3(.62,.70,1.)*storm.w*g*1.5;
   float rim=clamp(1.-abs(dot(n,q)),0.,1.);col+=sunCol*.10*pow(rim,4.)*ao;
   c=mix(col,c,.10+.35*exp(-q.y*34.));}}
 return c;}
float deck(vec2 q,out float dn){
 q-=vec2(.05,.95);float r=length(q);float w=1.75*log(r+.12)-storm.y;vec2 k=rot(-w)*q;float a=atan(k.y,k.x);
 float n=fbm(k*1.5+4.),n2=fbm(k*5.2+n*2.),n3=fbm(k*17.);
 float arm=pow(.5+.5*cos(2.*a+(n-.5)*3.),1.4),arm2=.5+.5*cos(5.*a+(n-.5)*6.);
 float cdo=smoothstep(1.75,.45,r);float env=smoothstep(4.3,1.5,r);
 dn=env*(.62*arm+.20*arm2)+1.05*cdo+(n-.5)*.75+(n2-.5)*.50+(n3-.5)*.16-.10;dn*=smoothstep(4.9,3.2,r);
 float eye_=smoothstep(.13,.27,r);dn*=eye_;
 return .27*smoothstep(.22,1.05,dn)*(1.+.35*exp(-pow((r-.34)/.16,2.)));}
vec3 above(vec3 d){
 vec3 E=vec3(0.,3.1,-5.4+storm.z);float yb=d.y+.10*d.x*d.x;vec3 L=normalize(vec3(-.80,.36,.42));
 vec3 sp=vec3(.004,.007,.018)+vec3(.10,.26,.62)*exp(-max(yb+.02,0.)*30.)+vec3(.9,.55,.30)*exp(-max(yb+.02,0.)*85.)*.6;
 if(yb>-.02)return sp;
 d=normalize(vec3(d.x,yb,d.z));float s=(.62-E.y)/d.y,s1=-E.y/d.y,dn=0.;vec3 p=E+d*s1;
 float coast=-2.10+.55*(fbm(p.xz*.8)-.5)+.22*(fbm(p.xz*3.1)-.5)+.38*p.x*.4;
 float land=smoothstep(.02,-.02,p.z-coast);
 vec3 sea=vec3(.006,.024,.052)+vec3(.02,.045,.075)*fbm(p.xz*2.)+vec3(.9,.6,.36)*.10*pow(clamp(dot(reflect(d,vec3(0,1,0)),L),0.,1.),9.);
 float cl=smoothstep(.70,.92,vn(p.xz*95.))*smoothstep(.42,.62,fbm(p.xz*3.4+3.));float ny=exp(-dot(p.xz-vec2(.10,-2.42),p.xz-vec2(.10,-2.42))*9.);
 float rd=(smoothstep(.02,.0,abs(fract(p.x*1.3+p.z*.5+fbm(p.xz*2.)*.5)-.5))+smoothstep(.02,.0,abs(fract(p.z*1.7-p.x*.4+fbm(p.xz*2.+5.)*.6)-.5)))*.30*smoothstep(.2,.7,vn(p.xz*60.));
 vec3 gr=vec3(.012,.020,.016)+vec3(.012,.012,.008)*fbm(p.xz*6.)+vec3(1.,.62,.26)*(cl*.55+rd*.35+ny*(.35+1.9*smoothstep(.45,.95,vn(p.xz*150.))));
 vec3 c=mix(sea,gr,land);
 float dt=(s1-s)/60.;bool hit=false;float h=0.;for(int i=0;i<60;i++){vec3 q=E+d*s;h=deck(q.xz,dn);if(q.y<h){hit=true;break;}s+=dt;}
 if(hit){float a0=s-dt,e0=s;for(int i=0;i<7;i++){float m=(a0+e0)*.5;vec3 q=E+d*m;if(q.y<deck(q.xz,dn))e0=m;else a0=m;}s=e0;}
 vec3 q=E+d*(hit?s:s1);h=deck(q.xz,dn);float a=smoothstep(.10,.42,dn);
 if(a>0.){float x,e=.018;vec3 n=normalize(vec3(h-deck(q.xz+vec2(e,0),x),e*1.25,h-deck(q.xz+vec2(0,e),x)));
  float sh=1.;for(int i=1;i<7;i++){vec3 u=vec3(q.x,h,q.z)+L*(.055*float(i*i)*.5+.03);sh=min(sh,1.-clamp((deck(u.xz,x)-u.y)*7.,0.,.80));}
  float lam=clamp(dot(n,L),0.,1.);vec3 col=vec3(.13,.18,.27)*(.45+1.3*smoothstep(0.,.42,h))+vec3(1.25,.98,.76)*lam*sh*.92;
  float g=exp(-dot(q.xz-vec2(.75,1.0),q.xz-vec2(.75,1.0))*7.);col+=vec3(.6,.7,1.)*storm.w*g;c=mix(c,col,a);}
 c=mix(c,vec3(.16,.27,.46),smoothstep(-.42,-.02,yb)*.50);
 return c;}
void main(){vec3 d=normalize(rays*vec3(uv*2.-1.,1.));if(storm.x>1.5){o=vec4(above(d),4000.);return;}
 float s=dot(d,sun);vec3 c=skyc(d);if(envK>0.)c+=sunCol*(.55*pow(max(s,0.),2600.)+.16*pow(max(s,0.),260.));
 c+=sunCol*smoothstep(mix(.99985,.99972,envK),.99995,s)*5.;
 if(storm.x>0.)c=mix(c,ground(d,c),storm.x*smoothstep(-.02,.0,d.y));o=vec4(c,4000.);}
