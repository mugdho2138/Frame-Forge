#version 430
in vec2 uv; in vec3 wp; layout(location=0) out vec4 o; layout(location=1) out vec4 o1;
uniform sampler2D pic; uniform mat4 va,vb; uniform vec2 size; uniform vec3 tint; uniform float dark; uniform int kind;
void main(){
  if(kind==2){float d=length(uv*2.-1.); d=clamp(1.-d,0.,1.); o=o1=vec4(0,0,0,d*d*(3.-2.*d)*dark); return;}
  if(kind==1){float s=0.; vec2 w=vec2(.006,.004)*(1.+3.*uv.y); for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++) s+=textureLod(pic,uv+vec2(x,y)*w,2.).a; o=o1=vec4(0,0,0,s/25.*dark*(1.-.75*uv.y)); return;}
  vec4 a=va*vec4(wp,1),b=vb*vec4(wp,1); vec2 v=(b.xy/b.w-a.xy/a.w)*.5*size; vec2 d=dFdx(uv)*v.x+dFdy(uv)*v.y; float n=clamp(ceil(length(v)/1.5),1.,12.);
  vec4 s=vec4(0); for(float i=0.;i<n;i++) s+=texture(pic,uv+d*((i+.5)/n-.5)); s/=n; if(s.a<.002) discard; o=vec4(s.rgb*tint,s.a); o1=vec4(0);
}
