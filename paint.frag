#version 330
in vec3 P,N,local,extent;
in mat3 rot;
in vec4 col;
uniform vec3 eye,lp[4],lc[4];
uniform float ambient,plane,film;
uniform vec4 haze;
uniform vec3 tint;
uniform mat4 lv;
uniform sampler2DShadow sm;
out vec4 frag;
uniform float clock,dawn;
uniform sampler2D waterImage;
uniform vec2 viewport;
uniform vec4 boat;
uniform vec3 coast[12];
uniform int mirrorPass;
uniform vec3 spots[5];
float hash(vec2 p){return fract(sin(dot(p,vec2(74.23,17.88)))*14231.1);}
void main(){
 if(mirrorPass==1 && P.y< plane+.013)discard;
 if(col.a < -90.){
  vec3 dir=normalize(P-eye);
  float h=clamp(dir.y*1.5+.08,0.,1.);
  vec3 top=mix(vec3(.014,.018,.085),vec3(.134,.396,.769),dawn);
  vec3 horizon=mix(vec3(.098,.169,.37),vec3(2.,.775,.352),dawn);
  vec3 sky=mix(horizon,top,sqrt(h));
  vec2 coord=vec2(dir.x/(.21+abs(dir.z)),dir.y);
  vec2 tile=floor(coord*vec2(220.,230.));
  float cloud=hash(floor(tile*vec2(.043,.256)));
  sky+=vec3(.16,.091,.052)*max(0.,cloud-.65)*(.4+dawn*2.);
  sky+=step(.998,hash(tile))*(1.-dawn)*.72;
  vec2 sun=coord-vec2(-.43,.298);
  sky+=vec3(1.,.71,.39)*(.14*exp(-length(sun)*7.)+.8*step(length(floor(sun*136.)/136.),.036));
  if(haze.w>0.)sky=mix(sky,haze.rgb,.86);frag=vec4(sky,50);return;
 }
 if(col.a < -70.){
  vec2 p=P.xz;
  float w=clock;
  vec2 a=p*vec2(1.4,3.4);
  float s1=sin(a.y*1.8+sin(a.x+1.21*w)+1.91*w);
  float s2=sin(a.x*2.+a.y*3.52-2.6*w+.7*sin(a.x*3.+a.y));
  float s3=sin(a.y*7.8+sin(a.x*4.+w)*1.14+a.x*2.+w*4.);
  float s4=sin(2.34*a.x-a.y*2.98+1.76*w);
  float ripple=.46*s1+.29*s2+.17*s3+.21*s4;
  float slope=clamp((eye.y-P.y)/length(eye-P),0.,1.);
  vec2 uv=gl_FragCoord.xy/viewport+vec2(.008*(s2+s4),.044*ripple);
  vec3 reflected=texture(waterImage,uv).rgb;
  vec3 sea=mix(vec3(.008,.041,.083),vec3(.021,.164,.207),dawn)*(1.+ripple*.49);
  sea+=min(vec3(2.),reflected)*(.16+.51*pow(1.-slope,2.))*(1.+ripple*.47);
  float crest=smoothstep(.77,1.09,ripple);
  sea+=crest*mix(vec3(.13,.29,.45),vec3(.98,.75,.59),dawn);
  vec2 q=p-boat.xy;
  q=mat2(cos(boat.z),sin(boat.z),-sin(boat.z),cos(boat.z))*q;
  float side=abs(q.y);
  float foam=0.;
  if(abs(q.x)<12.){
   float hull=length(vec2(max(0.,abs(q.x)-1.49)*.52,q.y));
   sea*=.28+.72*smoothstep(.88,1.65,hull);
   float bow=1.-smoothstep(.01,.24,abs(side-(3.54-q.x)*.79+.144*ripple));
   foam=boat.w*(bow*smoothstep(1.3,2.73,q.x)*step(q.x,3.69)+
    (1.-smoothstep(.08,.58,abs(side-(1.17-.259*q.x)+.23*ripple)))*smoothstep(-11.,-.5,q.x)*step(q.x,.5)+
    (1.-smoothstep(.14,1.34,side))*smoothstep(-8.,-2.6,q.x)*step(q.x,-2.72));
  }
  for(int i=0;i<12;i++){
   float d=length(p-coast[i].xy)-coast[i].z;
   foam=max(foam,(1.-smoothstep(.04,.49,abs(d+.25*ripple)))*.92);
  }
  sea+=foam*vec3(.39,.61,.74)*smoothstep(-.42,.39,s3*.36+ripple+.15);
  frag=vec4(sea,1./gl_FragCoord.w);return;
 }
 float r=min(.013,min(extent.x,min(extent.y,extent.z))*.23);
 vec3 q=max(extent-r,.0);
 vec3 n=rot*normalize(local-clamp(local,-q,q));
 if(extent.x<0.)n=normalize(N);
 if(film>0.)n=normalize(n);
 vec3 v=normalize(eye-P),s=normalize(vec3(-4,6,5));
 vec3 p=(lv*vec4(P+N*.005,1)).xyz*.5+.5;p.z-=.00032;
 float sh=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)sh+=texture(sm,p+vec3(i,j,0)*.00145);
 if(any(greaterThan(abs(p.xy-.5),vec2(.495))))sh=4.;float key=sh/9.*max(0.,dot(n,s));
 vec3 L=ambient*(vec3(.31,.35,.53)*(.88+.35*n.y)+vec3(1.20,.82,.59)*key+vec3(.39,.82,1.65)*max(0.,dot(n,normalize(vec3(.55,.45,-1.)))));
 float rim=pow(1.-max(0.,dot(n,v)),4.)*max(0.,dot(n,vec3(.6,.4,-.7)));
 vec3 spec=vec3(.08,.19,.38)*rim*ambient;
 for(int i=0;i<4;i++){
 vec3 u=lp[i]-P;
 float f=dot(u,u);u=normalize(u);
 vec3 B=lc[i]/(.075+f);
 L+=B*max(dot(u,n),0.);
 spec+=B*.07*pow(max(dot(n,normalize(v+u)),0.),32.);
 }
 // Low-contrast, object-anchored pixel variation.
 vec3 cell=floor((local+extent)*19.);
 float grain=fract(sin(dot(cell,vec3(5.89,7.38,13.05)))*893.333);
 if(extent.x>.13 && extent.y>.08 && col.a==0.)L*=.954+.089*grain;
 if(abs(P.y)<.003){
  vec2 board=floor(P.xz*vec2(5.,72.));
  L*=.891+.173*fract(sin(dot(board,vec2(12.76,7.31)))*1374.);
 }
 if(abs(P.y)<.012)for(int i=0;i<5;i++){vec2 dif=(P.xz-spots[i].xy)*vec2(1.,1.48)/max(.005,spots[i].z);L*=1.-.83*exp(-dot(dif,dif));}
 // The .001 skin material skips the terrain grain used by rock meshes.
 if(extent.x<0. && abs(col.a-.001)>.0001){
   vec3 ci=floor(P*vec3(16.,28.,16.));
   L*=.917+.147*hash(ci.xz+ci.y);
   L*=.59+.41*smoothstep(-1.82,-1.25,P.y);
 }
 if(haze.w>0.)spec*=.37;
 if(film>0.){
   float patch=.5+.5*sin(P.x*2.1+P.z*1.7+sin(P.z*2.9+P.y*.65)+P.y*.71);
   float back=max(0.,dot(n,normalize(vec3(-.64,.58,-.54))));
   L*=vec3(.83,.89,.94);
   L+=vec3(1.18,.71,.34)*back*(.29+.71*patch);
   if(P.y<.05)L*=.61+.6*patch;
 }
 vec3 color=tint*col.rgb*(L+max(col.a,0.))+spec;
 if(abs(col.a+11.)<.01 || abs(col.a+12.)<.01){
   vec2 st=abs(col.a+11.)<.01 ? local.xz : vec2(local.y,local.x+local.z);
   st.y+=.016*sin(st.x*4.+st.y*13.)+.008*sin(st.x*9.);
   float grainBand=hash(floor(st*vec2(2.,63.)));
   float pores=hash(floor(st*vec2(29.,128.)));
   color*=.64+.53*grainBand+.21*pores;
 } else if(abs(col.a+13.)<.01){
   float threads=sin((local.x+.006*sin(local.y*22.))*217.);
   color*=.94+.076*threads;
   color+=vec3(.052,.027,.016)*pow(1.-abs(dot(n,v)),3.);
 } else if(abs(col.a+14.)<.01){
   color=color/(1.+color*.73);
   color*=vec3(.72,.81,.64)*(.77+.42*grain);
   color+=vec3(.068,.055,.012)*max(0.,-n.y)*max(0.,dot(v,vec3(.5,-.6,.58)));
 } else if(col.a<0.)color=col.rgb*(-col.a);
 float z=1./gl_FragCoord.w;
 if(haze.w>0.){
  if(mirrorPass==0 && abs(P.y-plane)<.003 && n.y>.9){
   float grainWet=hash(floor(P.xz*vec2(31.,134.)));
   vec2 uv=gl_FragCoord.xy/viewport;
   vec3 wet=texture(waterImage,uv+vec2(.003,.016)*(grainWet-.5)).rgb;
   color=mix(color,wet,.12+.29*pow(1.-abs(v.y),2.)+.12*grainWet);
  }
  color=mix(color,haze.rgb,1.-exp(-haze.w*max(0.,z-6.6)));
  frag=vec4(color,z);return;
 }
 frag=vec4(mix(color,vec3(.035,.072,.155),smoothstep(7.,37.,z)*.54),z);
}
