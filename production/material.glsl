in vec3 color,norm,pos;
in float glow;
out vec4 pixel;
#ifndef BALLS
in vec3 base;
in vec3 world;
#endif
void main(){
 vec3 N=normalize(norm), P=pos;
 vec3 tint=color;
 float spec=.20,rough=32.,sss=.18;
 #ifdef BALLS
 float h=1.-dot(uv,uv);if(h<0.) discard;
 N=vec3(uv,sqrt(h)); P+=N*r;
 gl_FragDepth=.5-.02*P.z/(1.-P.z/20.);
 #else
 vec3 q=world;
 vec3 tex=texture(noiseTex,q*.52).rgb-.5;
 float fine=n(q*2.); float grain=n(q*5.); float p=stage.x,k=stage.w;
 if(N.z<0.)N=-N;
 vec3 bump=.14*(texture(noiseTex,q*1.47).rgb-.5)+.19*(texture(noiseTex,q*4.7).rgb-.5);
 if(mat==11.) {
   if(q.y>.61+.066*sin(q.x*6.))discard;
   if(k>=3.&&k<=11.&&abs(q.x)<(k==5.?.89:1.34)+.15*tex.r&&q.y> (k==3.?-.74:-1.57)) discard;
 }
 if(mat==21. && q.y<1.33 && q.y>-.42)tint=mix(tint,vec3(.779,.21,.135),rise((p-2.51)*3.));
 if(mat==1.||mat==2.){
   float y=ridge(vec3(q.x,0,q.z))-q.y;
   float d=injury(vec3(q.x,0,q.z));
   float h=.345+.091*sin(q.x*9.+.54*sin(q.x*12.))+tex.x*.164+fine*.053;
   float depth=2.67+.12*sin(q.x*3.1)+tex.y*.34;
   float c=n(vec3(q.x*.13,q.y*1.45+tex.r*.37,q.z*.48));
   float collagen=n(vec3(q.x*.38,q.y*4.6+tex.r*.41+tex.g*.18,q.z*.4));
   tint=mix(vec3(.90,.47,.41),vec3(1.,.78,.64),clamp(.52+tex.r*.68+c*.32+collagen*.42,0.,1.));
   tint+=.086*grain+.075*fine;
   tint*=1.-.13*bell((y-h-.09)*6.);
   if(y>depth)tint=mix(tint,vec3(.87,.515,.235),rise((y-depth)*4.));
   vec3 epi=mix(vec3(.52,.20,.19),vec3(.90,.58,.42),rise((h-y)*4.));
   epi+=.091*grain+.052*fine+.062*sin(y*48.+tex.x*3.);
   tint=mix(tint,epi,rise((h-y)*32.));
   if(mat==1.){
    float v=skinTex(q);
    vec2 uv=photoUV(q);
    vec3 ph=texture(pores,uv).rgb;
    tint=mix(ph*vec3(.98,.85,.78),vec3(.83,.495,.34),.29)+vec3(.06,.051,.044)*fine;
    float dx=skinTex(q+vec3(.018,0,0))-v, dz=skinTex(q+vec3(0,0,.018))-v;
    bump+=vec3(-dx,0.,-dz)*1.7;
    spec=.15+v*.24;rough=24.;
   }
   if(k>=1.&&k<=4.){
     float penetration=(k==1.?h-.02:k==2.?1.16:k==3.?2.08:2.96)*(.42+.58*rise(p*1.2));
     float width=1.62+.19*tex.y+.08*fine;
     float depthMask=penetration*sqrt(max(0.,1.-pow(min(d/width,1.),2.)));
     float affected=rise((depthMask-y+.028)*13.)*rise((width-d)*5.);
     vec3 burn=vec3(.84,.20,.15);
     if(k==2.){burn=mix(vec3(.77,.165,.139),vec3(1.,.726,.416),rise((.62-y)*9.)*rise(p-.5)*rise((1.19-d)*4.));spec+=.65*affected;rough=66.;}
     if(k==3.)burn=mix(vec3(.66,.25,.216),vec3(.96,.738,.575),rise((.52-y)*2.+tex.x*.42));
     if(k==4.){burn=mix(vec3(.34,.145,.118),vec3(.694,.38,.228),rise(y*.6+tex.x*.4));spec*=.4;}
     if(k>2.)burn+=.093*c+.086*collagen;
     tint=mix(tint,burn*(1.+tex.r*.25+grain*.15+fine*.11+collagen*.14),affected*.89);
   }
   if(k>=5.&&k<=11.){
     float v=(k==5.?1.04:k==9.?.72:k==10.?.64+1.11*rise(p-1.6):1.52);
     float m=rise((v-d)*5.+tex.x*.45)*rise((2.48-abs(q.y-.99))*2.);
     vec3 repair=vec3(.65,.205,.168);
     if(k==5.) m*=rise((p-1.)*2.+.14);
     if(k==6.||k==7.||k==11.)repair=vec3(.747,.288,.26);
     if(k==8.)repair=mix(vec3(.48,.201,.129),vec3(.858,.458,.39),rise(y*4.+p-2.8));
     if(k==9.)repair=mix(vec3(.87,.455,.401),vec3(.99,.77,.645),rise(p*.58));
     if(k==10.)repair=vec3(.76,.36,.33);
     tint=mix(tint,repair*(1.+tex.y*.21+grain*.2+c*.14),m*.88);
   }
   if(k==13.)tint=mix(tint,vec3(.76,.133,.106),.66*rise(p-.98)*bell(length(vec2(q.x+.83,q.z))/.56)*rise((1.-y)*3.));
 }else if(mat==12.){
   tint=vec3(.98,.633,.323);spec=.54;rough=59.;bump*=.25;
 }else if(mat==3.){
   tint*=1.+fine*.16+grain*.13+tex.b*.26;spec=.155;rough=24.;
 }else if(mat==4.||mat==25.||mat==26.){
   spec=.38;rough=57.;sss=.26;
   tint*=1.+tex.r*.21+.16*grain;
 }else if(mat==5.){
   float h=abs(N.z);
   tint=mix(vec3(.36,.211,.147),vec3(.857,.613,.496),pow(h,.78));
   tint=mix(tint,vec3(.74,.90,.99),.85*pow(1.-h,2.5));
   spec=.84;rough=115.;sss=.05;bump*=.044;
 }else if(mat==6.){
   tint*=1.+.21*fine+.15*tex.r;spec=.42;rough=84.;
   bump*=.44;
 }else if(mat==7.){
   float a=skinTex(q);
   tint*=1.+.49*a+.17*tex.r+.07*grain;
   spec=.16;rough=20.;
 }else if(mat==8.){
   float cut=bell((q.x-.54+3.65*rise((p-.37)/3.1))/.078);
   tint+=.048*n(q*vec3(.04,1.,4.));
   tint=mix(tint,vec3(1.,.90,.79),rise((-2.47-q.x)*9.)*.86);
   tint=mix(tint,vec3(.988,.88,.819),rise((q.x-1.07+.80*sqrt(max(0.,1.-q.z*q.z/2.25)))*15.)*.77);
   if(k==16.)tint*=1.-.32*cut;
   bump*=.143;spec=.38;rough=75.;
 }else if(mat==9.){
   tint*=.94+.11*sin(q.x*77.+tex.x)+.19*grain+tex.b*.16;
   spec=.163;
 }else if(mat==10.){
   tint*=1.+.22*tex.x+.19*grain;
   spec=.12;
 }else{
   tint*=1.+tex.x*.17+fine*.18+grain*.13;
 }
 N=normalize(N+bump);
 #endif
 vec3 L=normalize(vec3(-.39,.76,.53)),V=normalize(vec3(0.,0.,20.)-P);
 vec3 H=normalize(L+V);
 float d=dot(N,L),rim=pow(1.-max(0.,dot(N,V)),3.);
 vec3 c=tint*(vec3(.60,.50,.47)+vec3(.55,.595,.62)*max(0.,d*.9+.1));
 c+=vec3(1.,.46,.29)*sss*pow(max(0.,1.-abs(d+.12)),2.)*tint;
 c+=vec3(.75,.87,1.)*pow(max(dot(N,normalize(vec3(.6,.79,-.1))),0.),5.)*.153;
 c+=vec3(1.,.98,.95)*spec*(.79*pow(max(0.,dot(H,N)),rough)+.2*pow(max(0.,dot(H,N)),rough*.23));
 c+=vec3(.91,.85,.79)*rim*.17;
 #ifndef BALLS
 if(mat==5.){
  vec3 r=reflect(-V,N);
  c+=vec3(.9,1.,1.)*.69*smoothstep(.88,.93,dot(r,normalize(vec3(.74,.62,-.17))))+.26*bell((r.y+.52)*14.);
 }
 #endif
 pixel=vec4(mix(c,tint*1.09,glow),glow);
}

