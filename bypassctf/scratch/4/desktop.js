const windows=new Map()
let topLayer=3,front=null,dragging=null,restoreSet=[]
const pinned=[8,0,1,2,3,4,5,6,9,7]
function dockState(){
  for(const item of document.querySelectorAll('#dock button')){
    const k=Number(item.dataset.k),w=windows.get(k)
    item.classList.toggle('running',!!w)
    item.classList.toggle('current',!!w&&w===front&&!w.hidden)
    item.setAttribute('aria-pressed',String(!!w&&w===front&&!w.hidden))
  }
  for(const w of windows.values())w.classList.toggle('foreground',w===front)
}
function focusWindow(w){
  if(!w)return
  w.hidden=false;front=w
  w.style.zIndex=++topLayer
  dockState()
}
function refocus(){
  front=[...windows.values()].filter(w=>!w.hidden).sort((a,b)=>b.style.zIndex-a.style.zIndex)[0]
  dockState()
}
function dismiss(w,close=false){
  if(!w)return
  const k=Number(w.dataset.app)
  w.hidden=true
  if(close){
    if(k===2)quiet()
    windows.delete(k)
    w.remove()
  }
  refocus()
}
function clearDesktop(){
  clearInterval(clock)
  for(const w of windows.values())w.remove()
  windows.clear();front=null;restoreSet=[];dockState()
}
function fit(w,x=w.offsetLeft,y=w.offsetTop){
 if(!w||w.hidden||w.classList.contains('maximized'))return
 const H=$('footer').offsetTop
 w.style.left=Math.max(0,Math.min(x,innerWidth-w.offsetWidth))+'px'
 w.style.top=Math.max(0,Math.min(y,H-w.offsetHeight))+'px'
}
function maximize(w){
 if(!w)return
 const max=w.classList.toggle('maximized')
 const button=w.querySelector('[data-go=max]')
 button.innerHTML=symbol(max?controls.restore:controls.max)
 button.title=max?'Restore':'Maximize'
 button.setAttribute('aria-label',button.title)
 fit(w)
}
function present(k,html,cls=''){
 if(document.body.classList.contains('intro')){
   $('#win').hidden=false
   $('#win').innerHTML='<article>'+html+'</article>'
   return
 }
 $('#win').hidden=true
 let w=windows.get(k)
 const fresh=!w
 if(fresh){
   w=document.createElement('section');w.dataset.app=k
   w.setAttribute('role','dialog');w.setAttribute('aria-label',labels[k])
   $('main').append(w);windows.set(k,w)
 }
 const max=w.classList.contains('maximized')
 w.className='window '+cls+(max?' maximized':'')
 const tool=(name,key,glyph)=>'<button title="'+name+'" aria-label="'+name+'" data-go="'+key+'">'+symbol(controls[glyph||key])+'</button>'
 w.innerHTML='<header><strong>'+icon(k)+labels[k]+'</strong><span class="grow"></span>'+tool('Minimize','min')+tool(max?'Restore':'Maximize','max',max?'restore':'max')+tool('Close','close')+'</header><article>'+html+'</article>'
 focusWindow(w)
 if(fresh){
   const dx=([...windows.values()].filter(v=>!v.hidden).length-1)%4*19
   let left=(innerWidth-w.offsetWidth)/2+dx
   if([8,9].includes(k)&&innerWidth>980)left=innerWidth-w.offsetWidth-32
   else if(windows.has(9)&&innerWidth>1090)left=24
   if(k===9 && innerWidth>1090){
     const game=[...windows.values()].find(w=>!w.hidden&&Number(w.dataset.app)<8)
     if(game&&!game.hidden&&game.offsetLeft+game.offsetWidth>left-15)fit(game,left-game.offsetWidth-18,game.offsetTop)
   }
   fit(w,Math.min(left,innerWidth-w.offsetWidth-8),Math.min(($('footer').offsetTop-w.offsetHeight)/2+dx,$('footer').offsetTop-w.offsetHeight-8))
 }else fit(w)
}
function showApp(k,toggle=false){
 if(!s||document.body.classList.contains('intro'))return
 const w=windows.get(k)
 if(w){
   if(toggle&&front===w&&!w.hidden)return dismiss(w)
   focusWindow(w);fit(w);return
 }
 openApp(k)
}
function desktop(){
 const visible=[...windows.values()].filter(w=>!w.hidden)
 if(visible.length){
    restoreSet=visible.sort((a,b)=>a.style.zIndex-b.style.zIndex)
    visible.forEach(w=>w.hidden=true);refocus()
 }else{
    for(const w of restoreSet)if(w.isConnected){focusWindow(w);fit(w)}
    restoreSet=[]
 }
}
function closeMenus(){
 $('#menu').hidden=true;$('#calendar').hidden=true
 $('#start').setAttribute('aria-expanded','false')
}
function startMenu(){
 const open=$('#menu').hidden
 closeMenus()
 if(!open||!s)return
 const el=$('#menu')
 el.hidden=false;$('#start').setAttribute('aria-expanded','true')
 el.innerHTML='<div class="user"><img src="/isdf.jpg" alt=""><div><b>Field operator</b><small>Terminal '+s.id+'</small></div></div><div class="find">'+symbol('M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6')+'<input aria-label="Search apps" placeholder="Search apps" autocomplete="off"></div><div id="results"></div>'+btn(icon(7)+'Shut down','app:7','off')
 const input=el.querySelector('input')
 const filter=()=>{
  const items=pinned.filter(i=>i!==7&&labels[i].toLowerCase().includes(input.value.toLowerCase()))
  $('#results').innerHTML=items.map(i=>btn(icon(i)+labels[i],'app:'+i)).join('')||'<p>No matching apps</p>'
 }
 input.oninput=filter
 input.onkeydown=e=>{if(e.key==='Enter')$('#results button')?.click()}
 filter();input.focus()
}
function calendar(){
 const open=$('#calendar').hidden;closeMenus()
 if(!open)return
 const d=new Date(),year=d.getFullYear(),month=d.getMonth()
 const days=new Date(year,month+1,0).getDate(),offset=(new Date(year,month).getDay()+6)%7
 $('#calendar').innerHTML='<b>'+d.toLocaleDateString('en-GB',{month:'long',year:'numeric'})+'</b>'+grid(7,[...'MTWTFSS'].map(v=>'<small>'+v+'</small>').concat(Array(offset).fill('<span></span>'),seq(days).map(i=>'<span class="'+(i+1===d.getDate()?'today':'')+'">'+(i+1)+'</span>')))
 $('#calendar').hidden=false
}
function buildDesktop(){
 $('#dock').innerHTML=pinned.map(k=>'<button data-k="'+k+'" data-go="pin:'+k+'" aria-label="'+labels[k]+'" data-name="'+labels[k]+'">'+icon(k)+'<span class="tip">'+labels[k]+'</span></button>').join('')
 $('#audio').innerHTML=volume(false)
 const tick=()=>{
  const d=new Date()
  $('time').innerHTML=d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})+'<span>'+d.toLocaleDateString('en-GB',{day:'2-digit',month:'short'})+'</span>'
 }
 tick();setInterval(tick,10000)
}
document.addEventListener('pointerdown',e=>{
  if(!e.target.closest('#menu,#start,#date,#calendar'))closeMenus()
  const w=e.target.closest('.window')
  if(!w)return
  focusWindow(w)
  if(!e.target.closest('header')||e.target.closest('button')||w.classList.contains('maximized'))return
  dragging={w,x:e.clientX-w.offsetLeft,y:e.clientY-w.offsetTop}
  w.setPointerCapture(e.pointerId)
})
document.addEventListener('pointermove',e=>{
 if(dragging)fit(dragging.w,e.clientX-dragging.x,e.clientY-dragging.y)
})
document.addEventListener('lostpointercapture',()=>dragging=null)
document.addEventListener('dblclick',e=>{if(e.target.closest('header')&&!e.target.closest('button'))maximize(e.target.closest('.window'))})
addEventListener('resize',()=>{for(const w of windows.values())fit(w)})
document.addEventListener('keydown',e=>{
 if(e.key!=='Escape')return
 if(!$('#menu').hidden||!$('#calendar').hidden)closeMenus()
 else dismiss(front)
})

