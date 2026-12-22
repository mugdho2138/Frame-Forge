in vec3 P,N,C,L,L0N;in vec4 M;out vec4 frag;
uniform sampler2DShadow sm,sm2;uniform sampler2D atl;uniform mat4 lv2;uniform float shadowR2,unit,spotK,night,fade,lampS;uniform vec3 spotC;uniform vec2 spotR,morph;uniform int nL;uniform sampler3D nz;
uniform mat4 lv;uniform float shadowR,pass,shell,fogK,aur,ambK;uniform vec4 lampP[LAMPS];uniform vec3 lampC[LAMPS];
uniform vec3 tint;
const vec2 pd[8]=vec2[](vec2(-.33,-.72),vec2(.62,-.52),vec2(.94,.22),vec2(.28,.38),vec2(-.24,.90),vec2(-.72,.30),vec2(-.9,-.38),vec2(.08,-.2));
float shad(vec3 n){
 vec3 q=(lv*vec4(P+n*.012*max(1.,shadowR*.12),1.)).xyz*.5+.5;
 if(any(greaterThan(abs(q-.5),vec3(.497)))){
  if(shadowR2<=0.)return 1.;
  q=(lv2*vec4(P+n*.0016*shadowR2,1.)).xyz*.5+.5;if(any(greaterThan(abs(q-.5),vec3(.497))))return 1.;
  float s2=0.;for(int i=0;i<4;i++)s2+=texture(sm2,vec3(q.xy+pd[i*2]*.0008,q.z-.0005));return s2*.25;}
 float a=h1(gl_FragCoord.xy)*6.283;mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
 float s=0.,k=mix(.0007,.0013,clamp(4./shadowR,0.,1.));
 for(int i=0;i<TAPS;i++)s+=texture(sm,vec3(q.xy+r*pd[i]*k,q.z-.00006-.00002*shadowR*.1));
 return s/float(TAPS);}
vec3 env(vec3 d,float r){vec3 c=mix(skyc(vec3(d.x,abs(d.y),d.z)),vec3(.20,.25,.13),smoothstep(.12,-.45,d.y));
 if(envK>0.)c=mix(c,mix(skyc(vec3(d.x,abs(d.y),d.z)),ambD*.7,smoothstep(.12,-.45,d.y)),envK);
 return mix(c,mix(vec3(.36,.45,.55),ambS,envK),r*.55);}
#if KIND==19||KIND==23
// A furnished room behind every window, traced per pixel. Returns linear light.
vec3 room(vec3 e,vec2 f,vec2 id,float w,float ht,float dp,float seed,float lit){
 vec3 r=e;vec3 q=vec3(f,0.);vec3 t=vec3(r.x>0.?(w-q.x)/r.x:-q.x/min(r.x,-1e-4),r.y>0.?(ht-q.y)/r.y:-q.y/min(r.y,-1e-4),dp/max(r.z,1e-4));
 float k=min(t.x,min(t.y,t.z));vec3 h=q+r*k;float a=h1(id+seed),b=h1(id*1.7+seed+4.);
 vec3 wall=mix(vec3(.42,.36,.27),vec3(.26,.30,.31),step(.55,b));vec3 c;
 if(k==t.y){c=r.y>0.?vec3(.55):mix(vec3(.10,.07,.05),vec3(.07,.09,.11),b);if(r.y>0.){vec2 g=fract(h.xz/vec2(1.5,1.8));float tube=step(.22,g.x)*step(g.x,.78)*step(.35,g.y)*step(g.y,.65);c+=lit*tube*vec3(1.25,1.18,.98);}}
 else{c=wall*(k==t.z?1.:.75);float y=h.y,x=k==t.z?h.x:h.z;
  float cab=h1(vec2(floor(x/.9),seed+id.y+id.x*3.));if(y<.75+cab*.9)c=mix(vec3(.10,.09,.08),vec3(.23,.20,.15),cab)*(.6+.4*step(.08,fract(x/.45)));}
 // desk line and a seated shape at mid depth
 float zt=dp*.45/max(r.z,1e-4);if(zt<k){vec3 d=q+r*zt;float ds=step(d.y,.78)*step(.45,h1(vec2(floor(d.x/1.7),id.y+seed)));vec2 pc=vec2(mod(d.x,1.7)-.85,d.y);float pr=step(.62,h1(vec2(floor(d.x/1.7),id.y*2.+seed)));
  float body=pr*max(step(length((pc-vec2(0.,1.22))/vec2(.13,.15)),1.),step(abs(pc.x),.22)*step(abs(pc.y-.9),.2));if(ds>.5||body>.5)c=mix(vec3(.09,.075,.06),vec3(.20,.16,.13),body);}
 float fall=exp(-h.z*.10);
 return c*(lit*vec3(1.15,1.06,.86)*(.45+.55*fall)+ambS*ambK*.55*exp(-h.z*.55));}
#endif
void main(){
 float kind=M.y,rough=M.x;vec3 n=normalize(N),v=normalize(eye-P),alb=max(C,0.)*tint;float metal=0.,trans=0.,wrap=0.,F0=.04,cav=1.,emis=0.,spk=1.,sheen=0.,cvo=1.;vec3 glow=vec3(0.),N0=normalize(L0N);
 float z=1./gl_FragCoord.w;
 const int K=KIND; // one compiled program per material: no masked-out branches
 if(!gl_FrontFacing&&(K==1||K==6||K==16||K==34))n=-n;
#ifdef FUR
 vec3 fq=vec3(L.x,L.y*.89+L.z*.45,(L.z*.89-L.y*.45)*.55);vec4 t0=texture(nz,fq*13.5);float str=t0.b,cl=t0.g;
 if(shell>.001&&str<sqrt(shell*sqrt(shell))*.85+.05)discard;
 alb*=.62+.55*shell*(.6+.4*step(.01,shell));alb*=.80+.40*str;alb*=.86+.26*cl;
 rough=.62;wrap=.28;cav=.45+.6*shell;
#endif
 if(K==1){trans=.75;wrap=.2;alb*=.78+.5*vn(P.xz*.6);}
 else if(K==2){ // latex: thin, glossy, light passes through
  trans=.95;F0=.05;rough=.13;}
 else if(K==3){rough=.05;F0=.08;alb*=.35+.5*vn(P.xy*1.3);}
 else if(K==4){ // lawn and field ground
  float a=fbm(P.xz*.13),b=fbm(P.xz*1.9),f=vn(P.xz*31.);
  alb=mix(vec3(.062,.115,.021),vec3(.165,.185,.045),a*.9+b*.35-.25);
  alb*=.62+.5*b+.3*f;float far=smoothstep(40.,260.,z);
  alb=mix(alb,alb*vec3(1.05,1.02,.9)*(.75+.6*fbm(P.xz*.02)),far);rough=.95;F0=.015;
  float fp=smoothstep(120.,320.,length(P.xz-vec2(0.,40.)));
  if(fp>0.){ // farmland patchwork with hedgerows and tracks
   vec2 u=mat2(.94,.34,-.34,.94)*P.xz;u.x+=14.*sin(u.y*.006);vec2 cs=vec2(260.+60.*vn(P.xz*.0009),170.);float rw=floor(u.y/cs.y);u.x+=h1(vec2(rw,4.))*140.;vec2 id=vec2(floor(u.x/cs.x),rw),fr=fract(vec2(u.x,u.y)/cs)*cs;
   float q=h1(id+3.);vec3 c1=q<.18?vec3(.205,.185,.075):q<.5?vec3(.095,.145,.036):q<.8?vec3(.070,.118,.028):q<.92?vec3(.135,.155,.048):vec3(.120,.098,.055);
   c1*=.82+.3*fbm(P.xz*.03)+.10*sin((q>.5?u.x:u.y)*1.1)*smoothstep(900.,250.,z);
   float ed=min(min(fr.x,cs.x-fr.x),min(fr.y,cs.y-fr.y));float wd=smoothstep(.62,.72,fbm(P.xz*.0042+9.));c1=mix(c1,vec3(.026,.052,.014)*(.6+.8*vn(P.xz*.16)),wd);float hg=smoothstep(4.5,2.,ed+3.*vn(P.xz*.12)-1.2)*step(.35,vn(P.xz*.021+id));c1=mix(c1,vec3(.022,.045,.012),hg);
   alb=mix(alb,c1,fp);}
  if(aur>.5)alb=mix(alb,alb*.6,.3);}
 else if(K==5){ // painted timber
  vec2 q=abs(n.y)>.6?P.xz:vec2(P.x+P.z,P.y);float g=vn(q*vec2(3.,190.)),k=vn(q*vec2(1.2,26.));
  alb*=.93+.07*g+.06*k;n=normalize(n+vec3(0.,(g-.5)*.05,0.));rough=.45;}
 else if(K==7){metal=1.;F0=.8;}
 else if(K==8){ // stone
  float a=fbm(P.xz*7.),b=vn(P.xz*90.+P.y*40.);alb*=.68+.45*a+.18*b;n=normalize(n+vec3(a-.4,0.,vn(P.zx*24.)-.5)*.13);rough=.9;}
 else if(K==9){ // shingles, L.x across, L.z along slope
  float row=floor(L.z/.15);float x=L.x/.30+mod(row,2.)*.5+h1(vec2(row,3.))*.2;float id=h1(vec2(floor(x),row));
  float e=fract(L.z/.15),gx=fract(x);alb*=.62+.6*id;alb*=.45+.55*smoothstep(0.,.14,e);alb*=.6+.4*smoothstep(0.,.05,min(gx,1.-gx));
  alb*=.82+.3*vn(L.xz*140.);rough=.95;}
 else if(K==10){rough=.06;F0=.045;}
 else if(K==11){emis=M.z;wrap=.22;rough=.58;float g=vn(L.xy*180.+L.z*90.);alb*=.95+.07*g;}
 else if(K==12){ // raw boards
  vec2 q=L.xz;float id=h1(vec2(floor(q.y/.14),1.));float e=fract(q.y/.14);float g=vn(vec2(q.x*2.+id*30.,q.y*170.));
  alb*=.62+.35*id+.28*g;alb*=.3+.7*smoothstep(0.,.05,min(e,1.-e));rough=.5;}
 else if(K==13){emis=M.z;}
 else if(K==14){ // bark
  float g=vn(vec2(atan(L.z,L.x)*7.,L.y*3.5)),k=vn(vec2(atan(L.z,L.x)*22.,L.y*9.));alb*=.45+.6*g+.35*k;n=normalize(n+(g-.5)*.5*vec3(n.z,0.,-n.x));rough=.95;}
 else if(K==15){ // clapboard: L.y vertical
  float e=fract(P.y/.115);n=normalize(n+vec3(0.,-.10,0.));alb*=.52+.48*smoothstep(0.,.1,e);alb*=.94+.09*vn(vec2((P.x+P.z)*2.,P.y*160.));rough=.55;}
 else if(K==17){rough=.22;F0=.045;
  if(M.w>.5&&M.w<1.5){ // cheat line, resolved per pixel
   float ln=.20+.05*max(0.,-L.z)+clamp(-L.z-3.2,0.,3.)*.10,e=fwidth(L.y)*.8+.002;
   vec3 red=vec3(.45,.018,.014),navy=vec3(.012,.028,.09);
   alb=mix(alb,red,smoothstep(ln+.10+e,ln+.10-e,L.y));alb=mix(alb,C,smoothstep(ln-.035+e,ln-.035-e,L.y));alb=mix(alb,navy,smoothstep(ln-.07+e,ln-.07-e,L.y));
   float seam=min(abs(L.z-1.32),min(abs(L.z+1.12),abs(L.z+2.9)));alb*=.72+.28*smoothstep(.003,.009+e,seam);
  }}
#if KIND==18
 {vec3 t=texture(atl,C.rg).rgb;alb=t*t*C.b*tint;emis=0.;rough=M.x;if(M.z>0.){glow=t*t*M.z;}}
#elif KIND==19
 // Building face. L: local metres. M.z: seed, M.w: style.
 {float st=M.w,sd=M.z;bool sx=abs(N0.x)>.6;vec3 al=C;float seedf=sd+(sx?7.:0.)+(dot(N0,vec3(1.,0.,1.))>0.?3.:0.);
 if(abs(N0.y)>.6){float g=vn(P.xz*3.);alb=mix(vec3(.10,.095,.09),C,.25)*(.7+.5*g);rough=.95;}
 else{
  vec2 cell=st<.5?vec2(1.9,3.5):st<1.5?vec2(1.5,3.7):st<2.5?vec2(3.0,3.6):st<3.5?vec2(1.5,4.0):vec2(2.3,3.3);
  vec4 wn=st<.5?vec4(.24,.76,.26,.80):st<1.5?vec4(.07,.93,.30,.96):st<2.5?vec4(.06,.94,.36,.90):st<3.5?vec4(.018,.982,.2375,.7125):vec4(.20,.80,.24,.78);
  float u=(sx?L.z:L.x)+cell.x*40.,y=L.y;vec2 q=vec2(u,y)/cell,id=floor(q),f=fract(q);
  vec2 fw=max(fwidth(q),1e-4);vec2 a=smoothstep(wn.xz-fw*.6,wn.xz+fw*.6,f)*(1.-smoothstep(wn.yw-fw*.6,wn.yw+fw*.6,f));
  float cov=(wn.y-wn.x)*(wn.w-wn.z);float far=smoothstep(.30,.85,max(fw.x,fw.y));float win=mix(a.x*a.y,cov,far);
  float grid=st<.5||st>3.5?1.:0.;
  // wall: brick or panel joints, weathering under sills
  vec3 w=C;float near=1.-smoothstep(.02,.10,fw.y*cell.y);
  if(grid>.5){vec2 bq=vec2(u/.22,y/.075);bq.x+=mod(floor(bq.y),2.)*.5;vec2 bf=fract(bq);float mortar=step(.07,bf.x)*step(.14,bf.y);w*=mix(1.,(.78+.30*h1(floor(bq)))*mix(.72,1.,mortar),near);}
  else if(st>2.5){float pj=min(abs(fract(u/3.)-.5),1.);w*=.97+.05*(1.-smoothstep(.003,.010,fw.y*cell.y))*(vn(vec2(u*.7,y*40.))-.5);w*=1.-.35*near*smoothstep(.006,.0,abs(fract(u/3.)-.5)*3.);metal=.55;F0=.6;rough=.36;}
  w*=.86+.22*fbm(vec2(u*.35,y*.06)+sd);
  float lit=step(h1(id+seedf),night)*(.65+.6*h1(id*3.+seedf));float litA=mix(lit,night*.95,far);
  vec3 T=sx?vec3(0.,0.,1.):vec3(1.,0.,0.);vec3 rd=-v;vec3 e=vec3(dot(rd,T),rd.y,-dot(rd,n));
  float sg=1.;vec3 rm=vec3(.0);
  if(win>.01){float bay=st>2.5&&st<3.5?4.:1.;vec2 rid=vec2(floor(id.x/bay),id.y);float lr=st>2.5&&st<3.5?step(h1(rid+seedf),night)*(.8+.4*h1(rid*3.+seedf)):lit;if(far<1.)rm=room(e,vec2((id.x-rid.x*bay+f.x)*cell.x,f.y*cell.y),rid,cell.x*bay,cell.y,st>2.5&&st<3.5?9.:5.,seedf,lr);
   rm=mix(rm,vec3(.42,.36,.25)*night*.9+ambS*ambK*.10,far);
   float bl=h1(id*2.3+seedf);if(grid>.5&&bl>.55&&far<1.){float cd=wn.w-(wn.w-wn.z)*(bl-.5)*1.3;rm=mix(rm,vec3(.42,.37,.28)*(ambS*ambK*.5+lit*vec3(.55,.45,.28)),step(cd,f.y));}}
  float Fw=.06+.94*pow(1.-max(dot(n,v),0.),5.);vec3 wob=n+.012*vec3(vn(id*1.3+sd)-.5,vn(id*2.1+sd)-.5,0.);
  vec3 rfl=env(reflect(-v,normalize(wob)),.02)*ambK;float sg2=pow(max(dot(reflect(-v,n),sun),0.),260.);
  glow=win*(rm*(1.-Fw)+rfl*Fw*1.6+sunCol*sg2*3.*Fw*(1.-far));
  alb=w*(1.-win);F0*=1.-win;spk=1.-win;
  float fr=near*(1.-win)*smoothstep(0.,.05,f.y-wn.z+.07)*(1.-smoothstep(0.,.05,f.y-wn.z+.02))*grid;alb*=1.+.35*fr;
  if(y<4.6&&st<2.5){ // shopfront: lit glass, dark kick plate, awning shadow line
   vec2 s=vec2(u/4.6,y/4.6);vec2 si=vec2(floor(s.x),9.);vec2 sf=vec2(fract(s.x),s.y);float gl=step(.05,sf.x)*step(sf.x,.95)*step(.13,sf.y)*step(sf.y,.72);
   float ls=.35+.65*night;vec3 rr=room(e,vec2(sf.x*4.6,y),si,4.6,4.2,6.,sd+si.x,ls*step(.2,h1(si+sd)));alb=mix(vec3(.05,.045,.04)+.10*h1(si+sd+2.),alb*0.,gl);
   glow=gl*(rr*(1.-Fw)+rfl*Fw*1.3);if(sf.y>.74&&sf.y<.96){float hsh=h1(si+sd+1.);alb=hsh<.3?vec3(.22,.03,.02):hsh<.55?vec3(.03,.10,.06):hsh<.8?vec3(.03,.05,.14):vec3(.30,.22,.08);alb*=.8+.2*step(.05,fract(sf.x*11.));}
   metal=0.;}
 }}
#elif KIND==20
 {float id=h1(vec2(floor(L.x/.31),3.));float g=vn(vec2(L.x*46.+3.*vn(L.zx*vec2(2.,9.)),L.z*2.2+id*9.)),k=vn(vec2(L.x*260.,L.z*7.+id*30.));alb*=.62+.45*g+.22*k+.14*id;alb*=1.-.55*smoothstep(.0012,.0,abs(fract(L.x/.31)-.5)*.31)*0.;rough=.30+.16*k;F0=.045;n=normalize(n+vec3((k-.5)*.03,0.,0.));}
#elif KIND==22
 {vec2 w=vec2(L.x+L.z*.93,L.y*.98+L.x*.21)*760.;float fz=1.-smoothstep(.25,.9,fwidth(w.x));float wv=(.5+.5*sin(w.x))*(.5+.5*sin(w.y));alb*=1.+(wv-.25)*.24*fz+.10*(vn(vec2(L.x+L.z,L.y)*620.)-.5);alb*=.90+.20*fbm(L.xy*14.+L.z*9.);float fo=vn(vec2(L.x*17.+L.y*5.,L.y*11.))-.5;n=normalize(n+vec3(fo*.16,fo*.10,0.));rough=.92;F0=.03;wrap=.22;sheen=.35;}
#elif KIND==23
 // City ground growing out of the desk: morph.x is the radius reached by the wave.
 {vec2 g=P.xz;float r=length(g)+7.*(vn(g*.05)-.5);float cv=1.-smoothstep(-morph.y,0.,r-morph.x);if(cv<=.001)discard;
  // blocks: avenues every 180 m along x, streets every 80 m along z
  vec2 b=vec2(g.x+40.+90.,g.y-46.+40.);vec2 c0=vec2(180.,80.);vec2 bc=mod(b,c0)-c0*.5;float av=abs(bc.x),sr=abs(bc.y);
  float road=max(1.-smoothstep(10.45,10.5,av),1.-smoothstep(5.95,6.,sr));float curb=max(1.-smoothstep(10.62,10.67,av),1.-smoothstep(6.12,6.17,sr))-road;
  float f1=fbm(g*.6),f2=vn(g*38.),f3=vn(g*9.);
  vec3 asph=vec3(.050,.050,.053)*(.72+.35*f1+.30*f2*exp(-z*.03));float seam=vn(vec2(g.x*.4,g.y*.4));asph*=1.-.4*smoothstep(.012,.0,abs(seam-.5))*exp(-z*.02);
  float inX=step(av,10.5)*step(6.2,sr),inZ=step(sr,6.)*step(10.7,av);float mk=0.;float ae=fwidth(g.x)+.004,az=fwidth(g.y)+.004;
  mk=max(mk,inX*step(.0,sr-9.2)*(1.-smoothstep(.06,.06+ae,abs(mod(av+1.75,3.5)-1.75)))*step(.0,av-1.)*step(av,8.5)*step(fract(g.y/9.),.36));
  mk=max(mk,inZ*(1.-smoothstep(.06,.06+az,sr))*0.);
  float cwA=step(7.4,sr)*step(sr,10.4)*step(av,10.2);mk=max(mk,cwA*max(1.-smoothstep(.14,.14+az,abs(sr-7.5)),1.-smoothstep(.14,.14+az,abs(sr-10.3))));
  float cwS=step(12.0,av)*step(av,15.)*step(sr,5.8);mk=max(mk,cwS*max(1.-smoothstep(.14,.14+ae,abs(av-12.1)),1.-smoothstep(.14,.14+ae,abs(av-14.9))));
  mk*=.55+.45*step(.35,f3*.6+f2*.5);mk*=1.-.85*smoothstep(.10,.45,max(fwidth(g.x),fwidth(g.y)));asph=mix(asph,vec3(.42,.41,.38),mk);
  asph*=1.-.35*smoothstep(.9,.0,abs(mod(av+.0,3.5)-1.75))*inX*.5; // oil line down each lane
  vec2 sl=g/1.5;vec2 sfq=fract(sl);float jt=min(min(sfq.x,1.-sfq.x),min(sfq.y,1.-sfq.y))*1.5;vec3 walk=vec3(.225,.215,.195)*(.80+.18*h1(floor(sl))+.16*f1+.12*f2*exp(-z*.05));walk*=mix(1.,.55+.45*smoothstep(.0,.022+fwidth(sl.x)*1.2,jt),1.-smoothstep(.1,.5,fwidth(sl.x)));
  walk*=1.-.45*smoothstep(.80,.86,vn(g*5.3))*exp(-z*.05);
  alb=mix(walk,asph,road);alb=mix(alb,vec3(.30,.29,.27)*(.8+.3*f2),curb);rough=mix(.85,.62,road);F0=.03;
  n=normalize(n+vec3(f2-.5,0.,vn(g.yx*41.)-.5)*.10*exp(-z*.08));cvo=cv;}
#elif KIND==24
 {float ft=1.-smoothstep(.06,.26,fwidth(L.y*340.)*.5);float br=mix(.5,vn(vec2(L.x*3.+L.z*3.,L.y*340.)),ft);alb*=.90+.16*br;alb*=.92+.12*fbm(L.xy*1.3+L.z);metal=1.;F0=.6;rough=max(rough,.24)+.10*br;}
#elif KIND==25
 {float a=vn(L.xz*210.),b=vn(L.xz*17.);alb*=.70+.45*a+.18*b;vec2 t=fract(L.xz/.5);rough=1.;F0=.02;n=normalize(n+vec3(a-.5,0.,vn(L.zx*190.)-.5)*.35);sheen=.2;}
#elif KIND==26
 {float a=vn(L.xy*95.+L.z*60.),b=fbm(L.xy*11.+L.z*7.);alb*=.95+.05*a+.09*(b-.45);alb.r*=1.+.10*smoothstep(.45,.75,b);rough=.52+.1*a;F0=.032;wrap=.34;trans=0.;sheen=.10;}
#elif KIND==27
 {vec2 t=L.xz/.61;vec2 f=fract(t);vec2 fw=fwidth(t);float gr=max(1.-smoothstep(.02,.02+fw.x*1.3,min(f.x,1.-f.x)),1.-smoothstep(.02,.02+fw.y*1.3,min(f.y,1.-f.y)));float sp=step(.72,vn(L.xz*160.));alb*=1.-.28*sp*(1.-smoothstep(.1,.5,fw.x*8.));alb=mix(alb,vec3(.55),gr*.8);alb*=1.-.25*gr;rough=.95;F0=.02;}
#elif KIND==28
 {vec3 q=L;float a=fbm(q.xy*1.1+q.z*1.7),b=vn(q.xy*31.+q.zx*27.),h=smoothstep(.86,.93,vn(q.xy*41.+q.zz*37.));alb*=.72+.40*a+.14*b;alb*=1.-.30*h;alb*=1.-.22*smoothstep(.55,.8,vn(vec2(q.x*1.7+q.z*1.7,q.y*.22)));rough=.9;F0=.03;n=normalize(n+(b-.5)*.10);}
#elif KIND==29
 // Mill-scale steel: dark oxide, rust bloom, grinder marks where aux is raised.
 {vec3 q=L;float a=fbm(q.xy*3.1+q.z*2.3),b=vn(q.xy*44.+q.z*39.),g=vn(vec2(q.x*8.+q.z*8.,q.y*260.));float rs=smoothstep(.50,.78,a+.22*b);alb*=.75+.5*a;alb=mix(alb,vec3(.155,.058,.024)*(.6+.8*b),rs*.62*(1.-M.w));alb=mix(alb,vec3(.40,.40,.41)*(.7+.5*g),M.w);metal=.55+.4*M.w;F0=.35;rough=mix(.50+.25*rs,.26,M.w);n=normalize(n+(b-.5)*.09);}
#elif KIND==30
 {vec2 q=L.xy*3.+L.z*2.;float a=fbm(q*2.),b=vn(vec2(L.x*7.+a*3.,L.y*70.+a*9.));alb*=.72+.30*b+.25*a;float kn=smoothstep(.10,.0,abs(vn(L.xy*2.3+L.z)-.62));alb*=1.-.4*kn;rough=.85;F0=.03;}
#elif KIND==32
 // Voxel world: one metre blocks, sixteen painted cells a side. aux picks the pattern, extra is light strength.
 {vec3 a=abs(N0);bool top=a.y>.6;vec2 u=top?L.xz:a.x>.6?L.zy:L.xy;vec2 p=floor(u*16.+.002),q=mod(p,16.),b=floor(u+.0001);float sl=floor(dot(L-N0*.04,vec3(1.,3.,7.)*step(.6,a)))*13.;
  float fz=1.-smoothstep(.45,1.4,max(fwidth(u.x),fwidth(u.y))*16.),r=mix(.5,h1(p+sl),fz),bt=h1(b+sl+5.),t=1.;int k=int(M.w+.5);rough=.85;F0=.03;
  if(k==0)t=.80+.36*r;
  else if(k==1){float w=floor(q.y/4.);t=(.74+.34*h1(vec2(w+b.y*4.,b.x+sl)))*(.86+.24*mix(.5,h1(vec2(floor(p.x/3.),p.y+sl)),fz));float sm_=step(mod(q.y,4.),.5);t*=1.-.50*sm_*fz-.12*sm_*(1.-fz);t*=1.-.35*fz*step(mod(q.x+w*7.,16.),.5);rough=.42+.2*r;F0=.045;}
  else if(k==2){t=.70+.44*r+.16*(vn(p*.21)-.5);alb*=mix(vec3(1.),vec3(1.25,1.12,.7),step(.86,r)*fz);}
  else if(k==3){float e=12.-floor(4.*h1(vec2(p.x,sl)));if(top||q.y>e)t=.72+.42*r;else{alb=vec3(.115,.066,.036);t=.75+.45*r;}}
  else if(k==4){if(r<.20&&fz>.3)discard;t=.55+.72*r;trans=.55;wrap=.35;}
  else if(k==5){t=.62+.55*mix(.5,h1(vec2(p.x,floor(p.y/5.+h1(vec2(p.x,3.))*4.))),fz);t*=1.-.35*fz*step(.9,h1(vec2(p.x+2.,floor(p.y/3.))));}
  else if(k==6){float w=floor(q.y/8.);vec2 c=vec2(mod(q.x+w*4.,8.),mod(q.y,8.));t=(.80+.26*h1(vec2(floor((p.x+w*4.)/8.),floor(p.y/8.))+sl))*(.88+.22*r);t*=1.-.42*fz*max(step(c.x,.5),step(c.y,.5));t*=1.+.22*fz*max(step(6.5,c.y),0.);if(h1(floor(p/3.)+sl+9.)<.13)alb=mix(alb,vec3(.075,.12,.045),.7*fz);}
  else if(k==7){float l=max(step(mod(q.x,8.),.5),step(mod(q.y,5.),.5));alb=mix(alb,vec3(.055,.028,.014),l);glow=C*M.z*(1.-l)*(.80+.22*r)*(.55+.45*bt);}
  else if(k==8){float c=mod(q.x,4.);t=(.80+.3*r)*(c<.5?.45:c<1.5?1.45:1.);t*=1.-.40*fz*step(mod(q.y,8.),.5);rough=.38;F0=.06;}
  else if(k==9){glow=C*M.z*(.72+.34*r);t=.2;}
  else if(k==10||k==13){ // window block; 13 is a ribbon-window curtain wall
   bool fr=k==10?(q.x<2.||q.x>13.||q.y<1.||q.y>14.||q.y==8.):(q.y<7.||q.x<.5);float ln=step(h1(b+sl*.37+3.),night);
   if(fr){t=.86+.2*r;if(k==13){t*=q.y>5.5&&q.y<7.?.6:1.;metal=.35;F0=.4;rough=.35;}}
   else{vec3 rl=env(reflect(-v,n),.03)*ambK;float dg=step(mod(q.x+q.y+floor(bt*9.),11.),1.5);float cu=k==10?step(q.y,14.)*step(9.+floor(bt*5.),q.y):0.;
    alb=mix(vec3(.030,.045,.060),vec3(.34,.30,.24),cu*.6);t=.8+.3*r;rough=.10;F0=.09;glow=rl*(.34+.30*dg)*(1.-cu*.6)+ln*mix(vec3(1.25,.74,.30),vec3(.75,.85,.95),step(.8,bt))*(.45+.35*r)*(1.-.4*cu)*M.z;}}
  else if(k==11){float w=floor(q.y/4.);vec2 c=vec2(mod(q.x+w*4.,8.),mod(q.y,4.));float m=max(step(c.x,.5),step(c.y,.5));t=(.72+.42*h1(vec2(floor((p.x+w*4.)/8.),floor(p.y/4.))+sl))*(.92+.16*r);t=mix(t,1.25,m*fz*.55);if(m>.5)alb=mix(alb,vec3(dot(alb,vec3(.4))),.5*fz);}
  else if(k==12){t=.72+.5*r+.25*step(.93,r)*fz;rough=.8;}
  else if(k==14){t=(.90+.16*r+.10*(bt-.5))*(1.-.35*fz*max(step(q.x,.5),step(q.y,.5)));}
  alb*=t;}
#elif KIND==34
 // Oiled paper on ribs: long fibres, light carried through, a line where each rib is glued. extra: transmission, aux: 1 on a rib.
 {float f=vn(L.xz*vec2(210.,34.)),g=vn(L.zx*vec2(190.,41.)+7.),b=fbm(L.xz*7.);alb*=.80+.16*f+.14*g+.20*(b-.4);trans=M.z*(.72+.5*b);float w=max(fwidth(M.w),1e-4);alb*=1.-.34*smoothstep(.90-w,.96+w,M.w);F0=.045;wrap=.10;}
#elif KIND==35
 // Painted texels on a character part, square to the part itself. extra: contrast, aux: texels per metre.
 {vec3 g=abs(cross(dFdx(L),dFdy(L)));bool ty=g.y>g.x&&g.y>g.z,tx=!ty&&g.x>g.z;vec2 u=ty?L.xz:tx?L.zy:L.xy;vec2 p=floor(u*M.w+.01);float fz=1.-smoothstep(.45,1.3,max(fwidth(u.x),fwidth(u.y))*M.w);
  float r=h1(p+vec2(ty?17.:tx?41.:3.,floor(dot(C,vec3(97.,53.,31.))*8.))),q=h1(floor(p*.5)+9.);alb*=1.+M.z*((r-.5)*.75+(q-.5)*.55)*fz;F0=.03;wrap=.20;sheen=.18;}
#endif
 float nl=dot(n,sun),sh=1.;
#if KIND==34
 sh=shad(nl<0.?-n:n); // the lit face decides the shadow, not the face seen
#else
 if(nl>-.35||trans>0.)sh=shad(n);
#endif
 float df=max(0.,(nl+wrap)/(1.+wrap));
 if(spotK>0.){vec3 d=P-spotC;d-=sun*dot(d,sun);float pr=length(d);sh*=mix(1.,smoothstep(spotR.y,spotR.x,pr),spotK);}
 vec3 sunL=sunCol*sh;
 vec3 amb=mix(ambD,ambS,n.y*.5+.5);
 amb*=ambK;
 vec3 h=normalize(v+sun);float nv=max(dot(n,v),.02),nh=max(dot(n,h),0.),a2=rough*rough*rough*rough+.0004;
 float D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.));
 float F=F0+(1.-F0)*pow(1.-max(dot(h,v),0.),5.);
 vec3 spec=sunL*max(nl,0.)*min(D*F*.25/mix(max(nv*max(nl,.05),.05),1.,.4),14.);
 float Fv=F0+(max(1.-rough,F0)-F0)*pow(1.-nv,5.);
 vec3 rf=env(reflect(-v,n),rough)*ambK*Fv*(1.-rough*.75);
 vec3 base=alb*(1.-metal);
 vec3 col=base*(sunL*df+amb*cav);
 if(trans>0.){
  float back=max(0.,-nl)*.85+.25*pow(max(0.,dot(-v,sun)),3.);
  if(K==2){back=.42*max(0.,.5-.5*nl)+.30+.55*pow(max(dot(-v,sun),0.),2.);col+=pow(C,vec3(.8))*sunL*back*.62;col*=.62+.38*nv;
   vec3 rr=reflect(-v,n);float win=smoothstep(.93,.955,dot(rr,normalize(sun+vec3(.05,.1,.0))));col+=vec3(1.1,1.05,.95)*win*.55*sh;}
  else if(K==34){col+=alb*(sunL*max(0.,-nl)*.62+ambS*ambK*.40)*trans;for(int i=0;i<nL;i++){vec3 u=lampP[i].xyz-P;col+=alb*lampC[i]*max(0.,-dot(normalize(u),n))*.60*trans/(.06+dot(u,u)*lampP[i].w);}}
  else col+=alb*vec3(1.25,1.2,.5)*sunL*back*trans;}
 vec3 mt=mix(vec3(1.),alb,metal);
 col+=(spec+rf)*mt*cav*spk;
 if(sheen>0.)col+=alb*sheen*pow(1.-nv,3.)*(amb*1.6+sunL*max(0.,nl*.5+.5));
 for(int i=0;i<nL;i++){vec3 u=lampP[i].xyz-P;float r2=dot(u,u)*lampP[i].w;vec3 ul=normalize(u);col+=alb*lampC[i]*max(0.,dot(ul,n)*.7+.3)/(.06+r2)*(lampS>0.?mix(1.,.55,metal):1.);
  if(lampS>0.){float hn=max(dot(normalize(ul+v),n),0.),ex=mix(420.,14.,sqrt(rough));col+=mix(vec3(F0),alb,metal)*lampC[i]*pow(hn,ex)*(ex*.03+.3)*lampS*max(0.,sign(dot(ul,n)))/(.06+r2);}}
 col+=glow;
#ifdef FUR
 vec3 td=normalize(vec3(0.,-.5,-.85)-n*dot(vec3(0.,-.5,-.85),n)+n*.5);float th2=dot(td,h);
 col+=alb*sunL*pow(sqrt(max(0.,1.-th2*th2)),26.)*.42*shell;
 col+=alb*sunL*pow(1.-nv,2.5)*max(0.,dot(-v,sun)*.5+.5)*.9*shell;
#endif
 col+=C*emis*tint;
 float fg=1.-exp(-fogK*max(0.,z/unit-8.));fg=mix(fg,1.,envK*smoothstep(1300.,3000.,z));
 vec3 fc=skyc(normalize(vec3(P.x-eye.x,abs(P.y-eye.y)*.3+.02*z,P.z-eye.z)))*mix(.92,1.,envK);
 if(K==21){ // soft volume: smoke, steam, dust. L.xy in [-1,1]
  float r=length(L.xy);float q=texture(nz,vec3(L.xy*.33+M.z,M.w+clock*.03)).r*.6+texture(nz,vec3(L.xy*.8+M.z*2.,M.w*.7-clock*.05)).g*.4;float al=smoothstep(1.,.15,r)*smoothstep(.30,.72,q)*M.x*tint.r;
  vec3 cc=C*(amb*.8+sunL*.35);for(int i=0;i<nL;i++){vec3 u=lampP[i].xyz-P;cc+=C*lampC[i]*.35/(.10+dot(u,u)*lampP[i].w);}
  frag=vec4(mix(cc,fc,fg)*al,al);return;}
 if(K==31){ // halo card: additive light bloom around a real source
  float r=length(L.xy);float al=pow(max(0.,1.-r),2.6);frag=vec4(C*M.z*tint*al*(1.-fg),0.);return;}
 if(K==6){ // clear glazing
  float al=.16+.75*Fv;frag=vec4(mix(rf*1.2+spec+vec3(.02,.03,.035)*al,fc*al,fg),al);return;}
 if(K==33){ // still voxel water, drawn as glass over a mirrored scene
  vec2 p=floor(P.xz*16.);float r=h1(p),g=vn(vec2(p.x*.09,p.y*.35)+clock*.4);float al=.20+.16*r*exp(-z*.12)+.30*smoothstep(.60,.72,g)*(.4+.6*h1(p+3.))*exp(-z*.05);vec2 e=abs(fract(P.xz)-.5);
  if(M.w>.5){float pd_=smoothstep(.50,.62,vn(floor(P.xz*4.)*.22)*.65+.35*vn(floor(P.xz*4.)*.07+3.));al=mix(.84,.44,pd_)+.08*(r-.5);
   if(M.w>1.5){vec2 jq=P.xz/vec2(1.,.8);jq.x+=mod(floor(jq.y),2.)*.5;vec2 jf=abs(fract(jq)-.5);float fw=fwidth(jq.x)+fwidth(jq.y);float jn=smoothstep(.5-.022-fw,.5-.010,max(jf.x,jf.y))*(1.-smoothstep(.15,.6,fw));float st=h1(floor(jq)+2.);al=mix(al+.12*(st-.5),.93,jn);r=mix(r*.35+st*1.1,-1.1,jn);}}
  vec3 cc=C*(.75+.5*r)*(ambS*ambK*2.2+sunL*.8);for(int i=0;i<nL;i++){vec3 u=lampP[i].xyz-P;cc+=C*lampC[i]*.5/(.10+dot(u,u)*lampP[i].w);}
  frag=vec4(mix(cc,fc,fg)*al,al);return;}
 if(K==16){ // propeller disc: L.xy in disc plane
  float r=length(L.xy),an=atan(L.y,L.x)-clock*7.3;float st=pow(.5+.5*cos(an*2.),7.);
  float al=(.10+.42*st)*smoothstep(.97,.90,r)*smoothstep(.10,.2,r);vec3 cc=mix(vec3(.10),vec3(.95,.75,.15),smoothstep(.83,.86,r));
  frag=vec4(cc*(amb+sunL*.4)*al,al);return;}
 col=mix(col,fc,fg);
 if(cvo<1.){vec3 wd=vec3(.0);float hs=h1(floor(P.xz*2.));if(hs>cvo)discard;}
 if(fade>0.){frag=vec4(col*(1.-fade),1.-fade);return;}
 if(!(dot(col,vec3(1.))>=0.))col=alb*amb;
 frag=vec4(col,z);
}
