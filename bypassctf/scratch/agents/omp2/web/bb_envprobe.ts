const BASE = "http://20.207.193.56:8080";
const EC = { name: "ECDH", namedCurve: "P-256" };
const te = new TextEncoder();
const b64 = (b: Uint8Array) => Buffer.from(b).toString("base64");
const ub = (s: string) => new Uint8Array(Buffer.from(s, "base64"));
function CJ(o: any): string { const k = Object.keys(o).sort(); let p: string[] = []; for (const x of k) { const v = o[x]; p.push(JSON.stringify(x) + ":" + (typeof v === "object" && v !== null && !Array.isArray(v) ? CJ(v) : JSON.stringify(v))); } return "{" + p.join(",") + "}"; }
async function post(path: string, body: any): Promise<any> { const r = await fetch(BASE + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) }); const t = await r.text(); try { return { status: r.status, j: JSON.parse(t) }; } catch { return { status: r.status, raw: t.slice(0, 300) }; } }
const s = await post("/api/session", {});
const kp = await crypto.subtle.generateKey(EC, true, ["deriveBits"]);
const raw = await crypto.subtle.exportKey("raw", kp.publicKey);
const hs = await post("/api/transport/handshake", { guest_token: s.j.guest_token, client_pub: b64(new Uint8Array(raw)) });
const j = hs.j;
const sp = await crypto.subtle.importKey("raw", ub(j.server_pub), EC, false, []);
const bits = await crypto.subtle.deriveBits({ name: "ECDH", public: sp }, kp.privateKey, 256);
const ikm = await crypto.subtle.importKey("raw", bits, "HKDF", false, ["deriveBits"]);
const kb = await crypto.subtle.deriveBits({ name: "HKDF", hash: "SHA-256", salt: ub(j.salt), info: te.encode("blackbox:gw:v1") }, ikm, 256);
const key = await crypto.subtle.importKey("raw", kb, "AES-GCM", false, ["encrypt", "decrypt"]);
const sid = j.sid;
let n = 0;
async function send(op: string, args: any, extraEnv: any = {}) {
  const seq = ++n; const iv = crypto.getRandomValues(new Uint8Array(12));
  const pt = te.encode(CJ({ op, args }));
  const aad = te.encode(CJ({ seq, sid, v: 1 }));
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv, additionalData: aad }, key, pt));
  const env = { sid, seq, iv: b64(iv), ct: b64(ct.slice(0, -16)), tag: b64(ct.slice(-16)), ...extraEnv };
  const r = await fetch(BASE + "/api/gateway", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(env) });
  const t = await r.text();
  let out: any; try { out = JSON.parse(t); } catch { out = { raw: t.slice(0,200) }; }
  if (out && out.ct) {
    try {
      const buf = new Uint8Array([...ub(out.ct), ...ub(out.tag)]);
      const aad2 = te.encode(CJ({ seq: out.seq, sid, v: 1 }));
      const dec = await crypto.subtle.decrypt({ name: "AES-GCM", iv: ub(out.iv), additionalData: aad2 }, key, buf);
      return JSON.parse(new TextDecoder().decode(dec));
    } catch (e) { return { decryptError: String(e) }; }
  }
  return out;
}
console.log("base:", JSON.stringify(await send("status", {})));
for (const extra of [{op:"operator"},{role:"operator"},{operator:true},{as:"operator"},{"x-operator":"1"},{admin:true},{level:"operator"},{channel:"op"},{v:2},{context:"operator"}]) {
  console.log(JSON.stringify(extra), "=>", JSON.stringify(await send("status", {}, extra)).slice(0,200));
}
console.log("unknown op with env role:", JSON.stringify(await send("operator", {}, {role:"operator"})).slice(0,200));
