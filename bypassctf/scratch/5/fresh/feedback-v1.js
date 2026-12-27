(() => {
 const board = document.querySelector('#challenge-window')
 if (!board || board.dataset.feedbackReady) return
 board.dataset.feedbackReady = 'true'
 const cues = {
  correct: ['Flag accepted', '#90e3ae', [293.66,440,587.33,880], 'rise'],
  incorrect: ['Flag rejected', '#ff7769', [175,116.54], 'shake'],
  partial: ['Partial credit', '#ffd079', [293.66,370], 'rise'],
  already_solved: ['Already solved', '#9acff2', [440,587.33,440], 'settle'],
  ratelimited: ['Rate limited', '#ffc472', [247,247,247], 'pulse'],
  paused: ['Paused', '#f1c696', [330,220], 'settle'],
  authentication_required: ['Login required', '#ffd079', [392,294], 'settle'],
  other: ['Submission update', '#dedbd2', [330], 'settle']
 }
 const motion = {
  rise: ['translateY(9px) scale(.98)','translateY(-2px)','none'],
  shake: ['none','translateX(-5px)','translateX(4px)','translateX(-2px)','none'],
  pulse: ['scale(.99)','scale(1.01)','scale(.99)','none'],
  settle: ['translateY(-4px)','none']
 }
 const key = 'bypass.feedback.sound'
 let sound = true, context, bus, noise
 try { sound = localStorage.getItem(key) !== 'off' } catch {}
 const reduce = matchMedia('(prefers-reduced-motion: reduce)')
 function unlock() {
  if (!sound || document.hidden) return
  try {
   if (!context) {
    context = new (window.AudioContext || window.webkitAudioContext)()
    bus = context.createGain()
    bus.gain.value = .32
    bus.connect(context.destination)
    noise = context.createBuffer(1, Math.ceil(context.sampleRate * .065), context.sampleRate)
    const data = noise.getChannelData(0)
    for (let i=0; i<data.length; i++) data[i] = (Math.random()*2-1) * (1-i/data.length)**3
   }
   if (context.state === 'suspended') context.resume().catch(()=>{})
  } catch { sound=false; sync() }
 }
 // A dry radio click, then damped string tones. No audio requests during play.
 function play(notes,rough=false) {
  if (!sound || !bus || document.hidden || context.state !== 'running') return
  const start = context.currentTime + .01
  const burst=context.createBufferSource(), band=context.createBiquadFilter()
  burst.buffer=noise
  band.type='bandpass'
  band.frequency.value=rough?650:1650
  burst.connect(band).connect(bus)
  burst.start(start)
  notes.forEach((hz,i)=>{
   const t=start+i*(rough?.125:.095)
   for (const harmonic of [1,2.005]) {
    const osc=context.createOscillator(), gain=context.createGain()
    osc.type=rough?'triangle':'sine'
    osc.frequency.setValueAtTime(hz*harmonic,t)
    osc.frequency.exponentialRampToValueAtTime(hz*harmonic*(rough?.78:.997), t+.18)
    gain.gain.setValueAtTime(.0001,t)
    gain.gain.exponentialRampToValueAtTime(harmonic===1?.32:.065,t+.009)
    gain.gain.exponentialRampToValueAtTime(.0001,t+(rough?.24:.45)/harmonic)
    osc.connect(gain).connect(bus)
    osc.start(t); osc.stop(t+.48)
   }
  })
 }
 function sync(){
  document.querySelectorAll('.signal-audio').forEach(b=>{
   b.setAttribute('aria-pressed',String(sound))
   b.textContent=sound?'Sound on':'Sound off'
  })
 }
 function addButton(parent){
  if(!parent || parent.querySelector('.signal-audio')) return
  const b=document.createElement('button')
  b.type='button'; b.className='signal-audio'
  b.setAttribute('aria-label','Submission sounds')
  b.onclick=()=>{
   sound=!sound
   if(sound) unlock()
   if(bus) bus.gain.setTargetAtTime(sound?.32:0,context.currentTime,.012)
   try{localStorage.setItem(key,sound?'on':'off')}catch{}
   sync()
   if(sound && context) context.resume().then(()=>play([440,587])).catch(()=>{})
  }
  parent.append(b); sync()
 }
 addButton(document.querySelector('.jumbotron .container') || board.parentElement)
 board.addEventListener('click',e=>{if(e.target.closest('#challenge-submit')) unlock()},true)
 board.addEventListener('keydown',e=>{if(e.key==='Enter') unlock()},true)
 function verdict(root,status){
  if (!root.isConnected || !status) return
  const [label,color,notes,kind]=Object.hasOwn(cues,status)?cues[status]:cues.other
  const alert=root.querySelector('[role="alert"] strong[x-text="response.data.message"]')?.closest('[role="alert"]')
  if(alert){
   alert.classList.add('signal-verdict')
   alert.style.setProperty('--signal',color)
   alert.dataset.verdict=label
   if(!reduce.matches && alert.animate){
    alert.getAnimations().filter(a=>a.id==='signal').forEach(a=>a.cancel())
    alert.animate(motion[kind].map(transform=>({transform})),{id:'signal',duration:kind==='shake'?275:380,easing:'ease-out'})
    const line=alert.querySelector('.signal-line') || document.createElement('i')
    line.className='signal-line'; line.setAttribute('aria-hidden','true')
    if(!line.isConnected) alert.append(line)
    line.animate([{transform:'scaleX(0)'},{transform:'scaleX(1)'}],{duration:480,easing:'ease-out'})
   }
  }
  play(notes,status==='incorrect')
 }
 // Observe the modal's Alpine result only. Never read the flag or change submission handling.
 let current, effect
 function bind(){
  const root=board.querySelector('[x-data="Challenge"]')
  const alpine=window.Alpine
  if(!alpine || root===current) return
  if(effect) {alpine.release(effect); effect=null}
  current=root
  if(!root) return
  addButton(root.querySelector('.submit-row')?.parentElement)
  const data=alpine.$data(root)
  let last
  effect=alpine.effect(()=>{
   const result=data.response
   if(!result || last===result) return
   last=result
   const status=result.data?.status
   alpine.nextTick(()=>verdict(root,status))
  })
 }
 const observer=new MutationObserver(()=>queueMicrotask(bind))
 observer.observe(board,{childList:true,subtree:true})
 document.addEventListener('alpine:initialized',bind)
 bind()
})()