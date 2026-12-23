#version 330
// Ink characters: their painted colours reach the screen almost unchanged. The scene only tints them.
in vec2 U;in vec3 P;out vec4 frag;uniform sampler2D pic;uniform sampler2DShadow still;uniform mat4 lvS;
uniform vec3 eye,inSun,inShade,fogCol,right;uniform float fogK;uniform vec2 key;
#if LAMPS
uniform vec4 lampP[LAMPS];uniform vec3 lampC[LAMPS];
#endif
void main(){
 vec4 t=texture(pic,U);if(t.a<.02)discard;t.rgb/=t.a;
#if defined(SHADOW)
 if(t.a<.5)discard;
#else
#ifdef SOLID
 if(t.a<.985)discard;
#else
 if(t.a>=.985)discard;
#endif
 vec3 q=(lvS*vec4(P+(eye-P)*.02,1.)).xyz*.5+.5;float s=1.;
 if(all(lessThan(abs(q-.5),vec3(.499)))){s=0.;const float r=1.6/4096.;for(int i=0;i<4;i++)s+=.25*texture(still,q+vec3(i<2?-r:r,(i&1)==0?-r:r,0.));}
 vec3 l=mix(inShade,inSun*(1.+.05*dot(U*2.-1.,key)),s);
#if LAMPS
 for(int i=0;i<LAMPS;i++){vec3 u=lampP[i].xyz-P;float d2=dot(u,u);l+=lampC[i]*.16/(.6+d2)*max(0.,1.-d2*lampP[i].w);}
#endif
 float z=length(eye-P);
 vec3 c=mix(t.rgb*l,fogCol,1.-exp(-fogK*max(0.,z-6.)));
 
#ifdef SOLID
 frag=vec4(clamp(c,0.,1.),clamp(log2(z*8.)/13.,0.,1.));
#else
 frag=vec4(clamp(c,0.,1.)*t.a,t.a);
#endif
#endif
}
