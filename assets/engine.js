/* Rewind engine: deterministic timeline, seekable (for video capture) and audio-driven (for playback). */
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const eo=x=>1-Math.pow(1-x,3);
const eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const eb=x=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const P=(lt,t0,d)=>clamp((lt-t0)/d);
const fmt=n=>Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,',');
const fmtD=(n,d=1)=>n.toFixed(d);
const big=n=>n>=1e9?fmtD(n/1e9)+' B':n>=1e6?fmtD(n/1e6)+' M':n>=1e4?fmtD(n/1e3,0)+' k':fmt(n);
function el(parent,cls,html,css){const e=document.createElement('div');e.className=cls||'';if(html!=null)e.innerHTML=html;if(css)Object.assign(e.style,css);parent.appendChild(e);return e}
function pop(e,lt,t0,d=.6,o={}){const p=P(lt,t0,d),q=eo(p);e.style.opacity=clamp(p*3);
  const s=o.s==null?1:1-(1-o.s)*(1-q);
  e.style.transform=`translate(${(o.x||0)*(1-q)}px,${(o.y==null?40:o.y)*(1-q)}px) scale(${s})`}
function count(e,lt,t0,d,val,f=fmt){const p=eo(P(lt,t0,d));e.textContent=f(val*p)}

const ENG={scenes:[],bpm:120,T:0};
function setup(cfg){
  Object.assign(ENG,cfg);ENG.bar=240/cfg.bpm;ENG.scenes.forEach(s=>{if(s.b0!=null){s.t0=s.b0*ENG.bar;s.t1=s.b1*ENG.bar}});ENG.total=ENG.scenes[ENG.scenes.length-1].t1;
  const stage=document.getElementById('stage');
  ENG.stage=stage;
  ENG.blobs=[el(stage,'blob b1'),el(stage,'blob b2')];
  el(stage,'grid');
  ENG.scenes.forEach(s=>{s.root=el(stage,'scene');s.root.style.display='none';s.draw=s.build(s.root,s)||(()=>{})});
  ENG.wipe=el(stage,'wipe');
  ENG.hud=el(stage,'hud',`<span class="hl">${cfg.label}</span><span class="hr" id="clock"></span>`);
  ENG.prog=el(stage,'prog');ENG.progf=el(ENG.prog,'progf');
  const fit=()=>{const k=Math.min(innerWidth/1280,innerHeight/720);stage.style.transform=`translate(-50%,-50%) scale(${k})`};
  addEventListener('resize',fit);fit();
}
function render(T){
  ENG.T=T;const beat=60/ENG.bpm;const ph=(T%beat)/beat,pulse=Math.exp(-ph*5);
  let cur=null;
  ENG.scenes.forEach((s,i)=>{
    const vis=T>=s.t0+(i?0.22:0)&&T<s.t1+0.22;
    s.root.style.display=vis?'flex':'none';
    if(vis){const lt=T-s.t0-(i?0.22:0);s.draw(lt,pulse,s.t1-s.t0);cur=s}
  });
  if(cur){const st=ENG.stage.style;st.setProperty('--h',cur.hue);}
  const b1=ENG.blobs[0].style,b2=ENG.blobs[1].style;
  b1.transform=`translate(${Math.sin(T*.35)*140}px,${Math.cos(T*.27)*80}px) scale(${1+pulse*.12})`;
  b2.transform=`translate(${Math.cos(T*.31)*160}px,${Math.sin(T*.22)*90}px) scale(${1+pulse*.08})`;
  // wipe: sweep at each scene start
  let w=-1;
  ENG.scenes.forEach((s,i)=>{if(!i)return;const q=(T-(s.t0-0.12))/0.62;if(q>=0&&q<=1)w=q});
  const wp=ENG.wipe.style;
  if(w<0){wp.display='none'}else{wp.display='block';const e=eio(w);wp.transform=`translateX(${-110+e*220}%) skewX(-12deg)`}
  ENG.progf.style.width=(T/ENG.total*100)+'%';
  const cl=document.getElementById('clock');if(cl)cl.textContent=ENG.clock||'REWIND';
}
window.seek=t=>{render(t);return true};
function start(){
  const q=new URLSearchParams(location.search);
  if(q.get('cap')){document.body.classList.add('cap');render(0);window.CAP_READY=true;return}
  const audio=document.getElementById('aud');
  const ov=document.getElementById('ov');
  const loop=()=>{render(audio.currentTime);if(!audio.ended&&!audio.paused)requestAnimationFrame(loop);else if(audio.ended){ov.style.display='flex';ov.querySelector('b').textContent='↻ Rivedi'}};
  render(0);
  ov.onclick=()=>{ov.style.display='none';audio.currentTime=0;audio.play();requestAnimationFrame(loop)};
  ENG.prog.onclick=e=>{const r=ENG.prog.getBoundingClientRect();audio.currentTime=(e.clientX-r.left)/r.width*ENG.total;if(audio.paused){audio.play();requestAnimationFrame(loop)}};
  addEventListener('keydown',e=>{if(e.code==='Space'){e.preventDefault();audio.paused?(audio.play(),requestAnimationFrame(loop)):audio.pause()}});
}
