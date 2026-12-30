// Motor dos oito movimentos. Tudo depende so do tempo t (segundos): o mesmo t sempre gera o mesmo quadro.
const lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,k)=>a+(b-a)*k,fase=(t,a,b)=>lim((t-a)/(b-a));
const sai=x=>1-(1-x)**4,suave=x=>x<.5?8*x**4:1-(-2*x+2)**4/2,mola=x=>1+2.2*(x-1)**3+1.2*(x-1)**2;
const W=1080,H=1920;
document.body.insertAdjacentHTML('beforeend','<svg width="0" height="0" style="position:absolute"><filter id="borrao" x="-60%" width="220%" y="-5%" height="110%"><feGaussianBlur id="borraoV" stdDeviation="0 0"/></filter><filter id="derrete" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur id="derreteV" stdDeviation="0"/><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 22 -9"/></filter></svg>');
const _=i=>document.getElementById(i);
const Mov={
 // k de 0 a 1. x,y: ponto de interesse no elemento (0 a 1)
 macro(el,k,{x=.5,y=.5,zoom=3,giro=0}={}){const e=suave(k),w=el.offsetWidth,h=el.offsetHeight,z=mix(1,zoom,e);
  const cx=el.offsetLeft+w/2,cy=el.offsetTop+h/2;
  el.style.transformOrigin=`${x*100}% ${y*100}%`;
  el.style.transform=`translate(${(W/2-(cx+(x-.5)*w))*e}px,${(H*.55-(cy+(y-.5)*h))*e}px) scale(${z}) rotate(${giro*e}deg)`},
 // el tem filhos .camada; cada um recebe a propria perspectiva, com o centro de el como eixo
 explosao(el,k,{dist=130,rx=48,rz=-24,escala=.74}={}){const W0=el.offsetWidth,H0=el.offsetHeight,fundo=e=>e.offsetHeight>=H0*.9;
  // o fundo fica embaixo e o que esta mais no alto da tela sobe mais, para nada se amontoar
  const c=[...el.querySelectorAll('.camada')].sort((a,b)=>fundo(b)-fundo(a)||b.offsetTop-a.offsetTop);
  c.forEach((e,i)=>{e.style.zIndex=i;e.style.transformOrigin=`${W0/2-e.offsetLeft}px ${H0/2-e.offsetTop}px`;
   e.style.transform=`perspective(2600px) scale(${mix(1,escala,k)}) rotateX(${rx*k}deg) rotateZ(${rz*k}deg) translateZ(${(i-(c.length-1)/2)*dist*k}px)`})},
 orbita(el,k,{graus=70,inclina=6,escala=1}={}){el.parentElement.style.perspective='1900px';
  el.style.transform=`scale(${escala}) rotateX(${inclina*Math.sin(k*Math.PI)}deg) rotateY(${mix(-graus/2,graus/2,k)}deg)`},
 // lista de elementos sobrepostos; troca em cada instante de "trocas"
 chicote(els,t,trocas,{dur=.34,lado=-1}={}){let v=0;els.forEach((e,i)=>{const a=i?trocas[i-1]:-9,b=trocas[i]??1e9;
   const en=suave(fase(t,a-dur/2,a+dur/2)),ex=suave(fase(t,b-dur/2,b+dur/2)),x=(ex-(1-en))*lado*W*1.25;
   e.style.visibility=en>0&&ex<1?'inherit':'hidden';e.style.transform=`translateX(${x}px)`;
   for(const c of[a,b])v=Math.max(v,Math.sin(Math.PI*fase(t,c-dur/2,c+dur/2)))});
  _('borraoV').setAttribute('stdDeviation',`${v*70} 0`);els[0].parentElement.style.filter=v>.01?'url(#borrao)':'none'},
 // duas formas com fundo transparente dentro de el
 metamorfose(el,k,{forca=34}={}){const[a,b]=el.children,m=Math.sin(Math.PI*k),e=suave(k);
  a.style.opacity=lim((1-e)*1.7);b.style.opacity=lim(e*1.7);a.style.transform=`scale(${mix(1,.86,e)})`;b.style.transform=`scale(${mix(.86,1,e)})`;
  _('derreteV').setAttribute('stdDeviation',m*forca);el.style.filter=m>.02?'url(#derrete)':'none'},
 // cima some conforme a luz desce; linha e a barra de luz
 raiox(cima,linha,k){const e=suave(k)*100;cima.style.clipPath=`inset(${e}% 0 0 0)`;linha.style.top=`${e}%`;linha.style.opacity=k>0&&k<1?1:0},
 batida(t,bpm=120,forca=.05){const p=60/bpm;return 1+forca*Math.exp(-((t%p+p)%p)*9)}
};
// entradas de cena: recorte da cena nova. w0,h0,cy: vao inicial do tunel
const arco=(cx,cy,w,h)=>`M${cx-w/2} ${cy+h/2}V${cy-h/2+w/2}A${w/2} ${w/2} 0 0 1 ${cx+w/2} ${cy-h/2+w/2}V${cy+h/2}Z`;
const Entra={janela:(k,o)=>arco(540,mix(o.cy||1000,960,k),mix(o.w0||10,2700,k),mix(o.h0||14,3780,k)),
 porta:k=>{const h=2500*k;return`M0 1920V${2460-h}A540 540 0 0 1 1080 ${2460-h}V1920Z`},
 circulo:(k,o)=>{const r=2300*k,y=o.cy||1920;return`M${540-r} ${y}a${r} ${r} 0 1 0 ${2*r} 0a${r} ${r} 0 1 0 ${-2*r} 0Z`},
 lado:k=>`M${1080-1240*k} 0H1080V1920H${1080-1240*k+160}Z`};
function preparar(CENAS){
 const linhas=[];
 CENAS.forEach((c,i)=>{c.el=_(c.id);c.el.classList.add('cena');c.el.style.zIndex=i;
  c.el.querySelectorAll('.t').forEach(t=>{const de=+(t.dataset.de||c.de),ate=+(t.dataset.ate||c.ate);t.de=de;t.ate=ate;t.sai='ate'in t.dataset;
   linhas.push({texto:t.innerText.replace(/\s+/g,' ').trim(),de,ate,cena:c.id});
   const anda=n=>[...n.childNodes].forEach(x=>{if(x.nodeType!=3)return anda(x);const f=document.createDocumentFragment();x.textContent.split(/(\s+)/).forEach(w=>{if(!w.trim())return f.append(w&&' ');const o=document.createElement('span');o.className='w';const s=document.createElement('span');s.textContent=w;o.append(s);f.append(o)});x.replaceWith(f)});
   anda(t);t.ws=[...t.querySelectorAll('.w>span')]})});
 window.ROTEIRO={dur:Math.max(...CENAS.map(c=>c.ate)),bpm:window.BPM||120,cortes:CENAS.slice(1).map(c=>c.de),acentos:CENAS.flatMap(c=>c.acentos||[]),virada:window.VIRADA??CENAS[1]?.de??0,fim:CENAS.at(-1).de,textos:linhas};
 window.quadro=async t=>{const esp=[];
  CENAS.forEach((c,i)=>{const d=c.dur??(c.entra&&c.entra!='corte'?.55:0),a=c.de-d*.75,b=c.ate+(CENAS[i+1]?(CENAS[i+1].dur??.55)*.3:9),on=t>=a-1e-4&&t<b;
   c.el.style.visibility=on?'visible':'hidden';if(!on)return;
   const k=d?suave(fase(t,a,a+d)):1;let o=1;
   if(c.entra=='tunel'){c.el.style.clipPath=k<1?`path('${Entra.janela(Math.max(k,.001),c)}')`:'none';const p=CENAS[i-1].el;p.style.transformOrigin=`540px ${c.cy||1000}px`;p.style.transform=`scale(${1+k*5})`}
   else c.el.style.clipPath=k<1&&Entra[c.entra]?`path('${Entra[c.entra](Math.max(k,.001),c)}')`:'none';
   if(CENAS[i+1]?.entra!='tunel')c.el.style.transform='none';
   c.el.querySelectorAll('.t').forEach(e=>{const de=i||e.de?e.de+.05:-2;e.style.visibility=t>=de&&t<e.ate+(e.sai?0:9)?'inherit':'hidden';
    e.ws.forEach((w,j)=>{const x=sai(fase(t,de+j*.05,de+.4+j*.05)),s=e.sai?fase(t,e.ate-.16,e.ate)**2:0;w.style.transform=`translateY(${(1-x)*118-s*118}%)`})});
   c.el.querySelectorAll('[data-quadros]').forEach(m=>{const n=Math.round(mix(+m.dataset.de,+m.dataset.ate,fase(t,a,c.ate))),s=`${m.dataset.quadros}/${String(n).padStart(3,'0')}.jpg`;if(m.getAttribute('src')!=s){m.src=s;esp.push(m.decode())}});
   c.anima?.(t,fase(t,c.de,c.ate),c.el)});
  await Promise.all(esp)};
 window.pronto=(async()=>{await document.fonts.ready;await quadro(0);await Promise.all([...document.fonts].map(f=>f.load().catch(()=>{console.error('fonte nao carregou: '+f.family)})));await Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))})();
}
