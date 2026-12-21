#version 330
in vec3 v,n,size;
in vec4 a,b,d,paint;
uniform mat4 vp;
out vec3 P,N,local,extent;
out vec4 col;
out mat3 rot;
void main(){
 rot=transpose(mat3(a.xyz,b.xyz,d.xyz));
 local=v*size;extent=size*.5;
 N=rot*n;P=rot*local+vec3(a.w,b.w,d.w);col=paint;
 if(size.x<0.){
  int i=gl_VertexID;
  P=i==0?a.xyz:(i==1?b.xyz:d.xyz);
  N=normalize(cross(b.xyz-a.xyz,d.xyz-a.xyz));
  extent=vec3(-1);local=P;rot=mat3(1.);
 }
 gl_Position=vp*vec4(P,1);
}
