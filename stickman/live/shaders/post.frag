#version 430
in vec2 uv; layout(location=0) out vec4 o; uniform sampler2D src; uniform sampler2D glow; uniform sampler3D lut; uniform int what; uniform vec2 px; uniform float weight,expo,bloom,vig,grain; uniform int seed; uniform sampler2D guide,base; uniform float step_; uniform sampler2D folk; uniform int folks; uniform mat4 va,vb; uniform mat3 way; uniform vec3 eye; uniform vec2 open_,shift; uniform vec3 was; uniform float fresh; uniform float contrast,sat; uniform vec3 shade,sun;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z);}
void main(){
  if(what==0){o=texture(src,uv)*weight; return;}
  if(what==5){   // smear each point along the way it goes over the picture while the shutter is open for this pass
    vec2 z=vec2(textureSize(src,0)); float w=texture(guide,uv).w; vec2 q=(uv*2.-1.-shift)/open_; vec3 p=eye+normalize(way*vec3(q,-1))*(w>0.?w:500.);
    vec4 a=va*vec4(p,1),b=vb*vec4(p,1); vec2 v=a.w>.02&&b.w>.02?(b.xy/b.w-a.xy/a.w)*.5:vec2(0); float l=length(v*z); if(l>90.) v*=90./l; float n=clamp(ceil(l/1.5),1.,16.);
    vec4 s=vec4(0); for(float i=0.;i<n;i++) {vec4 a=texture(src,uv+v*((i+.5)/n-.5)); s+=any(isnan(a))||any(isinf(a))?vec4(0):a;} o=s/n*weight; return;}
  if(what==6){   // carry the shine over from the frame before: same spot of the same surface, kept inside what is seen round it now
    vec2 z=vec2(textureSize(src,0)); vec4 m=texture(src,uv),g=texture(guide,uv); o=m; if(m.a<.02||g.w<=0.) return;
    vec2 q=(uv*2.-1.)/open_; vec3 p=eye+normalize(way*vec3(q,-1))*g.w; vec4 a=va*vec4(p,1); if(a.w<.02) return; vec2 u=a.xy/a.w*.5+.5; if(any(lessThan(u,vec2(0)))||any(greaterThan(u,vec2(1)))) return;
    vec4 e=texture(glow,u); if(abs(e.w-distance(was,p))>.02*g.w+.004||dot(normalize(e.xyz+1e-6),normalize(g.xyz+1e-6))<.93) return;
    vec3 s=vec3(0),t=vec3(0); float n=0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){vec4 b=texture(src,uv+vec2(x,y)*1.5/z); if(b.a>.02){s+=b.rgb; t+=b.rgb*b.rgb; n+=1.;}} s/=n; t=sqrt(max(t/n-s*s,vec3(0)));
    vec3 old=clamp(texture(base,u).rgb,s-t*1.6,s+t*1.6); o.rgb=mix(old,m.rgb,clamp(max(fresh,(length((u-uv)*z)-6.)/18.),0.,1.)); return;}
  if(what==1){vec3 c=vec3(0); float w=0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){float k=exp(-float(x*x+y*y)*.4); c+=texture(src,uv+vec2(x,y)*px).rgb*k; w+=k;} o=vec4(c/w,1); return;}
  if(what==3){ivec2 q=ivec2(gl_FragCoord.xy),z=textureSize(src,0)-1; vec4 m=texelFetch(src,q,0),g=texelFetch(guide,q,0); if(m.a<.02){o=m; return;} vec3 gn=normalize(g.xyz+1e-6);
    if(step_<1.5){float t=0.,c=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) if(x!=0||y!=0){ivec2 j=clamp(q+ivec2(x,y),ivec2(0),z); vec4 a=texelFetch(src,j,0); if(a.a>.02){t+=dot(a.rgb,vec3(.33)); c+=1.;}}   // a lone bright dot is noise
      float l0=dot(m.rgb,vec3(.33)),cap=1.3*t/max(c,1.); if(c>2.&&l0>cap) m.rgb*=cap/l0;}
    vec4 s=vec4(0); float w=0.,l=dot(m.rgb,vec3(.33)); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ivec2 j=clamp(q+ivec2(vec2(x,y)*step_),ivec2(0),z); vec4 a=texelFetch(src,j,0),e=texelFetch(guide,j,0);
      float k=exp(-float(x*x+y*y)*.6-abs(e.w-g.w)*30./max(g.w,.1)-abs(dot(a.rgb,vec3(.33))-l)/(l*2.+.1))*pow(max(dot(normalize(e.xyz+1e-6),gn),0.),24.)*step(.02,a.a); k=x==0&&y==0?1.:k; s+=a*k; w+=k;} o=s/w; return;}
  if(what==4){o=vec4(texture(src,uv).rgb+texture(base,uv).rgb,1); return;}
  vec3 c=texture(src,uv).rgb; if(bloom>0.) c=mix(c,textureLod(glow,uv,0.).rgb,bloom);
  c*=exp2(expo); vec2 q=uv-.5; c*=1.-vig*smoothstep(.2,1.,dot(q,q)*2.); vec3 s=clamp((log2(max(c,vec3(1e-6)))+12.)/17.,0.,1.); c=texture(lut,(s*39.+.5)/40.).rgb;
  // the grade, on the place only: the people keep the colours they were drawn in
  float y=dot(c,vec3(.2126,.7152,.0722)); c*=mix(shade,sun,smoothstep(.08,.75,y)); c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,sat); vec3 t=clamp(c,0.,1.); c=mix(c,t*t*(3.-2.*t),contrast);
  if(folks>0){vec4 k=texture(folk,uv); c=c*(1.-clamp(k.a,0.,1.))+k.rgb;}
  float g=h(gl_FragCoord.xy+float(seed%97)*vec2(17.3,9.1))+h(gl_FragCoord.xy*1.31+float(seed%89)*vec2(7.7,13.9))-1.; c+=g*(grain*(.35+.65*(1.-abs(2.*c.g-1.)))+.5/255.); o=vec4(c,1);
}
