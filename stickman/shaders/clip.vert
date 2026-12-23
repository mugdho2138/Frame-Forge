#version 330
in vec3 v,n,c;in vec2 uv;in float sky;in vec3 m;
uniform mat4 vp,model;uniform mat3 turn;
out vec3 P,N,C;out vec2 U;flat out vec3 M;out float A,G;invariant gl_Position;
void main(){vec4 p=model*vec4(v,1.);P=p.xyz;N=turn*n;C=c;U=uv;M=m;G=m.z;A=sky;gl_Position=vp*p;}
