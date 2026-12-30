import * as T from './three.js';
const E=i=>document.getElementById(i),cv=E('c'),dpr=devicePixelRatio;
const gl=new T.WebGLRenderer({canvas:cv,alpha:true,antialias:true,preserveDrawingBuffer:true,premultipliedAlpha:true});
gl.setPixelRatio(dpr);gl.setSize(1080,1920,false);gl.outputColorSpace=T.LinearSRGBColorSpace;gl.sortObjects=true;
const F=POSE.f,cam=new T.PerspectiveCamera(2*Math.atan(960/F)*180/Math.PI,1080/1920,2,3000),sc=new T.Scene();
const px=1260/63,ruido=`float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}`;
const U={luz:{value:0},tempo:{value:0},brilho:{value:0}};
// fundo de fumaca, na cor da propria carta
const fundo=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{t:U.tempo,a:{value:0},forca:{value:1},c:{value:new T.Vector2(.5,.45)}},
 vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,1.,1.);}',
 fragmentShader:ruido+`varying vec2 u;uniform float t,a,forca;uniform vec2 c;void main(){vec2 p=vec2(u.x,u.y*1.78)*2.1;vec2 q=vec2(fbm(p+vec2(t*.10,-t*.16)),fbm(p+vec2(4.,t*.12)));float f=fbm(p+q*2.1+vec2(0,-t*.2));
 float d=length((u-c)*vec2(1.,1.35));vec3 col=mix(vec3(.065,.04,.10),vec3(.46,.29,.62),smoothstep(.38,.85,f)*forca*(1.05-d));col+=vec3(.36,.22,.44)*exp(-d*d*7.)*.55*forca;col*=1.-.35*smoothstep(.5,1.,d);
 col+=(h(gl_FragCoord.xy)-.5)/255.;gl_FragColor=vec4(col*a,a);}`}));fundo.renderOrder=-9;fundo.frustumCulled=false;fundo.material.premultipliedAlpha=true;fundo.material.blending=T.CustomBlending;fundo.material.blendSrc=T.OneFactor;fundo.material.blendDst=T.OneMinusSrcAlphaFactor;sc.add(fundo);
const carta=new T.Group();sc.add(carta);
// material: foto do produto + reflexo de duas luzes compridas que passam conforme ele gira
const mat=(map,o={})=>new T.ShaderMaterial({transparent:true,uniforms:{m:{value:map},luz:U.luz,brilho:{value:o.brilho??1},op:{value:1},esf:{value:0}},side:T.DoubleSide,
 vertexShader:'varying vec2 u;varying vec3 N,P;void main(){u=uv;N=normalize(normalMatrix*normal);vec4 q=modelViewMatrix*vec4(position,1.);P=q.xyz;gl_Position=projectionMatrix*q;}',
 fragmentShader:`varying vec2 u;varying vec3 N,P;uniform sampler2D m;uniform float luz,brilho,op,esf;void main(){vec4 c=texture2D(m,u);if(c.a*op<.01)discard;vec3 k=normalize(N),v=normalize(-P);if(dot(k,v)<0.)k=-k;vec3 r=reflect(-v,k);
 float difu=.60+.52*max(dot(k,normalize(vec3(-.35,.55,.8))),0.);float x=r.x*.9+r.y*.42;float f1=smoothstep(.13,.0,abs(x-.42)),f2=smoothstep(.05,.0,abs(x-.62));float fr=pow(1.-max(dot(k,v),0.),3.);
 vec3 s=c.rgb*mix(1.,difu,luz)+luz*brilho*(vec3(1.,.97,.9)*(f1*.30+f2*.22)+vec3(.75,.6,1.)*fr*.4);gl_FragColor=vec4(s,c.a*op);}`});
const tex=async(n,c)=>{const im=new Image();im.src=n;await im.decode();const t=new T.Texture(im);t.anisotropy=gl.capabilities.getMaxAnisotropy();t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true;return t};
const plano=(w,h,m,x=0,y=0,ord=0)=>{const o=new T.Mesh(new T.PlaneGeometry(w,h),m);o.position.set(x,y,0);o.renderOrder=ord;carta.add(o);return o};
const sombraTex=(w,h,r,b)=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.filter=`blur(${b}px)`;g.fillStyle='#1a0d28';g.beginPath();r?g.ellipse(128,128,86,86,0,0,7):g.rect(42,42,172,172);g.fill();return new T.CanvasTexture(c)};
let L={};
async function monta(){
 const [tc,tb,tt,te,tg]=await Promise.all(['t_carta.png','t_base.png','t_texto.png','t_cena.png','t_gastly.png'].map(n=>tex(n)));
 // espessura: papel claro nas bordas
 const s=new T.Shape(),w=31.3,h=43.8,r=2.8;s.moveTo(-w+r,-h);s.lineTo(w-r,-h);s.absarc(w-r,-h+r,r,-Math.PI/2,0);s.lineTo(w,h-r);s.absarc(w-r,h-r,r,0,Math.PI/2);s.lineTo(-w+r,h);s.absarc(-w+r,h-r,r,Math.PI/2,Math.PI);s.lineTo(-w,-h+r);s.absarc(-w+r,-h+r,r,Math.PI,1.5*Math.PI);
 L.papel=new T.Mesh(new T.ExtrudeGeometry(s,{depth:.45,bevelEnabled:false,curveSegments:10}),new T.MeshBasicMaterial({color:0xcfc4b0}));L.papel.position.z=-.5;L.papel.renderOrder=0;carta.add(L.papel);
 L.carta=plano(63,88,mat(tc),0,0,1);L.base=plano(63,88,mat(tb),0,0,1);
 const cx=(124+1136)/2/px-31.5,cy=44-(200+928)/2/px,gx=630/px-31.5,gy=44-566/px;
 L.sc=plano(1012/px*1.49,728/px*1.49,new T.MeshBasicMaterial({map:sombraTex(1,1,0,16),transparent:true,depthWrite:false}),cx,cy,2);
 L.cena=plano(1012/px,728/px,mat(te),cx,cy,3);
 L.sg=plano(20*1.49,20*1.49,new T.MeshBasicMaterial({map:sombraTex(1,1,1,18),transparent:true,depthWrite:false}),gx,gy,4);
 L.texto=plano(63,88,mat(tt,{brilho:.25}),0,0,5);
 // gastly: disco que ganha volume
 const g=new T.PlaneGeometry(22,22,72,72);L.g0=g.attributes.position.array.slice();L.gastly=new T.Mesh(g,mat(tg,{brilho:.7}));L.gastly.position.set(gx,gy,0);L.gastly.renderOrder=6;carta.add(L.gastly);L.gy=gy;L.gx=gx;
}
let volAnt=-1;function volume(v){if(v==volAnt)return;volAnt=v;const a=L.gastly.geometry.attributes.position,g=L.g0;for(let i=0;i<a.count;i++){const x=g[i*3],y=g[i*3+1],d=Math.min(1,(x*x+y*y)/(9.75*9.75));a.array[i*3+2]=v*8*Math.sqrt(1-d)}a.needsUpdate=true;L.gastly.geometry.computeVertexNormals()}
// posicoes-chave da carta: tempo, x, y, distancia, giro x, y, z (graus)
const R=new T.Matrix4().set(...POSE.R.flatMap(l=>[...l,0]),0,0,0,1),q0=new T.Quaternion().setFromRotationMatrix(R),eu=(x,y,z)=>new T.Quaternion().setFromEuler(new T.Euler(x*Math.PI/180,y*Math.PI/180,z*Math.PI/180,'YXZ'));
const D=l=>F*63/l;// distancia para a carta ter l pixels de largura
const K=[[0,...POSE.t,q0],[2.3,...POSE.t,q0],
 [3.4,0,-14,-D(690),eu(-6,32,3)],[5.9,0,-14.5,-D(730),eu(4,-26,-2)],
 [7.2,-4,-22,-D(1650),eu(10,14,-5)],[9.0,5,-17,-D(1800),eu(-4,-10,3)],
 [10.0,1,-15,-D(690),eu(-6,-32,4)],[13.9,-1,-15,-D(710),eu(5,34,-3)],
 [14.8,0,-14.5,-D(700),eu(0,4,0)],[16.6,0,-14.5,-D(730),eu(-2,-5,0)],[18.3,0,-10,-D(860),eu(0,0,0)]];
const sv=x=>x*x*x*(x*(6*x-15)+10);
function pose(t){let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],k=sv(fase(t,a[0],b[0]));carta.position.set(mix(a[1],b[1],k),mix(a[2],b[2],k),mix(a[3],b[3],k));carta.quaternion.slerpQuaternions(a[4],b[4],k)}
function desenha(t){
 U.tempo.value=t;const sai0=suave(fase(t,2.3,3.3));U.luz.value=sai0;
 E('mundo').style.transform=t<3.4?`scale(${1+.05*sv(fase(t,0,2.3))*(1-sai0)})`:'none';
 E('f1').style.opacity=t<2.3?1:1-fase(t,2.3,2.45);E('f0').style.filter=E('f1').style.filter=sai0>0?`blur(${sai0*26}px)`:'none';E('f0').style.visibility=E('f1').style.visibility=t<3.4?'visible':'hidden';
 fundo.material.uniforms.a.value=suave(fase(t,2.45,3.4));fundo.material.uniforms.forca.value=1+.5*suave(fase(t,15,18));
 E('veu').style.opacity=t<2.6?.95:t<6?mix(.95,0,fase(t,2.6,3.4)):t<9.6?.9*suave(fase(t,6,6.8))*(1-suave(fase(t,9,9.6))):0;
 let ex=0,fuga=0,vol=0;
 if(t<18.35){pose(t);ex=mola(fase(t,9.8,10.7))*(1-suave(fase(t,13.6,14.5)));if(t<9.8)ex=0;
  fuga=fase(t,15.9,18.3);vol=Math.max(ex,suave(fase(t,15.4,16.2)))}
 else{const u=t-18.35,b=Mov.batida(t,120,.022);carta.position.set(0,-15+Math.sin(u*1.4)*.8,-D(700*b)-40*(1-sai(fase(u,0,.9))));carta.quaternion.copy(eu(-5+3*Math.sin(u*1.1),mix(-34,16,sai(fase(u,0,4.5))),-3+u*.6));}
 const sep=ex>1e-3||vol>1e-3;L.carta.visible=!sep;for(const n of['base','cena','texto','gastly','sc','sg'])L[n].visible=sep;
 const e=Math.max(ex,0);L.base.position.z=0;L.cena.position.z=.03+12*e;L.texto.position.z=.05+5.5*e;
 const kf=fuga*fuga*fuga,tremor=t>15.4&&t<16.6?Math.sin(t*46)*.28*fase(t,15.4,15.9)*(1-fase(t,16.2,16.6)):0;
 L.gastly.position.set(mix(L.gx+tremor,-carta.position.x,suave(fuga)),mix(L.gy,-carta.position.y+3.4,sv(fuga)),.08+27*e+3*suave(fase(t,15.4,16.1))+(-carta.position.z-12)*kf);volume(Math.max(vol,0));
 L.gastly.rotation.set(0,.25*Math.sin(fuga*9)*(1-fuga),.12*Math.sin(fuga*7));
 L.sc.position.z=.02;L.sc.material.opacity=.62*Math.min(1,e*1.4);L.sg.position.z=L.cena.position.z+.02;L.sg.material.opacity=.7*Math.min(1,e+suave(fase(t,15.4,16)))*(1-fase(t,16.8,17.8));L.sg.position.x=L.gx+1.6*e;L.sg.position.y=L.gy-2*e;
 E("escuro").style.opacity=t<18.35?fase(t,18.1,18.24):1-fase(t,18.35,18.7);
 gl.render(sc,cam)}
window.VIRADA=3;window.BPM=120;
window.pronto=(async()=>{await Promise.all([...document.fonts].map(f=>f.load()));await monta();
 preparar([{id:'s1',de:0,ate:2.6},{id:'s2',de:3,ate:6,acentos:[3.5]},{id:'s3',de:6.5,ate:9.5,acentos:[8]},{id:'s4',de:10,ate:14,acentos:[12]},{id:'s5',de:14.5,ate:18.35,acentos:[16]},{id:'s6',de:18.5,ate:23,entra:'corte'}]);
 await window.pronto;const q=window.quadro;window.quadro=async t=>{await q(t);desenha(t)};await quadro(0)})();
