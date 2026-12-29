layout(location=0) in vec3 pos; layout(location=1) in vec3 nrm; layout(location=2) in vec2 luv; layout(location=3) in float mt; layout(location=4) in float bev; layout(location=5) in vec4 edge;
uniform mat4 mvp; centroid out vec3 p; centroid out vec3 n; centroid out vec2 uv; flat out int m; flat out float bv; centroid out vec4 e; invariant gl_Position;
void main(){p=pos; n=nrm; uv=luv; m=int(mt+.5); bv=bev; e=edge; gl_Position=mvp*vec4(pos,1);}
