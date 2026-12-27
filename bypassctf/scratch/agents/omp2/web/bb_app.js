/* blackbox console ui (min) */
(async()=>{const $=i=>document.getElementById(i);let gw;
try{gw=await self.BLACKBOX.boot();const s=await gw.status();
$("status").textContent=JSON.stringify(s,null,2)}catch(e){$("status").textContent="gateway unavailable"}
$("go").onclick=async()=>{try{const r=await gw.search($("q").value||"");
$("out").textContent=JSON.stringify(r,null,2)}catch(e){$("out").textContent="query failed"}}})();
