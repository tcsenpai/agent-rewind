/* Scenes (English). Timing in BARS (b0,b1): the engine multiplies by 240/bpm so cuts land on the music grid.
   All user-facing strings live in this file so a translation is a find/replace. D = data injected by build_html.py. */
const STR={credit:(d)=>`Music: “${d.music.title}” by ${d.music.artist} (${d.music.site}) · ${d.music.license}`};
function rowsScene(root,items,maxv,o={}){
  const box=el(root,'rows');const rs=items.map(it=>{
    const r=el(box,'row');el(r,'nm',it.n);const tr=el(r,'tr');const fl=el(tr,'fl');const v=el(r,'v','');return{r,fl,v,it}});
  return(lt,t0,step=.18,d=.9)=>rs.forEach((x,i)=>{const t=t0+i*step;pop(x.r,lt,t,.45,{y:0,x:-60});
    const p=eo(P(lt,t+.1,d));x.fl.style.width=(x.it.v/maxv*100*p)+'%';x.v.textContent=(o.f||fmt)(x.it.v*p)})}
function colsScene(root,items,maxv,o={}){
  const box=el(root,'cols');const cs=items.map(it=>{const c=el(box,'col');const vv=el(c,'vv','');const fl=el(c,'fl');el(c,'',it.n);return{c,fl,vv,it}});
  return(lt,t0,step=.12,d=.8)=>cs.forEach((x,i)=>{const t=t0+i*step;const p=eb(P(lt,t,d));x.fl.style.height=Math.max(0,x.it.v/maxv*250*p)+'px';x.vv.textContent=P(lt,t+.3,.3)>0?(o.f||fmt)(x.it.v):'';
    x.vv.style.opacity=P(lt,t+.3,.3);if(o.hi!=null&&i===o.hi)x.fl.style.filter='brightness(1.35) saturate(1.3)'})}
const N=(a,b)=>({n:a,v:b});
function typer(e,text,lt,t0,cps=22){const n=Math.floor(clamp((lt-t0)*cps,0,text.length));e.textContent=(lt<t0?'':text.slice(0,n))+((Math.floor(lt*2)%2==0||n<text.length)&&lt>=t0?'▌':'')}
function tilesRow(r,defs,size){const tl=el(r,'tiles');return defs.map(d=>{const x=el(tl,'tile');const n=el(x,'n','');n.style.fontSize=size||'56px';el(x,'l',d);return{x,n}})}
function revealTiles(items,lt,t00,gap=.45){items.forEach((it,i)=>{const t0=t00+i*gap;pop(it[0].x,lt,t0,.55,{y:50,s:.9});count(it[0].n,lt,t0,1.4,it[1],it[2])})}
function mkStat(p,n,l,sz){const x=el(p,'tile');const q=el(x,'n',n);q.style.fontSize=sz||'50px';el(x,'l',l);return x}
const MONTH={'04':'Apr','05':'May','06':'Jun','07':'Jul','08':'Aug','09':'Sep','10':'Oct','11':'Nov','12':'Dec'};
function credit(r,D){return el(r,'sub',STR.credit(D),{marginTop:'26px',fontSize:'21px',color:'#d0d0de'})}
const MONO='"JetBrains Mono","JetBrainsMono Nerd Font",monospace';

/* ---------------- HERMES ---------------- */
function hermesScenes(D){
 const H=D.H,S=[];
 S.push({b0:0,b1:4,hue:265,build(r){
   const e=el(r,'eyebrow','Hermes Rewind');const b=el(r,'huge','2026');const s=el(r,'sub',`April 1 → December 26 · ${H.days} days of one agent`);
   const g=el(r,'cap','A year of sessions, tool calls and late nights. By the agent that ran them.',{marginTop:'36px'});
   return(lt,pulse)=>{pop(e,lt,.2,.7);const p=eb(P(lt,.4,1.2));b.style.transform=`scale(${.6+.4*p}) translateY(${(1-p)*80}px)`;b.style.opacity=clamp(p*2);
     b.style.letterSpacing=(-.05+(1-eo(P(lt,.4,2)))*.08)+'em';b.style.textShadow=`0 0 ${40+pulse*60}px hsla(265,90%,60%,.55)`;pop(s,lt,1.6,.7);pop(g,lt,3.2,.8)}}});
 S.push({b0:4,b1:8,hue:200,build(r){
   const e=el(r,'eyebrow','Sessions');const n=el(r,'num','');
   const c=el(r,'cap',`<b>${fmtD(H.cron/H.sessions*100,0)}%</b> were cron jobs. You built an agent that works while you sleep.`,{marginTop:'14px'});
   const sp=el(r,'split');const a=el(sp,'',''),b=el(sp,'','');a.style.cssText='height:100%;background:linear-gradient(90deg,#3b82f6,#06b6d4);width:0';b.style.cssText='height:100%;background:#f5f5f7;width:0';
   const lg=el(r,'sub',`<span style="color:#38bdf8">■</span> ${fmt(H.cron)} scheduled &nbsp;&nbsp; <span style="color:#fff">■</span> ${fmt(H.human)} with a human`,{marginTop:'16px'});
   const j=el(r,'sub',`One single job ran <b style="color:#fff">${fmt(H.topjob)}</b> times.`,{marginTop:'6px'});
   return(lt,pulse)=>{pop(e,lt,.1,.5);count(n,lt,.2,2.2,H.sessions);n.style.transform=`scale(${1+pulse*.025})`;pop(c,lt,2.4,.7);
     const p=eo(P(lt,3,1.4));a.style.width=(H.cron/H.sessions*100*p)+'%';b.style.width=(H.human/H.sessions*100*p)+'%';pop(lg,lt,4,.6);pop(j,lt,5,.6)}}});
 S.push({b0:8,b1:12,hue:320,build(r){
   const e=el(r,'eyebrow','The volume');const t=el(r,'cap','This is how hard Hermes worked.',{marginBottom:'6px'});
   const a=tilesRow(r,['messages','tool calls','API calls'],'60px');const b=tilesRow(r,['tokens in','tokens out','tokens read from cache'],'50px');
   const it=[[a[0],H.msgs,fmt],[a[1],H.tools,fmt],[a[2],H.api,fmt],[b[0],H.tin,big],[b[1],H.tout,big],[b[2],H.cache,big]];
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);revealTiles(it,lt,.5)}}});
 S.push({b0:12,b1:16,hue:150,build(r){
   const e=el(r,'eyebrow','The toolbox');const t=el(r,'cap',`<b>terminal</b> alone is ${fmtD(H.toolsTop[0][1]/H.tools*100,0)}% of every tool call.`);
   const dr=rowsScene(r,H.toolsTop.slice(0,8).map(x=>N(x[0],x[1])),H.toolsTop[0][1]);
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.6,.22,1.2)}}});
 S.push({b0:16,b1:19,hue:35,build(r){
   const e=el(r,'eyebrow','Month by month');const t=el(r,'cap',`From <b>70</b> sessions in April to <b>${fmt(H.monthMax[1])}</b> in ${H.monthMax[0]}. May: radio silence.`);
   const ks=['04','05','06','07','08','09','10','11','12'];const items=ks.map(k=>N(MONTH[k],H.month[k]||0));const hi=items.findIndex(x=>x.v===H.monthMax[1]);
   const dr=colsScene(r,items,H.monthMax[1],{hi});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.5,.14,.9)}}});
 S.push({b0:19,b1:23,hue:230,build(r){
   const e=el(r,'eyebrow','When you talk to it');const t=el(r,'cap',`Peak at <b>${H.peakHour}:00</b>. At 3 AM: <b>nothing</b>. At 11 PM, still ${H.hour[23]||0}.`);
   const items=[];for(let h=0;h<24;h++)items.push(N(h%3==0?String(h).padStart(2,'0'):'',H.hour[h]||0));
   const dr=colsScene(r,items,Math.max(...items.map(x=>x.v)),{f:()=>''});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.5,.07,.8)}}});
 S.push({b0:23,b1:27,hue:10,build(r){
   const e=el(r,'eyebrow','The cast');const t=el(r,'cap',`Many models shared the year. <b>${H.models[0][0]}</b> led by sessions.`);
   const dr=rowsScene(r,H.models.slice(0,7).map(x=>N(x[0].replace(/^.*\//,''),x[1])),H.models[0][1]);
   const s=el(r,'sub',`<b style="color:#fff">${H.topOut[0]}</b> wrote the most: ${big(H.topOut[1])} tokens.`,{marginTop:'18px'});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.6,.2,1.2);pop(s,lt,3.4,.6)}}});
 S.push({b0:27,b1:31,hue:290,build(r){
   const e=el(r,'eyebrow','The conversations that stuck');const t=el(r,'cap','The longest sessions. The ones you moved into.');
   const cd=el(r,'cards');const cs=H.topics.map(x=>el(cd,'card',`<span>${x[0]}</span><small>${fmt(x[1])} messages</small>`));
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);cs.forEach((c,i)=>pop(c,lt,.7+i*.5,.5,{y:0,x:90}))}}});
 S.push({b0:31,b1:36,hue:175,build(r){
   const e=el(r,'eyebrow','Records');const tl=el(r,'tiles');
   const a=[mkStat(tl,H.topday[0],`busiest day: ${fmt(H.topday[1])} messages`),mkStat(tl,fmt(H.maxdays)+' days','longest-running session'),mkStat(tl,'$'+fmt(H.cost),'estimated bill for the year')];
   const tl2=el(r,'tiles');
   const all=[...a,mkStat(tl2,fmt(H.skills),'skill loads'),mkStat(tl2,fmt(H.subagents),'subagents spawned'),mkStat(tl2,big(H.reasoning),'reasoning tokens')];
   return lt=>{pop(e,lt,0,.4);all.forEach((x,i)=>pop(x,lt,.4+i*.5,.5,{y:40,s:.92}))}}});
 S.push({b0:36,b1:41,hue:265,build(r){
   const e=el(r,'eyebrow','Hermes Rewind 2026');const b=el(r,'huge','Thank you,<br>2026.');b.style.fontSize='140px';
   const s=el(r,'cap','2027 is a cron job. It repeats itself, but better.',{marginTop:'30px'});const cr=credit(r,D);
   return(lt,pulse,dur)=>{pop(e,lt,.1,.5);pop(b,lt,.5,1,{y:60});b.style.textShadow=`0 0 ${30+pulse*50}px hsla(265,90%,60%,.5)`;pop(s,lt,2.4,.8);pop(cr,lt,3.4,.8,{y:0});r.style.opacity=1-P(lt,dur-1.6,1.4)}}});
 return S}

/* ---------------- ALL AGENTS ---------------- */
function agentsScenes(D){
 const H=D.H,C=D.C,X=D.X,S=[];
 S.push({b0:0,b1:4,hue:265,build(r){
   const e=el(r,'eyebrow','Agents Rewind');const b=el(r,'huge','2026');
   const s=el(r,'sub','Hermes · Claude Code · Codex · and the cameo crew · across two machines');
   const g=el(r,'cap','Everything the agents did for you this year.',{marginTop:'34px'});
   return(lt,pulse)=>{pop(e,lt,.2,.7);const p=eb(P(lt,.4,1.2));b.style.transform=`scale(${.6+.4*p}) translateY(${(1-p)*80}px)`;b.style.opacity=clamp(p*2);b.style.textShadow=`0 0 ${40+pulse*60}px hsla(265,90%,60%,.55)`;pop(s,lt,1.6,.7);pop(g,lt,3.4,.8)}}});
 S.push({b0:4,b1:8,hue:200,build(r){
   const e=el(r,'eyebrow','The squad');const t=el(r,'cap','Who worked hardest, by tool calls.');
   const dr=rowsScene(r,[N('Claude Code',C.tool_total),N('Hermes',H.tools),N('Codex',X.tools)],C.tool_total);
   const sc=el(r,'sub','…plus cameos from Gemini CLI, OpenCode and Pi.',{marginTop:'-4px'});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.5,.5,1.4);pop(sc,lt,3.4,.6)}}});
 S.push({b0:8,b1:12,hue:320,build(r){
   const e=el(r,'eyebrow','The volume · all agents');const t=el(r,'cap','Together, this was the year.',{marginBottom:'6px'});
   const a=tilesRow(r,['assistant turns','tool calls','sessions'],'60px'),b=tilesRow(r,['tokens generated','files edited','tokens from cache'],'50px');
   const TT=C.tool_total+H.tools+X.tools,TS=C.sessions+H.sessions+X.sessions;
   const it=[[a[0],C.asst+H.api,fmt],[a[1],TT,fmt],[a[2],TS,fmt],[b[0],C.tok_out+H.tout,big],[b[1],C.edits,fmt],[b[2],C.cache_r+H.cache,big]];
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);revealTiles(it,lt,.5)}}});
 S.push({b0:12,b1:16,hue:150,build(r){
   const e=el(r,'eyebrow','How they work');const t=el(r,'cap',`<b>Bash</b> rules: ${fmt(C.tools.Bash)} commands. Reading (${fmt(C.tools.Read)}) beats editing (${fmt(C.tools.Edit)}).`);
   const dr=rowsScene(r,['Bash','Read','Edit','Write','SendMessage','Agent','ToolSearch'].map(k=>N(k,C.tools[k])),C.tools.Bash);
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.6,.22,1.2)}}});
 S.push({b0:16,b1:20,hue:35,build(r){
   const e=el(r,'eyebrow','Claude Code · prompts per month');const ks=['06','07','08','09','10','11','12'];
   const items=ks.map(k=>N(MONTH[k],C.month[k]||0));const mx=Math.max(...items.map(x=>x.v));
   const t=el(r,'cap',`June to December: prompts grew <b>${fmt(items[6].v/items[0].v)}×</b>. December alone: <b>${fmt(items[6].v)}</b>. And it isn't over.`);
   const dr=colsScene(r,items,mx,{hi:6});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.5,.2,1)}}});
 S.push({b0:20,b1:24,hue:230,build(r){
   const e=el(r,'eyebrow','Prime time');const hh=[];for(let h=0;h<24;h++)hh.push((C.hour[h]||0)+(H.hour[h]||0));
   const pk=hh.indexOf(Math.max(...hh));const we=C.wd[5]+C.wd[6],wd=[0,1,2,3,4].reduce((a,k)=>a+C.wd[k],0);
   const t=el(r,'cap',`Work happens <b>8 to 5</b>, peaking at <b>${pk}:00</b>. Weekends get only <b>${fmtD(we/(we+wd)*100,0)}%</b> of prompts.`);
   const dr=colsScene(r,hh.map((v,h)=>N(h%3==0?String(h).padStart(2,'0'):'',v)),Math.max(...hh),{f:()=>''});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.5,.07,.8)}}});
 S.push({b0:24,b1:28,hue:10,build(r){
   const e=el(r,'eyebrow','What they worked on');const tot=C.themes.reduce((a,x)=>a+x[1],0);
   const t=el(r,'cap',`<b>${fmtD(C.themes[0][1]/tot*100,0)}%</b> of Claude Code's turns went to one project: the day job.`);
   const dr=rowsScene(r,C.themes.map(x=>N(x[0],x[1])),C.themes[0][1]);
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.6,.22,1.3)}}});
 S.push({b0:28,b1:32,hue:290,build(r){
   const e=el(r,'eyebrow','The models');const tt=C.fam.reduce((a,x)=>a+x[1],0);
   const t=el(r,'cap',`The <b>${C.fam[0][0]}</b> family: ${fmtD(C.fam[0][1]/tt*100,0)}% of Claude Code turns.`);
   const items=C.models.slice(0,6).map(x=>N(x[0].replace('claude-','').replace('-20251001',''),x[1]));
   const dr=rowsScene(r,items,items[0].v);const s=el(r,'sub','On Hermes: mimo, deepseek, sonnet, minimax, kimi. A polyglot agent.',{marginTop:'16px'});
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.6,.2,1.2);pop(s,lt,3.2,.6)}}});
 S.push({b0:32,b1:35,hue:175,build(r){
   const e=el(r,'eyebrow','What they wrote');const t=el(r,'cap',`<b>${fmt(C.edits)}</b> file edits. Favourite language: <b>TypeScript</b>.`);
   const lg={'.ts':'TypeScript','.md':'Markdown','.py':'Python','.sh':'Shell','.html':'HTML','.js':'JavaScript','.rs':'Rust','.sql':'SQL'};
   const items=C.langsTop.slice(0,8).map(x=>N(lg[x[0]]||x[0],x[1]));const dr=rowsScene(r,items,items[0].v);
   return lt=>{pop(e,lt,0,.4);pop(t,lt,.2,.5);dr(lt,.5,.16,1)}}});
 S.push({b0:35,b1:39,hue:100,build(r){
   const e=el(r,'eyebrow','Records');const tl=el(r,'tiles');
   const a=mkStat(tl,'Dec 1',`record day: ${fmt(C.topdays[0][1])} Claude Code prompts`),b=mkStat(tl,fmt(C.sub),'subagent messages'),c=mkStat(tl,fmt(C.tools.Agent),'times an agent spawned another');
   const tl2=el(r,'tiles');const d=mkStat(tl2,'$'+fmt(H.cost),'estimated Hermes bill'),f=mkStat(tl2,fmt(H.cron),'cron sessions, working while you sleep'),g=mkStat(tl2,big(C.cache_r),'tokens read from cache (Claude Code)');
   const all=[a,b,c,d,f,g];return lt=>{pop(e,lt,0,.4);all.forEach((x,i)=>pop(x,lt,.3+i*.45,.45,{y:40,s:.92}))}}});
 S.push({b0:39,b1:44,hue:265,build(r){
   const e=el(r,'eyebrow','Agents Rewind 2026');const b=el(r,'huge','See you<br>in 2027.');b.style.fontSize='140px';
   const s=el(r,'cap',"Agents don't take holidays. You, a bit more.",{marginTop:'30px'});const cr=credit(r,D);
   return(lt,pulse,dur)=>{pop(e,lt,.1,.5);pop(b,lt,.5,1,{y:60});b.style.textShadow=`0 0 ${30+pulse*50}px hsla(265,90%,60%,.5)`;pop(s,lt,2.4,.8);pop(cr,lt,3.4,.8,{y:0});r.style.opacity=1-P(lt,dur-1.6,1.4)}}});
 return S}

/* ---------------- COMBINED (daily.dev cut, ~60s) ---------------- */
function comboScenes(D){
 const H=D.H,C=D.C,X=D.X,S=[];const TT=C.tool_total+H.tools+X.tools,TS=C.sessions+H.sessions+X.sessions,TO=C.tok_out+H.tout;
 const TURNS=C.asst+H.api,CACHE=C.cache_r+H.cache;
 S.push({b0:0,b1:3,hue:150,build(r){
   const t=el(r,'cap','',{fontFamily:MONO,fontSize:'40px',color:'#7CFFB2',maxWidth:'1100px',lineHeight:'1.5'});
   const b=el(r,'huge',String(D.year||2026));b.style.fontSize='150px';const s=el(r,'sub','Agents Rewind · '+(D.agentNames||['Claude Code']).join(' + '),{marginTop:'8px'});
   return lt=>{typer(t,'$ agents --rewind --year '+(D.year||2026),lt,.1,26);const p=eb(P(lt,1.7,.8));b.style.opacity=clamp(p*2);b.style.transform=`scale(${.7+.3*p})`;pop(s,lt,2.3,.6)}}});
 S.push({b0:3,b1:6,hue:200,build(r){
   const e=el(r,'eyebrow','One developer');const n=el(r,'num','');n.style.fontSize='140px';
   const c=el(r,'cap','agent sessions. <b>'+(D.agentCount||3)+' agent'+((D.agentCount||3)>1?'s':'')+'.</b> '+(D.machines||2)+' machine'+((D.machines||2)>1?'s':'')+'. <b>'+D.series.filter(x=>x[1]+x[2]>0).length+' active days</b>.',{marginTop:'8px'});
   return(lt,pulse)=>{pop(e,lt,0,.4);count(n,lt,.2,2,TS);n.style.transform=`scale(${1+pulse*.02})`;pop(c,lt,2.2,.6)}}});
 S.push({b0:6,b1:9,hue:320,build(r){
   const e=el(r,'eyebrow','The year in numbers');const a=tilesRow(r,['assistant turns','tool calls','tokens generated'],'62px');
   const it=[[a[0],TURNS,fmt],[a[1],TT,fmt],[a[2],TO,big]];const s=el(r,'sub',`and ${big(CACHE)} tokens read back from cache.`,{marginTop:'26px'});
   return lt=>{pop(e,lt,0,.4);revealTiles(it,lt,.3,.4);pop(s,lt,2.4,.6)}}});
 S.push({b0:9,b1:12,hue:35,build(r){
   const per=D.shellEvery||Math.round(86400/(C.tools.Bash/D.ccDays));
   const e=el(r,'eyebrow','Shell, all day');const n=el(r,'cap',`One shell command every <b>${per} seconds</b>. Around the clock.`);
   const ch=el(r,'chips');const cs=C.bashTop.map(x=>el(ch,'chip',`<span style="font-family:monospace;color:#7CFFB2">$</span> ${x[0]} <small style="color:#b0b0c4">×${fmt(x[1])}</small>`));
   return lt=>{pop(e,lt,0,.4);pop(n,lt,.2,.6);cs.forEach((c,i)=>pop(c,lt,.9+i*.2,.4,{y:20,s:.85}))}}});
 S.push({b0:12,b1:16,hue:350,build(r){
   const e=el(r,'eyebrow','The year as a heartbeat');const NS='http://www.w3.org/2000/svg';const svg=document.createElementNS(NS,'svg');svg.setAttribute('viewBox','0 0 1100 280');svg.style.cssText='width:1100px;height:280px;margin-top:6px;overflow:visible';r.appendChild(svg);
   const ser=D.series.map(x=>x[1]+x[2]);const mx=Math.max(...ser);const n=ser.length;
   const path=document.createElementNS(NS,'path');['fill:none','stroke:hsl(350 90% 65%)','stroke-width:3','stroke-linejoin:round'].forEach(s=>{const[k,v]=s.split(':');path.style[k]=v});svg.appendChild(path);
   const dot=document.createElementNS(NS,'circle');dot.setAttribute('fill','#fff');svg.appendChild(dot);
   const MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];D.series.forEach((sv,i)=>{if(sv[0].slice(8)==='01'){const tx=document.createElementNS(NS,'text');tx.setAttribute('x',i/(n-1)*1100);tx.setAttribute('y',296);tx.setAttribute('fill','#c0c0d4');tx.setAttribute('font-size','20');tx.textContent=MN[+sv[0].slice(5,7)-1];svg.appendChild(tx)}});svg.setAttribute('viewBox','0 0 1100 310');svg.style.height='310px';
   const pk=ser.indexOf(mx);const lab=el(r,'cap',`Peak: <b>${D.series[pk][0].slice(5).replace('-','/')}</b> · ${fmt(mx)} prompts in a day. Quiet weeks, then everything at once.`,{marginTop:'10px'});
   return(lt,pulse,dur)=>{pop(e,lt,0,.4);const p=eo(P(lt,.3,dur-1.6));const k=Math.max(2,Math.floor(p*n));let d='';
     for(let i=0;i<k;i++){const x=i/(n-1)*1100,y=270-Math.sqrt(ser[i]/mx)*250;d+=(i?'L':'M')+x.toFixed(1)+' '+y.toFixed(1)}
     path.setAttribute('d',d);const i=k-1;dot.setAttribute('cx',i/(n-1)*1100);dot.setAttribute('cy',270-Math.sqrt(ser[i]/mx)*250);dot.setAttribute('r',7+pulse*6);pop(lab,lt,dur-1.8,.6)}}});
 S.push({b0:16,b1:19,hue:290,build(r){
   const e=el(r,'eyebrow','Scale check');const books=Math.round(TO/780000);const wiki=Math.round(CACHE/6e9);
   const a=el(r,'num','');a.style.fontSize='110px';const ac=el(r,'cap',`copies of <b>War and Peace</b>: that's the text they generated (≈${big(TO)} tokens).`);
   const b=el(r,'num','',{marginTop:'14px'});b.style.fontSize='90px';const bc=el(r,'cap',`the size of <b>English Wikipedia</b>: what they re-read from cache (≈${big(CACHE)} tokens).`);
   return lt=>{pop(e,lt,0,.4);count(a,lt,.2,1.6,books,v=>'≈ '+fmt(v));pop(ac,lt,1,.5);count(b,lt,1.8,1.6,wiki,v=>'≈ '+fmt(v)+'×');pop(bc,lt,2.6,.5)}}});
 S.push({b0:19,b1:22,hue:260,build(r){
   const e=el(r,'eyebrow','Claude Code turns by model family · file edits by language');const two=el(r,'two');const L=el(two,''),R=el(two,'');
   const d1=rowsScene(L,C.fam.map(x=>N(x[0],x[1])),C.fam[0][1]);
   const lg={'.ts':'TypeScript','.md':'Markdown','.py':'Python','.sh':'Shell','.html':'HTML'};
   const d2=rowsScene(R,C.langsTop.slice(0,5).map(x=>N(lg[x[0]]||x[0],x[1])),C.langsTop[0][1]);
   [...r.querySelectorAll('.nm')].forEach(x=>x.style.width='170px');[...r.querySelectorAll('.v')].forEach(x=>{x.style.width='90px';x.style.fontSize='20px'});
   return lt=>{pop(e,lt,0,.4);d1(lt,.4,.15,.9);d2(lt,.6,.15,.9)}}});
 S.push({b0:22,b1:25,hue:330,build(r){
   const e=el(r,'eyebrow','Your agent archetype');const card=el(r,'tile');card.style.cssText+=';padding:44px 52px;border-radius:36px;background:linear-gradient(135deg,rgba(255,255,255,.1),rgba(255,255,255,.03));flex:none';
   const a=D.archetype;const t=el(card,'huge',a.name);t.style.fontSize='86px';t.style.letterSpacing='-.03em';
   el(card,'cap',a.line,{marginTop:'18px'});const ch=el(card,'chips');const cs=a.proof.map(x=>el(ch,'chip',x));
   return lt=>{pop(e,lt,0,.4);pop(card,lt,.3,.7,{y:60,s:.92});cs.forEach((c,i)=>pop(c,lt,1.2+i*.25,.4,{y:20,s:.85}))}}});
 if(D.askedFun&&D.askedFun.length)S.push({b0:25,b1:28,hue:200,build(r){
   const e=el(r,'eyebrow','Things I actually asked');const cd=el(r,'cards');const cs=D.askedFun.map(x=>el(cd,'card',`<span>${x}</span>`));
   return lt=>{pop(e,lt,0,.4);cs.forEach((c,i)=>pop(c,lt,.4+i*.35,.45,{y:0,x:90}))}}});
 S.push({b0:28,b1:31,hue:100,build(r){
   const e=el(r,'eyebrow','Records');const R=D.recordTiles||[];const tl=el(r,'tiles'),tl2=el(r,'tiles');
   const all=R.map((x,i)=>mkStat(i<3?tl:tl2,x[0],x[1]));return lt=>{pop(e,lt,0,.4);all.forEach((x,i)=>pop(x,lt,.2+i*.3,.4,{y:40,s:.92}))}}});
 S.push({b0:31,b1:35,hue:150,build(r){
   const t=el(r,'cap','',{fontFamily:MONO,fontSize:'40px',color:'#7CFFB2',maxWidth:'1100px',lineHeight:'1.6',whiteSpace:'pre'});
   const s=el(r,'sub',`Make your own → ${D.repo}`,{marginTop:'20px',color:'#fff',fontSize:'30px'});const cr=credit(r,D);
   return(lt,pulse,dur)=>{typer(t,'$ echo "see you in 2027"\nsee you in 2027\n$',lt,.1,18);pop(s,lt,2.3,.6);pop(cr,lt,2.9,.6,{y:0});r.style.opacity=1-P(lt,dur-1.2,1)}}});
 return S}

/* Re-time scenes back-to-back (b0/b1 in bars) when a scene was skipped. */
function compact(S){let b=0;S.forEach(x=>{const d=x.b1-x.b0;x.b0=b;x.b1=b+d;b+=d});return S}
