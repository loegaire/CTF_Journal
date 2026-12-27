/* blackbox gw client v1 — build 1.4.2 (min) */
(()=>{"use strict";const G="/api",EC={name:"ECDH",namedCurve:"P-256"},A="AES-GCM",
H="SHA-256",I=new TextEncoder().encode("blackbox:gw:v1");let _k=null,_s=null,_n=0;
const je=o=>new TextEncoder().encode(JSON.stringify(o)),
b64=b=>btoa(String.fromCharCode(...new Uint8Array(b))),
ub=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),
ck=o=>{const k=Object.keys(o).sort(),r={};for(const x of k)r[x]=o[x];return r},
cj=o=>je(ck(o)===o?o:ck(o));
/* canonical json: sorted keys, no spaces */
function CJ(o){const k=Object.keys(o).sort();let p=[];for(const x of k){p.push(JSON.stringify(x)+":"+(typeof o[x]==="object"&&o[x]!==null&&!Array.isArray(o[x])?dec(o[x]):JSON.stringify(o[x])))}return"{"+p.join(",")+"}"}
function dec(o){const k=Object.keys(o).sort();let p=[];for(const x of k)p.push(JSON.stringify(x)+":"+JSON.stringify(o[x]));return"{"+p.join(",")+"}"}
async function sess(){const r=await fetch(G+"/session",{method:"POST"});return(await r.json()).guest_token}
async function hs(g){const kp=await crypto.subtle.generateKey(EC,true,["deriveBits"]);
const raw=await crypto.subtle.exportKey("raw",kp.publicKey);
const r=await fetch(G+"/transport/handshake",{method:"POST",headers:{"content-type":"application/json"},
body:JSON.stringify({guest_token:g,client_pub:b64(raw)})});const j=await r.json();
const sp=await crypto.subtle.importKey("raw",ub(j.server_pub),EC,false,[]);
const bits=await crypto.subtle.deriveBits({name:"ECDH",public:sp},kp.privateKey,256);
const ikm=await crypto.subtle.importKey("raw",bits,"HKDF",false,["deriveBits"]);
const kb=await crypto.subtle.deriveBits({name:"HKDF",hash:H,salt:ub(j.salt),info:I},ikm,256);
_k=await crypto.subtle.importKey("raw",kb,A,false,["encrypt","decrypt"]);_s=j.sid;_n=0;return j.sid}
function aad(n){return new TextEncoder().encode(CJ({seq:n,sid:_s,v:1}))}
async function call(op,args){const n=++_n,iv=crypto.getRandomValues(new Uint8Array(12));
const pt=new TextEncoder().encode(CJ({op:op,args:args||{}}));
const ct=new Uint8Array(await crypto.subtle.encrypt({name:A,iv:iv,additionalData:aad(n)},_k,pt));
const env={sid:_s,seq:n,iv:b64(iv),ct:b64(ct.slice(0,-16)),tag:b64(ct.slice(-16))};
const r=await fetch(G+"/gateway",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify(env)});
const j=await r.json();if(j.error)throw new Error("gw");
const buf=new Uint8Array([...ub(j.ct),...ub(j.tag)]);
const out=await crypto.subtle.decrypt({name:A,iv:ub(j.iv),additionalData:aad(j.seq)},_k,buf);
return JSON.parse(new TextDecoder().decode(out))}
async function boot(){const g=await sess();await hs(g);return{status:()=>call("status",{}),
search:q=>call("search",{q:q}),ping:()=>call("ping",{})}}
self.BLACKBOX={boot:boot,call:(o,a)=>call(o,a)};
/* ui wires window.BLACKBOX.boot().then(gw=>gw.status()) — see app.min.js */
})();
