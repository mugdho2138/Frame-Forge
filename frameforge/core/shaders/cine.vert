#version 330
in vec3 v,n,c;in vec4 m;
#ifdef SKIN
in vec3 bind;
#endif
#ifdef SKIN
in vec3 o;uniform float shell;uniform vec3 blow;
#endif
#ifdef BOX
in vec4 a,b,d,paint;in vec3 size;
#endif
uniform mat4 vp,model;uniform float clock,gust;
out vec3 P,N,C,L,L0N;out vec4 M;
invariant gl_Position;
void main(){
 L=v;C=c;M=m;L0N=n;
#ifdef BOX
 mat3 R=transpose(mat3(a.xyz,b.xyz,d.xyz));
 vec3 h=abs(size)*.5;float r=min(.028,min(h.x,min(h.y,h.z))*.55);
 vec3 q=sign(v)*(h-r)+n*r;
 P=R*q+vec3(a.w,b.w,d.w);N=normalize(R*n);C=paint.rgb;M=vec4(.62,11.,paint.a,0.);L=q;
#else
 vec3 p=v,nn=n;
#ifdef SKIN
 // Skinned once on the CPU: v is the posed root, o the posed strand curl, L the coat coordinate.
 p=v+m.z*(n*shell*.8+o*shell*shell*.85)+blow*m.z*shell*shell;L=bind;
#endif
 P=(model*vec4(p,1.)).xyz;N=normalize(mat3(model)*nn);
 if(KIND==1){
  float w=sin(clock*1.7+P.x*.55+P.z*.4)*.6+sin(clock*3.9+P.x*1.7-P.z*1.1)*.28+sin(clock*9.+P.x*9.+P.z*7.)*.12;
  vec3 o=vec3(.75,-.12,.35)*(w+.55)*m.z*gust;P+=o;
 }
#endif
 gl_Position=vp*vec4(P,1.);
}
