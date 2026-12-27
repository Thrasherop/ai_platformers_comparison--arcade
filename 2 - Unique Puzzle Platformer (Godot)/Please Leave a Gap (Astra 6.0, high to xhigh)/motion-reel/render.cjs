/* NERD THINGZ / Ideas into worlds. Deterministic 15-second motion system. */
const {createCanvas,GlobalFonts}=require(process.env.CANVAS_PATH||'@napi-rs/canvas');
const fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const DIR=__dirname,W=1920,H=1080,FPS=60,DURATION=15;
GlobalFonts.registerFromPath('C:/Windows/Fonts/arialbd.ttf','Display');
GlobalFonts.registerFromPath('C:/Windows/Fonts/consola.ttf','Mono');
GlobalFonts.registerFromPath('C:/Windows/Fonts/impact.ttf','Condensed');
const canvas=createCanvas(W,H),g=canvas.getContext('2d');
const C={ink:'#101419',paper:'#ecece4',cyan:'#52f5d1',yellow:'#e4ff42',gray:'#747c81',blue:'#2549ee'};
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t;
const ease=x=>1-Math.pow(1-clamp(x),4),smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
const pop=x=>{x=clamp(x)-1;return 1+2.70158*x*x*x+1.70158*x*x};
const rand=n=>{const a=Math.sin(n*127.1+311.7)*43758.5453;return a-Math.floor(a)};
function line(points,color,width=2,closed=false){g.beginPath();points.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));if(closed)g.closePath();g.strokeStyle=color;g.lineWidth=width;g.stroke();}
function poly(points,color){g.beginPath();points.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.closePath();g.fillStyle=color;g.fill();}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function circle(x,y,r,c){g.beginPath();g.arc(x,y,Math.max(.01,r),0,Math.PI*2);g.fillStyle=c;g.fill()}
function text(s,x,y,size,color=C.paper,opts={}){g.save();g.translate(x,y);if(opts.rotate)g.rotate(opts.rotate);g.scale(opts.sx||1,opts.sy||1);g.font=`${size}px ${opts.font||'Display'}`;g.textBaseline='alphabetic';g.textAlign=opts.align||'left';if(opts.stroke){g.lineWidth=opts.stroke;g.strokeStyle=color;g.strokeText(s,0,0)}else{g.fillStyle=color;g.fillText(s,0,0)}g.restore()}
function label(s,x,y,c=C.gray){text(s,x,y,22,c,{font:'Mono'})}
function fitted(s,x,y,size,maxW,c=C.paper,opts={}){g.font=`${size}px ${opts.font||'Display'}`;text(s,x,y,size,c,{...opts,sx:Math.min(1,maxW/g.measureText(s).width)});}
function withClip(x,y,w,h,fn){g.save();g.beginPath();g.rect(x,y,w,h);g.clip();fn();g.restore()}
function cross(x,y,s=9,c=C.gray){line([[x-s,y],[x+s,y]],c);line([[x,y-s],[x,y+s]],c)}
function grid(t,color='#252a2e',spacing=90){g.globalAlpha=.6;for(let x=-spacing;x<W+spacing;x+=spacing)line([[x+(t*14)%spacing,0],[x+(t*14)%spacing,H]],color,1);for(let y=0;y<H;y+=spacing)line([[0,y],[W,y]],color,1);g.globalAlpha=1;}
function footer(t,chapter,c=C.gray){label('NT / EXPERIMENTAL PLAY',70,1015,c);label(chapter,810,1015,c);label(`${Math.floor(t).toString().padStart(2,'0')}:${Math.floor(t*60%60).toString().padStart(2,'0')} / 00:15`,1605,1015,c);rect(70,1044,1780,2,c);rect(70,1043,1780*t/15,4,C.cyan)}
function rotate(p,a,b,c=0){let [x,y,z]=p;[x,z]=[x*Math.cos(a)+z*Math.sin(a),-x*Math.sin(a)+z*Math.cos(a)];[y,z]=[y*Math.cos(b)-z*Math.sin(b),y*Math.sin(b)+z*Math.cos(b)];return [x*Math.cos(c)-y*Math.sin(c),x*Math.sin(c)+y*Math.cos(c),z]}
function project(p,cx,cy,scale){const k=4.7/(4.7+p[2]);return[cx+p[0]*scale*k,cy+p[1]*scale*k]}
function mesh(t,cx,cy,scale,kind=0){let faces=[];const nu=kind===0?72:60,nv=kind===0?20:24;
 for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){
  let ps=[];for(const [du,dv] of [[0,0],[1,0],[1,1],[0,1]]){let u=(i+du)/nu*Math.PI*2,v=(j+dv)/nv*Math.PI*2;
   let radius=1.03+.11*Math.cos(u*3+t*1.7),tube=kind===0?.36:.26;
   let p=[(radius+tube*Math.cos(v))*Math.cos(u),(radius+tube*Math.cos(v))*Math.sin(u),tube*Math.sin(v)+.14*Math.sin(u*3+t)];
   if(kind===1)p=[p[0],p[1],p[2]+.55*Math.sin(u*2+t*.7)];ps.push(rotate(p,t*.45+.3,.85+Math.sin(t*.4)*.3,t*.12));}
  const a=ps[0],b=ps[1],d=ps[3],u=b.map((v,k)=>v-a[k]),v=d.map((v,k)=>v-a[k]);let n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],len=Math.hypot(...n);n=n.map(v=>v/len);const light=clamp(.25+Math.abs(n[0]*-.3+n[1]*-.6+n[2]*-.7)*.55+Math.pow(Math.abs(n[2]),20)*.7);
  const band=.5+.5*Math.sin((i/nu*8+j/nv*2)*Math.PI);const shade=clamp(light*.9+band*.12);let color=kind===0?`rgb(${Math.floor(40+140*shade)},${Math.floor(80+175*shade)},${Math.floor(75+160*shade)})`:`rgb(${Math.floor(70+165*shade)},${Math.floor(90+160*shade)},${Math.floor(20+60*shade)})`;
  faces.push({ps,z:ps.reduce((a,p)=>a+p[2],0)/4,color});
 }faces.sort((a,b)=>b.z-a.z);for(const f of faces){const pts=f.ps.map(p=>project(p,cx,cy,scale));poly(pts,f.color);line([...pts,pts[0]],f.color,.7)}
}
function cube(x,y,s,t,color=C.cyan,alpha=1){let ps=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(p=>rotate(p,t*.3,.48,.08));const idx=[[0,1,2,3],[4,5,6,7],[0,1,5,4],[2,3,7,6],[1,2,6,5],[0,3,7,4]];g.globalAlpha=alpha;idx.map((f,i)=>({f,i,z:f.reduce((a,k)=>a+ps[k][2],0)})).sort((a,b)=>b.z-a.z).forEach(({f,i})=>{const pts=f.map(k=>project(ps[k],x,y,s));poly(pts,['#18292b','#5be5c6','#a8fff0','#254340','#288678','#397f73'][i]);line([...pts,pts[0]],color,1.5)});g.globalAlpha=1}
function ball(x,y,r,c=C.cyan){g.save();g.shadowColor=c;g.shadowBlur=r*.35;const gr=g.createRadialGradient(x-r*.32,y-r*.4,0,x,y,r);gr.addColorStop(0,'#ffffff');gr.addColorStop(.2,c);gr.addColorStop(.72,'#219e94');gr.addColorStop(1,'#123b3c');g.fillStyle=gr;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore()}
function intro(t){rect(0,0,W,H,C.ink);grid(t);const e=ease(t/.7);label('A MIND IN CONSTANT MOTION',74,110,C.cyan);label('PERSONAL INTERESTS / VOL. 01',1440,110,C.paper);
 for(let i=0;i<5;i++){g.globalAlpha=.13;fitted('NERD',76-i*13,492-i*17,390,1180,C.cyan,{stroke:2});}g.globalAlpha=1;
 withClip(60,170,1260,730,()=>{fitted('NERD',74,lerp(690,496,e),390,1160,C.paper);fitted('THINGZ',76,lerp(1100,815,ease((t-.12)/.72)),320,1160,C.paper)});
 mesh(t*1.5,1480,545,265*pop(t/.8));
 g.save();g.translate(1320,825);g.rotate(-.09);rect(0,0,493,64,C.yellow);text('IDEAS INTO WORLDS',26,43,29,C.ink,{font:'Mono'});g.restore();
 let pulse=Math.exp(-((t*2.4)%1)*8);circle(79,922,6+4*pulse,C.cyan);label('GAME WORLDS  /  CREATIVE CODE  /  CURIOSITY',103,930,C.paper);footer(t,'01 / IGNITION');
 if(t<.18){rect(0,0,W,H,C.ink);const r=ease(t/.18)*210;circle(W/2,H/2,r,C.cyan);cross(W/2,H/2,35,C.ink)}
}
function build(t,local){rect(0,0,W,H,C.paper);grid(t,'#cbd0c9',120);label('01 / THE BUILDER',70,110,C.ink);label('THINK IT. MAKE IT.',1510,110,C.ink);
 const e=ease(local/.65);withClip(55,145,1120,715,()=>{fitted('MAKE',64,lerp(590,430,e),290,1020,C.ink);fitted('IT REAL.',66,lerp(1050,710,ease((local-.12)/.7)),268,1080,C.ink)});
 rect(72,780,760*ease((local-.35)/.5),4,C.ink);label('FROM A LINE OF CODE',74,837,C.ink);label('TO A WORLD YOU CAN ENTER.',74,875,C.ink);
 const cx=1430,cy=510;
 for(let i=0;i<22;i++){let angle=i*2.39996+local*.18,r=160+Math.sqrt(i)*47;let x=cx+Math.cos(angle)*r,y=cy+Math.sin(angle)*r*.86;let ee=pop((local-i*.018)/.75);cube(lerp(cx,x,ee),lerp(cy,y,ee),24+rand(i)*18,t+i*.1,C.ink,.6)}
 cube(cx,cy,145*(.7+.3*e),t*1.8,C.ink);label('x: imagination',1260,886,C.ink);label('y: possibility',1260,921,C.ink);footer(t,'02 / CONSTRUCTION',C.ink);
}
function tile(x,y,w,h,depth,top=C.paper){poly([[x,y],[x+w,y],[x+w+depth,y-depth*.52],[x+depth,y-depth*.52]],top);poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],'#344346');poly([[x+w,y],[x+w+depth,y-depth*.52],[x+w+depth,y+h-depth*.52],[x+w,y+h]],'#60766e');}
function play(t,l){rect(0,0,W,H,C.ink);label('02 / THE PLAYER',70,110,C.cyan);label('GODOT / SPATIAL PUZZLES',1450,110,C.paper);const e=ease(l/.6);
 text('PLAY',70-80*(1-e),350,270,C.paper);text('WITH POSSIBILITY.',79,421,48,C.cyan);
 // An impossible path writes itself into a playable world.
 g.save();g.translate(-l*85,10);for(let i=0;i<12;i++){let x=100+i*213,y=740+Math.sin(i*1.5)*100;let u=pop((l-i*.04)/.65);tile(x,y+(1-u)*550,157,220,62,i%3===0?C.cyan:C.paper);cross(x+70,y-35,7,C.yellow);}
 let p=l/2.5*6,idx=Math.floor(p),f=p-idx;let x=100+idx*213+70+f*213,y=740+lerp(Math.sin(idx*1.5),Math.sin((idx+1)*1.5),f)*100-60-Math.sin(f*Math.PI)*175;
 for(let i=1;i<9;i++){g.globalAlpha=(1-i/9)*.15;circle(x-i*16,y+i*3,33-i,C.cyan);}g.globalAlpha=1;ball(x,y,40);g.restore();
 for(let i=0;i<10;i++){let x=980+i*72,y=220+Math.sin(i*.65+l*2)*45;g.save();g.translate(x,y);g.rotate(l+i*.2);g.strokeStyle=C.yellow;g.lineWidth=2;g.strokeRect(-13,-13,26,26);g.restore()}
 label('RULES ARE JUST',1200,432,C.paper);label('ANOTHER DESIGN MATERIAL.',1200,465,C.paper);footer(t,'03 / EXPLORATION');
}
function create(t,l){rect(0,0,W,H,C.cyan);label('03 / THE EXPERIMENTER',70,110,C.ink);label('FOLLOW THE WHAT IF.',1480,110,C.ink);const e=ease(l/.55);
 g.save();g.globalAlpha=.18;for(let i=0;i<7;i++){text('WHAT IF?',W/2,230+i*140-l*40,190,C.ink,{align:'center',stroke:2})}g.restore();
 mesh(t*1.15,980,520,320*pop(l/.6),1);
 g.save();g.translate(120,640);g.rotate(-.06);rect(0,0,630*e,126,C.ink);withClip(0,0,630,126,()=>text('WHAT IF?',25,100+140*(1-e),102,C.paper));g.restore();
 g.save();g.translate(1120,765);g.rotate(.06);rect(0,0,690,78,C.yellow);text('BECOMES WHAT\'S NEXT.',24,52,38,C.ink);g.restore();
 cross(120,200,24,C.ink);cross(1800,900,24,C.ink);label('ITERATE / REMIX / REPEAT',72,929,C.ink);footer(t,'04 / TRANSFORMATION',C.ink);
}
function breakGrid(t,l){rect(0,0,W,H,C.ink);const pulse=Math.exp(-((l*2.4)%1)*9);const e=ease(l/.45);
 g.save();g.translate(W/2,H/2);g.rotate(-.12+Math.sin(l*1.4)*.055);g.scale(1+.035*pulse,1+.035*pulse);
 for(let i=0;i<15;i++){let s=130+i*112+((l*230)%112);g.strokeStyle=i%3===0?C.cyan:'#293234';g.lineWidth=i%3===0?3:1;g.strokeRect(-s,-s*.65,s*2,s*1.3)}g.restore();
 label('NO SINGLE BOX CAN HOLD A CURIOUS MIND.',70,110,C.cyan);
 const words=[['BREAK',322,0],['THE',583,.12],['GRID.',874,.24]];words.forEach(([s,y,d],i)=>{const ee=pop((l-d)/.6);withClip(0,y-255,W,270,()=>{fitted(s,W/2+(i%2===0?-1:1)*(1-ee)*1250,y,275,1600,i===1?C.cyan:C.paper,{align:'center'});});});
 if(l>1.35){g.save();g.translate(1530,550);g.rotate(l*1.9);const rr=100+20*pulse;for(let i=0;i<8;i++){g.rotate(Math.PI/4);rect(-13,-rr,26,rr*2,C.yellow)}circle(0,0,31,C.ink);g.restore();}
 footer(t,'05 / LIMITLESS');
}
function outro(t,l){rect(0,0,W,H,C.paper);const e=ease(l/.65);label('THE NEXT WORLD STARTS WITH AN IDEA.',70,110,C.ink);label('KEEP MAKING.',1650,110,C.ink);
 g.save();g.globalAlpha=.23;for(let i=0;i<6;i++)line([[1180+i*125,160],[1180+i*125,930]],'#a8b0a7');g.restore();
 mesh(t*.9,1478,523,246*(.8+.2*e));
 withClip(60,150,1180,690,()=>{fitted('NERD',70,lerp(590,477,e),340,1160,C.ink);fitted('THINGZ',73,lerp(1000,742,ease((l-.09)/.65)),283,1150,C.ink)});
 rect(76,807,1053*ease((l-.3)/.8),6,C.ink);label('CREATIVE CODE. PLAYABLE IDEAS.',76,869,C.ink);
 g.save();g.translate(1300,819);g.rotate(-.075);rect(0,0,480,68,C.ink);text('CURIOSITY, IN MOTION.',21,45,29,C.cyan,{font:'Mono'});g.restore();footer(t,'06 / KEEP CREATING',C.ink);
}
const scenes=[intro,build,play,create,breakGrid,outro];
function draw(t){g.globalAlpha=1;g.setTransform(1,0,0,1,0,0);const n=Math.min(5,Math.floor(t/2.5)),l=t-n*2.5;scenes[n](t,l);
 // Short, directional shutter transitions preserve momentum between chapters.
 if(n>0&&l<.20){let q=l/.2;g.save();g.transform(1,0,-.24,1,0,0);let x=lerp(-400,2450,q);rect(x-650,0,650,H,n%2?C.cyan:C.yellow);g.restore();}
 // Registration marks and understated film grain unify the visual system.
 for(let i=0;i<650;i++){g.globalAlpha=.055;rect(rand(i+7)*W,rand(i+401)*H,1+rand(i)*2,1,C.gray)}g.globalAlpha=1;
}
function audio(){const sr=48000,N=sr*15,L=new Float64Array(N),R=new Float64Array(N),beat=60/144;
 const add=(start,dur,fn,pan=0,gain=1)=>{let off=Math.floor(start*sr);for(let i=0;i<dur*sr&&off+i<N;i++){if(off+i<0)continue;let v=fn(i/sr)*gain;L[off+i]+=v*(1-pan*.35);R[off+i]+=v*(1+pan*.35)}};
 for(let b=0;b<36;b++){const t=b*beat;
  add(t,.28,s=>Math.sin(2*Math.PI*(44*s+55*.035*(1-Math.exp(-s/.035))))*Math.exp(-s*19)*.6);
  if(b%2===1)add(t,.17,s=>(rand(Math.floor(s*sr)+b*991)*2-1)*Math.exp(-s*26)*.22+Math.sin(2*Math.PI*185*s)*Math.exp(-s*36)*.08);
  for(let k=0;k<2;k++)add(t+k*beat/2,.08,s=>(rand(Math.floor(s*sr)+b*127+k)*2-1)*Math.exp(-s*90)*.055,k?-.5:.5);
  let notes=[55,55,65.406,49,55,73.416];let f=notes[Math.floor(b/6)];add(t,.31,s=>(Math.sin(2*Math.PI*f*s)+.24*Math.sin(4*Math.PI*f*s))*.17*Math.exp(-s*7)*Math.min(1,s*200));
 }
 const ns=[220,329.628,440,523.251,659.255,440,329.628,293.665];for(let i=0;i<72;i++){let f=ns[i%8],st=i*beat/2;add(st,.47,s=>Math.sin(2*Math.PI*f*s+Math.sin(s*6)*.07)*Math.exp(-s*10)*Math.min(1,s*300)*.095,Math.sin(i)*.7);add(st+.3125,.5,s=>Math.sin(2*Math.PI*f*s)*Math.exp(-s*9)*.022,-Math.sin(i));}
 for(let k=0;k<6;k++){let st=k*2.5;add(st-.25,.48,s=>(rand(Math.floor(s*sr)+91)*2-1)*Math.pow(Math.sin(Math.PI*s/.48),2)*.10);add(st,.7,s=>Math.sin(2*Math.PI*(880*s-350*s*s))*Math.exp(-s*12)*.09);}
 // Spacious final chord and a clean resolve inside the fifteen-second boundary.
 for(const f of [110,164.814,220,329.628,440])add(12.5,2.5,s=>(Math.sin(2*Math.PI*f*s)+.15*Math.sin(2*Math.PI*(f+1.2)*s))*.05*Math.exp(-s*.8)*Math.min(1,s*12));
 const out=Buffer.alloc(44+N*4);out.write('RIFF');out.writeUInt32LE(out.length-8,4);out.write('WAVEfmt ',8);out.writeUInt32LE(16,16);out.writeUInt16LE(1,20);out.writeUInt16LE(2,22);out.writeUInt32LE(sr,24);out.writeUInt32LE(sr*4,28);out.writeUInt16LE(4,32);out.writeUInt16LE(16,34);out.write('data',36);out.writeUInt32LE(N*4,40);
 for(let i=0;i<N;i++){const fade=Math.min(1,i/(sr*.008),(N-i)/(sr*.20));out.writeInt16LE(Math.round(Math.tanh(L[i]*1.35)*.83*32767*fade),44+i*4);out.writeInt16LE(Math.round(Math.tanh(R[i]*1.35)*.83*32767*fade),46+i*4)}fs.writeFileSync(path.join(DIR,'original-score.wav'),out);
}
async function main(){audio();const times=[.8,1.9,3.2,4.5,5.8,6.9,8.2,9.4,10.7,11.9,13.3,14.5];const sheet=createCanvas(1920,1080),sg=sheet.getContext('2d');for(let i=0;i<times.length;i++){draw(times[i]);sg.drawImage(canvas,i%4*480,Math.floor(i/4)*360,480,270);sg.fillStyle=C.ink;sg.fillRect(i%4*480,Math.floor(i/4)*360+270,480,90);sg.fillStyle=C.paper;sg.font='24px Mono';sg.fillText(times[i].toFixed(1)+'s',i%4*480+20,Math.floor(i/4)*360+320)}fs.writeFileSync(path.join(DIR,'storyboard.jpg'),sheet.toBuffer('image/jpeg'));
 draw(1.65);fs.writeFileSync(path.join(DIR,'poster.png'),canvas.toBuffer('image/png'));
 if(process.argv.includes('--stills'))return;
 const ff=spawn('ffmpeg',['-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',String(FPS),'-i','pipe:0','-i',path.join(DIR,'original-score.wav'),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','320k','-t','15','-movflags','+faststart',path.join(DIR,'Nerd-Thingz-15s.mp4')],{stdio:['pipe','inherit','inherit']});
 const done=new Promise((resolve,reject)=>ff.on('close',c=>c===0?resolve():reject(Error('ffmpeg '+c))));ff.stdin.on('error',()=>{});
 for(let i=0;i<FPS*DURATION;i++){draw(i/FPS);let raw=Buffer.from(g.getImageData(0,0,W,H).data.buffer);if(!ff.stdin.write(raw))await new Promise(r=>ff.stdin.once('drain',r));if(i%120===0)console.log(`Rendered ${i}/${FPS*DURATION}`)}ff.stdin.end();await done;console.log('Completed: Nerd-Thingz-15s.mp4');
}main().catch(e=>{console.error(e);process.exitCode=1});
