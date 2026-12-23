#version 330
in vec3 v;in vec2 uv;uniform mat4 vp;out vec2 U;out vec3 P;
void main(){U=uv;P=v;gl_Position=vp*vec4(v,1.);}
