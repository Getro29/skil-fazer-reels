// node renderizar.cjs PASTA --prova [t1,t2,...] | --video [--4k] [--limpo]
const fs=require('fs'),path=require('path'),os=require('os'),{execFileSync}=require('child_process');
let chromium;try{({chromium}=require('playwright'))}catch{console.error('Falta o Playwright: npm i playwright');process.exit(1)}
const arg=process.argv.slice(2),pasta=path.resolve(arg[0]||'.'),tem=x=>arg.includes(x),FF=process.env.FFMPEG||'ffmpeg',FPS=30;
const ff=a=>execFileSync(FF,['-v','error','-y',...a.map(String)],{stdio:['ignore','inherit','inherit']});
(async()=>{
 const nav=await chromium.launch({args:['--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],...(process.env.CHROME?{executablePath:process.env.CHROME}:{})});
 const erros=new Set(),abre=async dsf=>{const p=await nav.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:dsf});
  p.on('pageerror',e=>erros.add(e.message));p.on('console',m=>m.type()=='error'&&erros.add(m.text()));p.on('requestfailed',r=>erros.add('nao carregou: '+r.url()));
  await p.goto(require('url').pathToFileURL(path.join(pasta,'index.html')).href);await p.evaluate(()=>window.pronto);return p};
 const p=await abre(tem('--prova')?.5:tem('--4k')?2:1),R=await p.evaluate(()=>window.ROTEIRO);
 fs.writeFileSync(path.join(pasta,'roteiro.json'),JSON.stringify(R,null,1));
 let avisos=0;for(const x of R.textos){const n=x.texto.split(' ').filter(Boolean).length,min=1+.35*n,d=x.ate-x.de;
  if(d<min-.01){avisos++;console.log(`AVISO leitura: "${x.texto}" fica ${d.toFixed(1)}s; precisa de ${min.toFixed(1)}s`)}
  if(n>8){avisos++;console.log(`AVISO texto longo (${n} palavras): "${x.texto}"`)}}
 if(tem('--prova')){const d=path.join(pasta,'prova');fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d);
  const l=arg[arg.indexOf('--prova')+1],ts=/^[\d.,]+$/.test(l||'')?l.split(',').map(Number):Array.from({length:Math.ceil(R.dur*2)},(_,i)=>i/2+.1);
  let i=0;for(const t of ts){await p.evaluate(t=>quadro(t),t);await p.screenshot({path:path.join(d,String(i++).padStart(3,'0')+'.png')})}
  ff(['-i',path.join(d,'%03d.png'),'-vf',`scale=270:-2,tile=10x${Math.ceil(ts.length/10)}:padding=6`,'-frames:v',1,path.join(pasta,'prova.jpg')]);console.log('prova.jpg:',ts.length,'quadros')}
 if(tem('--video')){const q=path.join(pasta,tem('--4k')?'quadros-4k':'quadros');if(tem('--limpo'))fs.rmSync(q,{recursive:true,force:true});fs.mkdirSync(q,{recursive:true});
  const N=Math.round(R.dur*FPS),n=Math.min(4,Math.max(1,os.cpus().length));let prox=0;
  const trab=async pg=>{for(let i;(i=prox++)<N;){const a=path.join(q,String(i).padStart(5,'0')+'.jpg');if(fs.existsSync(a))continue;await pg.evaluate(t=>quadro(t),i/FPS);fs.writeFileSync(a+'.tmp',await pg.screenshot({type:'jpeg',quality:95}));fs.renameSync(a+'.tmp',a)}};
  await Promise.all([p,...await Promise.all(Array.from({length:n-1},()=>abre(tem('--4k')?2:1)))].map(trab));
  const som=path.join(pasta,'trilha.wav'),s=fs.existsSync(som),out=path.join(pasta,tem('--4k')?'reel-4k.mp4':'reel.mp4');if(!s)console.log('AVISO sem trilha.wav: video mudo');
  ff(['-framerate',FPS,'-i',path.join(q,'%05d.jpg'),...(s?['-i',som,'-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-c:a','aac','-b:a','256k']:[]),'-frames:v',N,'-t',R.dur,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf',17,'-maxrate',tem('--4k')?'45M':'20M','-bufsize',tem('--4k')?'90M':'40M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart',out]);
  ff(['-i',out,'-vf',`fps=2,scale=200:-2,tile=12x${Math.ceil(R.dur*2/12)}:padding=4`,'-frames:v',1,path.join(pasta,'folha-final.jpg')]);console.log('pronto:',out,R.dur+'s',N,'quadros')}
 erros.forEach(e=>console.log('ERRO',e));if(!avisos)console.log('leitura ok');await nav.close();process.exit(erros.size?1:0)})();
