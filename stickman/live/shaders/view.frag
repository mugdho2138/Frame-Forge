centroid in vec3 p; centroid in vec3 n; centroid in vec2 uv; flat in int m; flat in float bv; centroid in vec4 e; layout(location=0) out vec4 col; layout(location=1) out vec4 shine; layout(location=2) out vec4 guide;
uniform sampler2DArray light_e,light_d; uniform float gw[4]; uniform int groups; uniform vec3 eye; uniform int seed; uniform int pass_; uniform sampler2DArray pics; uniform float haze; uniform vec3 haze_col;
// what the frame before already knew about the shine is used again: see post.frag, what==6
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
void map(vec2 q,out vec3 E,out vec3 W){E=vec3(0);W=vec3(0); for(int g=0;g<groups;g++){vec3 a=textureLod(light_e,vec3(q,g),0.).rgb*gw[g]; E+=a; W+=textureLod(light_d,vec3(q,g),0.).xyz*lum(a);} W/=max(lum(E),1e-6);}
vec3 seen(vec3 o,vec3 d){Hit h; if(!trace(o,d,1e3,false,h)) return sky(d); vec3 hp=o+d*h.t,E,W; map(hit_uv(h),E,W); Surf s=surf(trimat[h.tri],hp,hit_n(h),false); return s.emit+s.col*E/PI;}
float ggx(float nh,float a){float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d);}
float vis(float nl,float nv,float a){float a2=a*a; return .5/max(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2),1e-5);}
vec2 r2(int i,uint s){return fract(vec2(float(s&0xffffu),float(s>>16))/65536.+float(i)*vec2(.7548776662,.5698402910));}
uniform int nth,many;  // which pass this is, of how many
uniform int calm;  // 1: the frame before is carried over, so one look at the reflection and one at the lamps is enough

// how a thing has been used: X = worn edges, grime, finger marks, brushed lines. Only seen by the eye, so changing it never costs a new light map
void used(inout Surf s,vec4 X,vec3 n){
  int ax; vec2 q=plane(p,n,ax)+float(m)*vec2(.37,.61); float ed=min(min(e.x,e.y),min(e.z,e.w));
  vec4 a=texture(noise_tex,q*1.3/8.),b=texture(noise_tex,q*11./8.+.57),c=texture(noise_tex,q*4.5/8.+.21);
  float line=texture(noise_tex,(ax==2?q:q.yx)*vec2(1.2,70.)/8.).a-.5; s.col*=1.+X.w*line*1.1; s.rough+=X.w*line*.5;
  float g=X.y*clamp(smoothstep(.47,.62,a.a)*.55+smoothstep(.52,.66,b.a)*.25+exp(-ed/.012)*smoothstep(.36,.58,c.r)*.75,0.,1.); s.col*=mix(vec3(1),vec3(.42,.36,.31),g); s.rough+=.28*g; s.metal*=1.-(s.col.b<s.col.r*.6?.08:.45)*g;
  s.rough+=X.z*((c.a-.5)*.9+smoothstep(.54,.64,a.r)*.22);
  float w=.0012+.010*X.x*smoothstep(.44,.62,b.a),k=X.x*(1.-smoothstep(w*.45,w,ed)); s.col=mix(s.col,s.metal>.5?min(s.col*1.35+.10,vec3(1)):s.col*.4+vec3(.30),k); s.rough=mix(s.rough,.26,k*.8); s.rough=clamp(s.rough,.04,1.);
}

void main(){
  shine=vec4(0); guide=vec4(0);
  vec4 M8=mats[m*10+9],MD=mats[m*10+3]; int kind=int(MD.w);
  vec4 px=vec4(1); if(kind==4){ivec3 z=textureSize(pics,0); px=texture(pics,vec3(e.xy,M8.y));}
  uvec2 fc=uvec2(gl_FragCoord.xy); rng=pcg(fc.x+pcg(fc.y+pcg(uint(seed))));
  if(kind==4&&px.a<max(.02,rnd())) discard;
  bool glass=kind==3||kind==5||M8.x<.99; if(glass!=(pass_==2)) discard;
  if(pass_==0) return;
  vec3 V=normalize(eye-p),N0=normalize(n); if(dot(N0,V)<0.&&(kind==4||kind==3)) N0=-N0;
  if(kind==5){float q=pow(1.-e.x,1.3)*pow(abs(dot(N0,V)),2.2)*smoothstep(0.,2.,distance(eye,p)); col=vec4(MD.rgb*q,0); return;}
  Surf s=surf(m,p,N0,true); if(kind==4){s.col=mats[m*10].rgb*pow(px.rgb,vec3(2.2)); s.emit*=s.col;}
  if(kind==0&&any(greaterThan(mats[m*10+7],vec4(0)))) used(s,mats[m*10+7],N0);
  vec3 N=N0;
  if(bv>1e-4){vec3 a=abs(N0); vec3 U=a.x>.5?vec3(0,1,0):vec3(1,0,0),W=a.z>.5?vec3(0,1,0):vec3(0,0,1); vec4 k=max(vec4(0),1.-e/bv); k*=k; N=normalize(N0+U*(k.y-k.x)+W*(k.w-k.z));}
  vec3 S=s.slope; S-=N*dot(N,S); N=normalize(N-S); float nv0=dot(N,V); if(nv0<.02) N=normalize(N+V*(.02-nv0)); float nv=max(dot(N,V),.02);
  vec3 E,W; map(uv,E,W); float wl=min(length(W),1.); vec3 wd=wl>1e-4?W/wl:N0; float base=max(dot(N0,wd),.12),kk=mix(1.,clamp(dot(N,wd)/base,0.,2.5),wl*.92); E*=kk;
  float rough=clamp(s.rough,.03,1.),al=rough*rough; vec3 F0=mix(vec3(.04),s.col,s.metal),F=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.);
  vec3 L=vec3(0),spec=vec3(0),raw=vec3(0); if(glass){F0=vec3(kind==3?.0222:.04); F=F0+(1.-F0)*pow(1.-nv,5.);}
  float eps=1e-3+1e-4*distance(eye,p); vec3 o=p+N0*eps;
  float dull=s.metal>.4||glass?0.:smoothstep(.34,.5,rough); // rough things take their shine from the light map
  // passes take turns: even ones follow the reflection, odd ones the lamps; what has no denoiser after it is followed every time
  bool always=glass||rough<.12||many<2,evenp=(nth&1)==0; bool once=calm==1&&many>2; int first=((seed>>6)&1023)%many; float ke=always?1.:once?float(many):float(many)/float((many+1)/2),ko=many<2?1.:once?float(many):float(many)/float(many/2); int turn=always?nth:once?(seed>>6)&1023:nth/2+((seed>>6)&1023)*((many+1)/2);  // each frame goes on where the last one stopped
  if(dull<1.&&(always||(once?nth==first:evenp))){
    vec2 u=r2(turn,pcg(fc.x*1973u+pcg(fc.y))); float c=sqrt((1.-u.x)/(1.+(al*al-1.)*u.x)),sn=sqrt(max(0.,1.-c*c)); vec3 H=frame(N)*vec3(sn*cos(6.2831853*u.y),sn*sin(6.2831853*u.y),c),R=reflect(-V,H);
    float g=dot(R,N0); if(g<.01) R=normalize(R+N0*(.02-g)); vec3 c0=min(seen(o,R),vec3(mix(12.,3.,smoothstep(.1,.4,rough))))*F*(glass?1.:mix(1.,.75,rough))*(1.-dull); if(glass||rough<.12) spec+=c0; else raw+=c0*ke;
  }
  if(dull>0.){vec3 H=normalize(wd+V); float nl=max(dot(N,wd),0.); spec+=dull*E/base*min(wl,1.)*nl*min(ggx(max(dot(N,H),0.),al)*vis(nl,nv,al),4.)*F0; spec+=dull*E/PI*F*.18;}
  // lamps seen in the surface: one is picked and its shadow is tested
  if(!glass&&dull<1.&&(once?nth==(first+many/2)%many:many<2||!evenp)){
    float sum=0.; vec3 pc=vec3(0),pl=vec3(0); float pd=0.,pw=0.;
    for(int k=0;k<n_lights;k++){vec3 l; float d; vec3 c=lamp(k,p,vec2(rnd(),rnd()),vec2(rnd()),l,d)*gw[int(lights[k*5+4].w)]; float nl=dot(N,l); if(nl<=0.||dot(N0,l)<=0.) continue; vec3 H=normalize(l+V);
      c*=nl*min(ggx(max(dot(N,H),0.),max(al,.02))*vis(nl,nv,al),60.)*(F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.)); float w=lum(c); if(w<1e-4) continue; sum+=w; if(rnd()*sum<w){pc=c;pl=l;pd=d;pw=w;}}
    if(pw>0.&&sum>.01*lum(s.col*E)){Hit h; if(!trace(o,pl,pd-eps*2.,true,h)) raw+=min(pc*sum/pw,vec3(8.))*(1.-dull)*ko;}
  }
  if(glass){float a=kind==3?0.:M8.x; vec3 body=kind==3?vec3(0):s.col*E/PI; float f=lum(F); col=vec4(spec+body*a,1.-(1.-f)*(1.-a)*(kind==3?.965:1.)); return;}
  L=s.emit+s.col*(1.-s.metal)*E/PI*(1.-F*.6)+spec;
  if(haze>0.){float f=1.-exp(-haze*distance(eye,p)); L=mix(L,haze_col,f); raw*=1.-f;}
  if(any(isnan(L))||any(isinf(L))) L=vec3(0); if(any(isnan(raw))||any(isinf(raw))) raw=vec3(0);
  col=vec4(L,1); shine=vec4(raw,clamp((rough-.05)*4.,0.,1.)); guide=vec4(N0,distance(eye,p));
}
