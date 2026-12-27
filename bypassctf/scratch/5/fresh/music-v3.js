// Shared by the Vite homepage and the server-rendered CTFd participant theme.
export function installMusic(button, src = '/event-2612/bypass-menu.mp3') {
 const music = document.createElement('audio')
 music.id = 'menu-music'
 music.loop = true
 music.preload = 'none'
 document.body.append(music)

 const preference = 'bypass.music.enabled'
 const position = 'bypass.music.position'
 let enabled = true, leaving = false, revision = 0, waiting = false
 function restore() {
  try { enabled = localStorage.getItem(preference) !== 'off' } catch {}
  try {
   const seconds = Number(sessionStorage.getItem(position))
   if (seconds >= 0 && Number.isFinite(seconds)) music.currentTime = seconds
  } catch {}
 }
 function save() {
  if (music.readyState < 1 || music.seeking) return
  try { sessionStorage.setItem(position, String(music.currentTime)) } catch {}
 }
 function volume() {
  music.volume = document.querySelector('dialog[open], .modal.show') ? .09 : .28
 }
 function show(playing) {
  button.setAttribute('aria-pressed', String(playing))
  button.title = playing ? 'Pause background music' : 'Play background music'
 }
 function stop() {
  revision++
  waiting = false
  music.pause()
  show(false)
 }
 function start() {
  if (!enabled || document.hidden || leaving) return
  waiting = false
  const request = ++revision
  volume()
  if (!music.src) music.src = src
  music.play().then(() => {
   if (request === revision) show(true)
  }).catch(error => {
   if (request !== revision) return
   show(false)
   waiting = error.name === 'NotAllowedError'
   if (!waiting) button.title = 'Music unavailable. Click to retry.'
  })
 }
 function interact(event) {
  if (!waiting || button.contains(event.target) || !event.isTrusted) return
  if (event.type === 'keydown' && (event.ctrlKey || event.altKey || event.metaKey || event.repeat)) return
  start()
 }
 button.setAttribute('aria-label','Background music')
 button.addEventListener('click', () => {
  enabled = music.paused
  try { localStorage.setItem(preference, enabled ? 'on' : 'off') } catch {}
  if (enabled) start()
  else { save(); stop() }
 })
 document.addEventListener('click', interact, true)
 document.addEventListener('keydown', interact, true)
 document.addEventListener('shown.bs.modal', volume)
 document.addEventListener('hidden.bs.modal', volume)
 document.addEventListener('visibilitychange', () => {
  if (document.hidden) { save(); stop() }
  else start()
 })
 window.addEventListener('pagehide', () => {
  leaving = true
  save()
  stop()
 })
 window.addEventListener('pageshow', e => {
  if (!e.persisted) return
  leaving = false
  restore()
  start()
 })
 window.addEventListener('storage', e => {
  if (e.key !== preference) return
  enabled = e.newValue !== 'off'
  if (!enabled) stop()
  else start()
 })
 restore()
 show(false)
 start()
 return volume
}

const brand = document.querySelector('nav.navbar .navbar-brand')
if (brand && !document.getElementById('audio') && !document.getElementById('menu-music')) {
 const button = document.createElement('button')
 button.type = 'button'
 button.className = 'bypass-music'
 for (let i=0; i<5; i++) button.append(document.createElement('i'))
 brand.after(button)
 installMusic(button)
}