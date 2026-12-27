const $=q=>document.querySelector(q)
const labels=['Power','Dispatch','Radio','Floor plan','Console','Memory','Isolation','Shut down','Dead Air II','Field Notes']
const btn=(name,action,cls='')=>'<button class="'+cls+'" data-go="'+action+'">'+name+'</button>'
const grid=(n,items,cls='')=>'<div class="grid '+cls+'" style="--n:'+n+'">'+items.join('')+'</div>'
const table=rows=>'<table>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</table>'
const seq=n=>Array.from({length:n},(_,i)=>i)
const div=(cls,x)=>'<div class="'+cls+'">'+x+'</div>'
const action=x=>div('actions',x)
const two=n=>String(n).padStart(2,'0')
let s=null,busy=false,muted=false,notice,ctx,clock,soundNodes=[]
const drafts=new Map()
let memo='',brush='A',board=Array(36).fill('')
const toast=t=>{clearTimeout(notice);$('#toast').hidden=false;$('#toast').textContent=t;notice=setTimeout(()=>$('#toast').hidden=true,3600)}


function sound(name){
 if(muted)return
 try{
 ctx??=new AudioContext()
 ctx.resume()
 const t=ctx.currentTime
 const notes=name==='end'?[146.83,220,293.66,329.63,440]:name==='miss'?[103,77]:[425,568]
 notes.forEach((hz,i)=>{
   const o=ctx.createOscillator(),a=ctx.createGain(),at=t+i*(name==='end'?.32:.085)
   o.frequency.value=hz;o.type='triangle'
   a.gain.setValueAtTime(.0001,at);a.gain.exponentialRampToValueAtTime(.064,at+.012);a.gain.exponentialRampToValueAtTime(.0001,at+(name==='end'?2.8:.22))
   o.connect(a);a.connect(ctx.destination);o.start(at);o.stop(at+3);soundNodes.push(o)
 })
 }catch{}
}
function quiet(){for(const o of soundNodes)try{o.stop()}catch{};soundNodes=[]}
function signal(){
 return '<svg aria-hidden="true" class="signal" viewBox="0 0 220 30" preserveAspectRatio="none">'+seq(74).map(i=>{
   const h=1+Math.round(12*Math.abs(Math.sin(i*1.73)*Math.cos(i*.215))*Math.sin(Math.PI*i/74))
   return '<path d="M'+(1+i*3)+' '+(15-h)+'v'+(h*2)+'"/>'
 }).join('')+'</svg>'
}
function intro(){
 return '<div class="dispatch"><h3>AIT CAMPUS &nbsp; / &nbsp; TWENTY YEARS LATER</h3><h1>DEAD AIR <em>II</em></h1><p>Every dusk, a dead FEDRA officer orders an evacuation. The infected follow his voice. Twelve survivors are waiting for the Fireflies.</p><p class="mission">Find both runners. Cut the broadcast.</p>'+btn('<span>'+(s?'Resume':'Start')+'</span><span>→</span>','launch','primary wide')+'</div>'
}
async function call(path,body={}){
 if(busy)return
 busy=true
 try{
 const res=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(10000)})
 if(res.status===401){present(8,'<h2>Launch from the event page</h2><p>Request a fresh link from the scoreboard.</p>');return}
 if(!res.ok)throw Error()
 const data=await res.json()
 const old=s
 s=data.state
 if(s?.stage===8)return victory(data.result==='won')
 if(path==='open')return present(8,intro())
 document.body.classList.remove('intro')
 if(path==='launch'){
   try{memo=localStorage.getItem('notes-'+s.id)||''}catch{}
   openApp(8);return
 }
 const k=body.app
 if(data.result==='tracking')return await playScope()
 if(data.result==='pass'){
    drafts.delete('submit'+k)
    const newFiles=s.files.filter((v,i)=>v.status==='open'&&old.files[i].status!=='open')
    toast(labels[k]+' restored.'+(newFiles.length?' New lead: '+newFiles.map(v=>v.name).join(', '):''))
    sound('start')
 }else if(data.result==='probe'){
    drafts.delete('probe'+k);toast('Reading: '+s.history.at(-1)[2]);sound('start')
 }else if(data.result==='miss'){
   sound('miss');toast('Rejected. '+(s.noise>old.noise&&s.files[6].status==='evidence'?'Another amplifier woke up. ':'')+'Retry in '+Math.ceil(s.wait/1000)+'s.')
 }else if(data.result==='live-required'){toast('Finish the live rounds in Shut down first.');return}
 else if(data.result==='invalid'){toast('Check the entry format and circuit status. No cost.');return}
 else if(data.result==='empty'){toast('Battery empty. Use the archived evidence.');return}
 else toast(s.wait?'Cooling down: '+Math.ceil(s.wait/1000)+'s':'State refreshed. Check the current task.')
 repaint(data.result==='pass'?k:-1)
 }catch(e){toast('Connection interrupted. Reload to resume.');if(!s)present(8,btn('Reconnect','reload','primary'))}
 finally{busy=false}
}
function repaint(k=-1){
 const top=front
 for(const [i,w] of windows){
   const pos=w.querySelector('article').scrollTop,hidden=w.hidden,prior=w.style.zIndex
   const details=Array.from(w.querySelectorAll('details'),d=>d.open)
   openApp(i);w.hidden=hidden;w.style.zIndex=prior
   w.querySelectorAll('details').forEach((d,j)=>d.open=details[j]??false)
   w.querySelector('article').scrollTop=i===k?0:pos
 }
 if(top)focusWindow(top)
}
function victory(play){
 clearDesktop();quiet()
 if(play)sound('end')
 $('#boot').hidden=false
 $('#boot').innerHTML='<div class="ending"><h3>'+s.route+' stairwell &nbsp; / &nbsp; 18:43</h3><h1>OFF AIR</h1><p>The speakers fall silent. A Firefly blinks a flashlight twice across the courtyard. All twelve make it through.</p><p>“I left the guitar under the stairs. Come back for it tomorrow.”<br>— Mira</p><div class="screen">'+s.flag+'</div>'+btn('Copy flag','copy')+'<p class="muted">Terminal '+s.id+' · '+s.wrong+' failed attempts</p></div>'
}
function status(){
 return '<div class="status"><span class="pack" aria-label="'+s.charge+' cells">'+seq(6).map(i=>'<i class="'+(i<s.charge?'full':'')+'"></i>').join('')+'</span>'+s.charge+' cells<span class="grow"></span>Noise '+s.noise+' / 3<span class="grow"></span>Exit: '+s.route+'</div>'
}
function dashboard(){
 const summary=s.stage===7?(s.round===9?'The backup is exposed. Open Shut down and use your recovered records to finish the cutoff.':'Open Shut down to silence the backup. You’ve cleared '+s.round+' of 9 live rounds. Each successful round is saved.'):s.route==='undecided'?'Read the evidence in every app, even those without power. Choose your stairwell carefully. The door seals behind you.':'The '+s.route+' stairwell is sealed behind you. Use your route stamp and recovered records to restore the remaining circuits.'
 const progress='<div class="recovery"><b>Circuits restored</b><span>'+s.stage+' / 8</span></div><div class="ticks">'+seq(8).map(i=>'<i class="'+(s.stage>i?'on':'')+'"></i>').join('')+'</div>'
 return '<div class="case"><div class="frequency"><h3>Field dossier &nbsp; / &nbsp; '+s.id+'</h3>'+signal()+'</div><h2>Silence the broadcast</h2>'+status()+'<p>'+summary+'</p><details class="brief"><summary>Mission brief &amp; scan rules</summary>'+s.briefing+'</details>'+progress+div('checklist',s.files.map(f=>btn(icon(f.k)+'<span>'+f.name+'</span><small>'+({open:'Investigate →',evidence:'Evidence',restored:'✓ Restored'})[f.status]+'</small>','app:'+f.k,f.status==='open'?'currentStep':f.status)).join(''))+'</div>'
}
function notes(){
 return '<h3>Terminal '+s.id+'</h3><h2>Field Notes</h2>'+status()+'<label for="memo">Personal notes</label><textarea id="memo" maxlength="12000" placeholder="Write down clues…"></textarea><small id="memoHint">Saved on this device</small><h3>Recovered records</h3>'+ (Object.keys(s.marks).length?table(Object.entries(s.marks).map(([i,v])=>[labels[i],v])):'<p>No circuits restored yet.</p>')+'<h3>Battery log</h3>'+(s.history.length?table(s.history):'<p>No tests run.</p>')
}
function part(p,k){
 if(typeof p==='string')return '<p>'+p+'</p>'
 if(Array.isArray(p.map))return '<div class="plan">'+['',...'ABCDEF',...p.map.flatMap((row,y)=>[String(y+1),...row])].map((a,i)=>'<b class="'+(!i||i<7||i%7===0?'edge':a==='#'?'wall':a==='.'?'space':'switch')+'">'+a+'</b>').join('')+'</div>'
 const rows=p.rows.map((row,i)=>k===2&&row.length===2&&p.head[0]==='Caller'?[btn('▶ '+row[0],'listen:'+i),row[1]]:row)
 return div('evidence',table([p.head,...rows]))
}
function boardHTML(){
 return '<details><summary>Layout workbench</summary><p>Select a plate and paint cells. Click again to erase. This sketch stays until reload.</p>'+grid(9,[...'ABCDEFGHI'].map(v=>btn(v,'brush:'+v,brush===v?'active':'')))+grid(6,board.map((v,i)=>btn(v||'·','paint:'+i,'stamp '+v)),'rack')+btn('Copy layout to entry','read')+'</details>'
}
function form(f,probe=false){
 const a=probe?'probe':'submit',hint=probe?f.probe:f.entry
 return '<form class="row" data-app="'+f.k+'" data-action="'+a+'"><label>'+hint+'</label><input aria-label="'+hint+'" required maxlength="90" autocomplete="off" spellcheck="false"><button class="'+(probe?'':'primary')+'">'+(probe?'Scan · 1 cell':'Commit →')+'</button></form>'
}
function openApp(k){
 if(!s)return
 if(k===8)return present(8,dashboard(),'small overview')
 if(k===9){
  present(9,notes(),'small notebook')
  $('#memo').value=memo
  $('#memo').oninput=()=>{memo=$('#memo').value;try{localStorage.setItem('notes-'+s.id,memo)}catch{$('#memoHint').textContent='Not saved on this device'}}
  return
 }
 const f=s.files[k]
 const history=s.history.filter(t=>t[0]===f.name)
 const probe=history.length?div('evidence',table(history)):''
 const extra=f.status==='open'?(k===7&&s.round<9?scopeIntro():(k===4?boardHTML():'')+(k===3?'<aside>Accepting a route commits this run to that stairwell.</aside>':'')+form(f)+(s.charge?'<details><summary>Run a diagnostic · '+s.charge+' shared cells left</summary>'+form(f,true)+'</details>':'')):f.status==='restored'?'<div class="screen">Recovered · '+s.marks[k]+'</div>':''
 present(k,'<h3>Dead Air II &nbsp; / &nbsp; '+f.status+'</h3><h2>'+f.title+'</h2>'+div('journal',f.note)+f.parts.map(p=>part(p,k)).join('')+probe+extra+action(btn('Field Notes','app:9')+btn('Dossier','app:8')))
 for(const input of windows.get(k).querySelectorAll('form input'))input.value=drafts.get(input.form.dataset.action+k)||''
}
function listen(i){
 if(muted)return toast('Sound is muted.')
 quiet()
 const tape=s.files[2].parts.find(p=>p.head?.[0]==='Caller').rows[i][1]
 ctx??=new AudioContext();ctx.resume()
 ;[...tape].forEach((n,j)=>{
  const t=ctx.currentTime+j*.27,o=ctx.createOscillator(),g=ctx.createGain()
  o.frequency.value=220*2**(+n/6);g.gain.setValueAtTime(.07,t);g.gain.exponentialRampToValueAtTime(.001,t+.23)
  o.connect(g);g.connect(ctx.destination);o.start(t);o.stop(t+.25);soundNodes.push(o)
 })
}
let report=''
function scopeIntro(){
 if(s.round>=6)return '<div class="screen"><b>Antenna '+(s.round-5)+' / 3</b> · 5 locks · 36 seconds<p>Use short movements to learn which way the cross travels.</p>'+report+'</div>'+btn('Tune antenna →','track','primary')
 if(s.round>=3)return '<div class="screen"><b>Crossing '+(s.round-2)+' / 3</b> · 3 lives · 36 seconds<p>Touch and drag to move. Lift your finger to stop.</p>'+report+'</div>'+btn('Enter the corridor →','track','primary')
 return '<div class="screen"><b>Repeater '+(s.round+1)+' of 3</b> · tracking '+[62,66,70][s.round]+'% · matched '+[48,53,58][s.round]+'%<p>For touch, keep one finger on the light and use a second on HOLD. A mouse works best.</p>'+report+'</div>'+btn('Start live lock →','track','primary')
}
async function playScope(){
 const escort=s.round>=3,tuning=s.round>=6
 const root=$('#boot')
 root.hidden=false
 root.innerHTML='<div class="tracking"><h3>'+(tuning?'Antenna · '+(s.round-5):escort?'Evacuation · '+(s.round-2):'Live relay · '+(s.round+1))+' / 3</h3><p>'+(tuning?'Hold to steer from center. Release to brake. Keep the cross inside each ring.':escort?'Hold to move. Guide everyone through the gaps to the green exit.':'Follow the marked light. Wave = hold. Flat = release.')+'</p><div id="scope"><img draggable="false" alt="Relay tracking scope"><i></i></div><div class="row"><b id="left"></b><span class="grow"></span><button id="hold">HOLD</button></div></div>'
 const scope=$('#scope'),cursor=scope.querySelector('i'),screen=scope.querySelector('img'),hold=$('#hold')
 let input={x:-30,y:-30},button=false,space=false,press=false
 let frameObjectUrl=null
 if(escort)hold.hidden=true
 const aim=e=>{
   const box=scope.getBoundingClientRect()
   input.x=400*(e.clientX-box.left)/box.width
   input.y=230*(e.clientY-box.top)/box.height
   cursor.style.left=input.x/4+'%'
   cursor.style.top=input.y/2.3+'%'
   if(escort||e.pointerType==='mouse')button=!!(e.buttons&1)
 }
 scope.onpointerdown=e=>{scope.setPointerCapture(e.pointerId);aim(e)}
 scope.onpointermove=aim
 scope.onlostpointercapture=()=>button=false
 scope.oncontextmenu=e=>e.preventDefault()
 hold.onpointerdown=e=>{hold.setPointerCapture(e.pointerId);press=true}
 hold.onlostpointercapture=()=>press=false
 const key=e=>{if(e.code==='Space'){e.preventDefault();space=e.type==='keydown'}}
 addEventListener('keydown',key);addEventListener('keyup',key)
 try{
   for(;;){
     const t=performance.now(),down=press||button||space
     hold.classList.toggle('active',down)
     const res=await fetch('/api/scope',{method:'POST',headers:{'Content-Type':'application/json','Accept':'image/png, application/json'},body:JSON.stringify({...input,down,rev:s.rev}),signal:AbortSignal.timeout(4000)})
     if(!res.ok)throw Error()
     if(res.headers.get('content-type')?.startsWith('image/png')){
       const nextUrl=URL.createObjectURL(await res.blob())
       screen.src=nextUrl
       if(frameObjectUrl)URL.revokeObjectURL(frameObjectUrl)
       frameObjectUrl=nextUrl
       const remaining=Number(res.headers.get('x-frame-remaining'))
       $('#left').textContent=(remaining/1000).toFixed(1)+' s'
       await new Promise(done=>setTimeout(done,Math.max(5,85-(performance.now()-t))))
       continue
     }
     const frame=await res.json()
     if(frame.done){
       s=frame.state
       report=tuning?'Last antenna · '+frame.stations+' / 5 locks':escort?'Last crossing · '+frame.damage+' hits':'Last pass · '+frame.lock+'% tracked · '+frame.match+'% matched'
       toast(frame.ok?['','Next · Repeater 2','Next · Repeater 3','Repeaters locked. Escort the survivors.','Next · Crossing 2','Next · Crossing 3','Corridor clear. Tune the antennas.','Next · Antenna 2','Next · Antenna 3','Signal stable. Read the cutoff notes.'][s.round]:'Try again. '+report)
       sound(frame.ok?'start':'miss')
       repaint(7);break
     }
     if(frame.image){
       screen.src='data:image/png;base64,'+frame.image
       $('#left').textContent=(frame.remaining/1000).toFixed(1)+' s'
     }
     await new Promise(done=>setTimeout(done,Math.max(5,85-(performance.now()-t))))
   }
 }finally{
   if(frameObjectUrl)URL.revokeObjectURL(frameObjectUrl)
   root.hidden=true;root.innerHTML=''
   removeEventListener('keydown',key);removeEventListener('keyup',key)
 }
}
document.addEventListener('input',e=>{const f=e.target.form;if(f)drafts.set(f.dataset.action+f.dataset.app,e.target.value)})
document.addEventListener('submit',e=>{
 e.preventDefault()
 const {action,app}=e.target.dataset
 if(!busy)call('move',{app:Number(app),action,value:e.target.querySelector('input').value,rev:s.rev})
})
document.addEventListener('click',e=>{
 const b=e.target.closest('button')
 if(!b||busy)return
 if(b.id==='start')return startMenu()
 if(b.id==='date')return calendar()
 closeMenus()
 if(b.id==='desktop')return desktop()
 if(b.id==='audio'){muted=!muted;b.innerHTML=volume(muted);b.setAttribute('aria-label',muted?'Unmute sound':'Mute sound');if(muted)quiet();return}
 const [cmd,x]=(b.dataset.go||'').split(':'),i=+x
 switch(cmd){
 case 'reload':location.reload();break
 case 'launch':sound('start');call('launch');break
 case 'track':call('move',{action:'track',app:7,rev:s.rev,value:''});break
 case 'pin':showApp(i,true);break
 case 'app':showApp(i);break
 case 'min':dismiss(b.closest('.window'));break
 case 'max':maximize(b.closest('.window'));break
 case 'close':dismiss(b.closest('.window'),true);break
 case 'listen':listen(i);break
 case 'brush':brush=x;b.parentElement.querySelectorAll('button').forEach(z=>z.classList.toggle('active',z===b));break
 case 'paint':board[i]=board[i]===brush?'':brush;b.textContent=board[i]||'·';b.className='stamp '+board[i];break
 case 'read':if(board.includes(''))return toast('Fill every cell first.');windows.get(4).querySelector('form input').value=board.join('');drafts.set('submit4',board.join(''));break
 case 'copy':navigator.clipboard.writeText(s.flag).then(()=>toast('Copied.')).catch(()=>toast('Select the flag to copy.'));break
 }
})
buildDesktop()
call('open')
