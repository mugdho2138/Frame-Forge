#version 330
in vec3 v,n,c;in vec2 uv;in float sky;in vec3 m;
in vec4 g;uniform vec4 wave[4];
// Things that grow: g is the foot of the thing and 1000*channel+phase; wave is front, softness, size before, size after.
vec3 grown(vec3 v){int c=int(g.w/1000.);if(c<1)return v;vec4 w=wave[c];float u=clamp((w.x-(g.w-float(c)*1000.))/w.y,0.,1.);float s=mix(w.z,w.w,u*u*(3.-2.*u))+(w.z<.01?.16*sin(3.14159*u)*u:0.);return g.xyz+(v-g.xyz)*s;}
uniform vec3 leaf;uniform mat4 vp,model;uniform mat3 turn;
out vec3 P,N,C;out vec2 U;flat out vec3 M;out float A,G;invariant gl_Position;
void main(){vec4 p=model*vec4(grown(v),1.);P=p.xyz;N=turn*n;C=g.w>999.&&g.w<2000.&&(m.x==14.||m.x==16.)?c*leaf:c;U=uv;M=m;G=m.z;A=sky;gl_Position=vp*p;}
