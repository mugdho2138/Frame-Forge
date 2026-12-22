#version 330
uniform vec3 eye,sun,sunCol,skyH,skyZ,skyG,skyL,ambS,ambD;
uniform float clock,envK;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.03+7.)*.27+vn(p*4.1+3.)*.15+vn(p*8.3)*.08;}
vec3 skyc(vec3 d){
 float y=max(d.y,0.);
 vec3 c=mix(skyH,skyZ,1.-exp(-y*2.6));
 float s=max(dot(d,sun),0.);
 c+=skyG*(.20*pow(s,6.)+.35*pow(s,60.));
 c=mix(c,skyL,exp(-y*10.)*.5);
 if(d.y<0.)c=mix(c,mix(vec3(.20,.25,.13),ambD*.8,envK),min(1.,-d.y*6.));
 return c;}
