#version 330
uniform sampler2D src;
uniform float focus,exposure;
in vec2 uv;
uniform vec3 eye;
uniform mat3 rays;
uniform float beam,film;
uniform vec4 spark;
out vec4 outColor;
const vec2 disk[12]=vec2[](vec2(.25,.18),vec2(-.28,.27),vec2(.02,-.42),vec2(.49,-.27),vec2(-.58,-.13),vec2(.24,.62),vec2(.69,.22),vec2(-.54,.6),vec2(-.42,-.72),vec2(.42,-.78),vec2(-.97,.15),vec2(.06,.98));
void main(){
 vec2 px=1./vec2(textureSize(src,0));
 vec4 a=texture(src,uv);
 float coc=clamp(abs(a.a-focus)/max(a.a,.01)-.14,0.,.65)*.018;
 vec3 color=a.rgb,bloom=vec3(0);float oc=0.;
 for(int i=0;i<12;i++){
 vec2 o=disk[i]*vec2(1.,px.y/px.x);
 vec3 blur=texture(src,uv+o*coc).rgb;
 if(film>0.)blur=min(blur,vec3(.78)+a.rgb);
 color+=blur;
 vec4 tap=texture(src,uv+o*.021);
 bloom+=min(max(tap.rgb-1.15,0.),vec3(film>0.?.92:99.));
 float dz=a.a-tap.a;
 oc+=smoothstep(.003,.05,dz)*(1.-smoothstep(.10,.36,dz));
 }
 color=(color/13.*(1.-oc*.051)+bloom*.019)*exposure;
 color*=1.05-.87*dot(uv-.5,uv-.5);
 if(spark.w>0.){
  vec3 ray=normalize(rays*vec3(uv*2.-1.,1.));
  vec3 to=spark.xyz-eye;
  float depth=dot(ray,to);
  float radius=length(to-ray*depth);
  if(depth>0. && depth<a.a*1.15+.17)
    color+=spark.w*vec3(1.,.56,.056)*(.75*exp(-radius*5.)+2.*exp(-radius*16.));
 }
 if(beam<5.) {
  vec3 ray=rays*vec3(uv*2.-1.,1.);
  vec3 dir=normalize(vec3(sin(beam),-.086,cos(beam)));
  float amt=0.;
  for(int i=0;i<30;i++){
   float z=(float(i)+.5)*min(23.,a.w)/30.;
   vec3 d=eye+ray*z-vec3(0.,7.42,-4.);
   float q=dot(d,dir);
   float f=length(d-q*dir)/(.355+.112*max(q,0.));
   amt+=step(.35,q)*exp(-1.68*f*f)*exp(-.099*q);
  }
  color+=vec3(1.65,1.07,.412)*(1.-.79*exp(-pow(abs(beam-.324)*4.,2.)))*(1.-exp(-amt*.43));
 }
 if(film>0.){
  // Integrate diagonal light through gaps in the canopy in world space.
  vec3 ray=rays*vec3(uv*2.-1.,1.);
  float mist=0.;
  float len=min(18.,a.a);
  for(int i=0;i<14;i++){
   vec3 p=eye+ray*((float(i)+.5)*len/14.);
   float u=p.x+.69*p.y+.24*p.z;
   float z=p.z-.45*p.y+4.;
   float mask=.5+.5*sin(3.*u+sin(z*2.))+ .25*cos(7.*u-z);
   mist+=smoothstep(.68,1.22,mask)*exp(-.046*z*z-.043*u*u);
  }
  color+=vec3(.95,.71,.4)*mist*len*.00154;
  color=mix(vec3(dot(color,vec3(.24,.68,.08))),color,.81);
  color*=vec3(1.05,1.,.944);
 }
 color=clamp((color*(2.51*color+.03))/(color*(2.43*color+.59)+.14),0.,1.);
 if(film>0.)color=color*.974+vec3(.004,.007,.011);
 outColor=vec4(pow(color,vec3(.4545)),1.);
}
