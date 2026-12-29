#version 430
// A drawn person on a card that faces the lens (kind 0), the shadow he throws on the floor (1), the dark under a foot (2).
layout(location=0) in vec2 c;
uniform mat4 vp; uniform vec3 at,ax,ay,eye; uniform vec4 box; uniform vec2 shift; uniform float nearer; uniform int kind;
out vec2 uv; out vec3 wp;
void main(){
  uv=c; vec2 q=kind==2?c*2.-1.:vec2(mix(box.x,box.z,c.x),mix(box.y,box.w,c.y));
  wp=at+ax*q.x+ay*q.y; vec4 a=vp*vec4(wp,1), b=vp*vec4(wp+normalize(eye-wp)*nearer,1);
  gl_Position=vec4(a.xy+shift*a.w,b.z/max(b.w,1e-4)*a.w,a.w);
}
