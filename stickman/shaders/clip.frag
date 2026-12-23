#version 330
in vec3 P,N,C;in vec2 U;flat in vec3 M;in float A,G;out vec4 frag;
uniform sampler2DArray arr;uniform sampler2D atlas,env;uniform sampler2DShadow still,live;
uniform mat4 lvS,lvL;uniform vec3 eye,sun,sunCol,skyCol,gndCol,fogCol,tint;uniform float fogK,expo,lit;
#if LAMPS
uniform vec4 lampP[LAMPS];uniform vec3 lampC[LAMPS];
#endif
float shade(vec3 n){
 vec3 q=(lvS*vec4(P+n*.045,1.)).xyz*.5+.5;float s=1.;
 if(all(lessThan(abs(q-.5),vec3(.499)))){
  const float r=.8/4096.;
  s=.3334*(texture(still,q+vec3(r,.3*r,0.))+texture(still,q+vec3(-.8*r,.7*r,0.))+texture(still,q+vec3(-.2*r,-r,0.)));}
 
#ifdef LIVE
 {q=(lvL*vec4(P+n*.03,1.)).xyz*.5+.5;
  if(all(lessThan(abs(q-.5),vec3(.499)))){s*=texture(live,q);}}
#endif
 return s;}
vec3 sphere(vec3 d,float lod){return textureLod(env,vec2(atan(d.x,-d.z)*.1591549+.5,.5-asin(clamp(d.y,-1.,1.))*.3183099),lod).rgb;}
vec3 film(vec3 x){x*=expo;x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);vec3 s=sqrt(x);/* x^(1/2.2) to a third of one step in 255 */return s*1.01604509+sqrt(s)*.07190022-x*.10967886+x*x*.02236922;}
void main(){
 vec3 n=normalize(N),w=eye-P;float z=length(w);vec3 e=w/z;if(!gl_FrontFacing)n=-n;
#if KIND==1
 vec4 t=texture(arr,vec3(U,14.));if(t.a<.42)discard;
#elif KIND==2
 vec4 t=texture(atlas,U);if(t.a<.35)discard;
#else
 vec4 t=texture(arr,vec3(U,M.x));
 if(z<16.&&M.y<.7){ // relief from the painted height
  vec3 px=dFdx(P),py=dFdy(P);float hx=dFdx(t.a),hy=dFdy(t.a);vec3 r1=cross(py,n),r2=cross(n,px);float d=dot(px,r1);
  n=normalize(abs(d)*n-(sign(d)*(hx*r1+hy*r2))*.012*clamp(1.6-z*.1,0.,1.));}
#endif
 vec3 alb=C*t.rgb*t.rgb*tint;
 float nl=dot(n,sun),s=0.;
#if KIND==1
 s=shade(vec3(0.));float df=.45+.55*abs(nl);
 vec3 amb=mix(gndCol,skyCol,n.y*.3+.62)*(.35+.65*A);
#else
 if(nl>.0)s=shade(normalize(N));float df=max(nl,0.);
 vec3 amb=skyCol*A+gndCol*(.62-.38*n.y)*(1.15-.6*A);
#endif
 vec3 col=alb*(sunCol*df*s+amb*(1.45-.45*A));
 float gl=M.y;
#ifdef GLOSS
 if(gl>.02){
  float k=1.-max(dot(n,e),0.),f=.04+.96*k*k*k*k*k;f=mix(f*gl,f,gl*gl);
  vec3 h=normalize(e+sun);float pw=exp2(3.+8.*gl);
#if KIND==3
  f*=.55;
#endif
  col+=sphere(reflect(-e,n),5.*(1.-gl))*(f+.04*gl*gl)+sunCol*s*pow(max(dot(n,h),0.),pw)*pw*.012*(f*4.+.10);}
#endif
#if LAMPS
 for(int i=0;i<LAMPS;i++){vec3 u=lampP[i].xyz-P;float d2=dot(u,u);col+=alb*lampC[i]*max(0.,dot(normalize(u),n)*.75+.25)/(.15+d2)*max(0.,1.-d2*lampP[i].w);}
#endif
 col+=C*t.rgb*G*lit;
 float fg=1.-exp(-fogK*max(0.,z-6.));col=mix(col,fogCol,fg);
 float a=clamp(log2(z*8.)/13.,0.,1.);
#if KIND==3
 float ga=.22+.6*pow(1.-abs(dot(n,e)),3.);frag=vec4(film(col)*ga,ga);
#else
 frag=vec4(film(col),a);
#endif
}
