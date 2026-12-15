// Shared surface functions in cutaway coordinates. Z = 0 is the section plane.
uniform sampler3D noiseTex;
uniform sampler2D pores;
uniform vec4 stage; // narrative phase, seconds, fraction and injury class
uniform float mat;
float n(vec3 p){return textureLod(noiseTex,p,0.).r-.5;}
float rise(float x){return smoothstep(0.,1.,x);}
float bell(float x){return exp(-x*x);}
float injury(vec3 q){
 return length(vec2(q.x,(q.z+.55)*.68))+.21*n(q*.47)+.075*n(q*2.1)+.045*n(q*4.3);
}
float wrinkle(vec3 q){return .065*sin(1.34*q.x+.32*q.z)+.057*sin(q.x*2.17+q.z*.8)+.034*n(q*.9)+.029*n(q*2.5);}
float ridge(vec3 q){
 float k=stage.w,p=stage.x;
 q.y=0.;
 float y=1.04+wrinkle(q);
 float d=injury(q);
 if(k==2.) y+=(.58*bell(d*1.09)+.14*bell((d-1.02)*5.))*rise(p-.43);
 if(k==3.||k==4.) y-=.16*rise(1.8-d)*rise(p);
 if(k==5.) y-=(.26+1.35*rise(p-1.18))*rise((1.15-d)*1.9);
 if(k==6.||k==7.) y-=(.86-.52*rise(p*.56))*rise(1.76-d);
 if(k==8.) y-=.56*(1.-rise(p*.46))*rise(1.65-d);
 if(k==10.)y+=.27*rise(p)*bell(d/(.48+rise(p-1.8)*1.14))+.1*rise(p-1.75)*bell(d*.66);
 if(k==11.)y-=.6*rise((1.89-d)*1.7);
 if(k==12.||k==13.) y+= (k==12.?.25:.40)*rise(p-.56)*bell(length(vec2(q.x+.83,q.z))/.43);
 return y;
}
vec2 photoUV(vec3 q){return .5+vec2(q.x*.074,(q.z+2.)*.12);}
float skinTex(vec3 q){
 vec2 uv=photoUV(q);
 return textureLod(pores,uv,0.).g-.65;
}

