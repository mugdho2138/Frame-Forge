in vec3 P,N,C,L;in vec4 M;out vec4 frag;
uniform sampler2DShadow sm;uniform sampler3D nz;
uniform mat4 lv;uniform float shadowR,pass,shell,fogK,aur,ambK;uniform vec4 lampP[2];uniform vec3 lampC[2];
uniform vec3 tint;
const vec2 pd[8]=vec2[](vec2(-.33,-.72),vec2(.62,-.52),vec2(.94,.22),vec2(.28,.38),vec2(-.24,.90),vec2(-.72,.30),vec2(-.9,-.38),vec2(.08,-.2));
float shad(vec3 n){
 vec3 q=(lv*vec4(P+n*.012*max(1.,shadowR*.12),1.)).xyz*.5+.5;
 if(any(greaterThan(abs(q-.5),vec3(.497))))return 1.;
 float a=h1(gl_FragCoord.xy)*6.283;mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
 float s=0.,k=mix(.0007,.0013,clamp(4./shadowR,0.,1.));
 for(int i=0;i<TAPS;i++)s+=texture(sm,vec3(q.xy+r*pd[i]*k,q.z-.00006-.00002*shadowR*.1));
 return s/float(TAPS);}
vec3 env(vec3 d,float r){vec3 c=mix(skyc(vec3(d.x,abs(d.y),d.z)),vec3(.20,.25,.13),smoothstep(.12,-.45,d.y));return mix(c,vec3(.36,.45,.55),r*.55);}
void main(){
 float kind=M.y,rough=M.x;vec3 n=normalize(N),v=normalize(eye-P),alb=max(C,0.)*tint;float metal=0.,trans=0.,wrap=0.,F0=.04,cav=1.,emis=0.;
 float z=1./gl_FragCoord.w;
 const int K=KIND; // one compiled program per material: no masked-out branches
 if(!gl_FrontFacing&&(K==1||K==6||K==16))n=-n;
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
 float nl=dot(n,sun),sh=1.;
 if(nl>-.35||trans>0.)sh=shad(n);
 float df=max(0.,(nl+wrap)/(1.+wrap));
 vec3 sunL=sunCol*sh;
 vec3 amb=mix(vec3(.235,.215,.13),vec3(.36,.47,.66),n.y*.5+.5);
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
  else col+=alb*vec3(1.25,1.2,.5)*sunL*back*trans;}
 vec3 mt=mix(vec3(1.),alb,metal);
 col+=(spec+rf)*mt*cav;
 for(int i=0;i<LAMPS;i++){vec3 u=lampP[i].xyz-P;float r2=dot(u,u);col+=alb*lampC[i]*max(0.,dot(normalize(u),n)*.7+.3)/(.06+r2);}
#ifdef FUR
 vec3 td=normalize(vec3(0.,-.5,-.85)-n*dot(vec3(0.,-.5,-.85),n)+n*.5);float th2=dot(td,h);
 col+=alb*sunL*pow(sqrt(max(0.,1.-th2*th2)),26.)*.42*shell;
 col+=alb*sunL*pow(1.-nv,2.5)*max(0.,dot(-v,sun)*.5+.5)*.9*shell;
#endif
 col+=C*emis;
 float fg=1.-exp(-fogK*max(0.,z-8.));
 vec3 fc=skyc(normalize(vec3(P.x-eye.x,abs(P.y-eye.y)*.3+.02*z,P.z-eye.z)))*.92;
 if(K==6){ // clear glazing
  float al=.16+.75*Fv;frag=vec4(mix(rf*1.2+spec+vec3(.02,.03,.035)*al,fc*al,fg),al);return;}
 if(K==16){ // propeller disc: L.xy in disc plane
  float r=length(L.xy),an=atan(L.y,L.x)-clock*7.3;float st=pow(.5+.5*cos(an*2.),7.);
  float al=(.10+.42*st)*smoothstep(.97,.90,r)*smoothstep(.10,.2,r);vec3 cc=mix(vec3(.10),vec3(.95,.75,.15),smoothstep(.83,.86,r));
  frag=vec4(cc*(amb+sunL*.4)*al,al);return;}
 col=mix(col,fc,fg);
 if(!(dot(col,vec3(1.))>=0.))col=alb*amb;
 frag=vec4(col,z);
}
