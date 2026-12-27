// Blackbox encrypted gateway client (mirrors /assets/worker.min.js)
const BASE = process.env.BB_BASE || "http://20.207.193.56:8080";
const EC = { name: "ECDH", namedCurve: "P-256" };
const ALG = "AES-GCM";
const INFO = new TextEncoder().encode("blackbox:gw:v1");

const te = new TextEncoder();
const b64 = (b: Uint8Array) => Buffer.from(b).toString("base64");
const ub = (s: string) => new Uint8Array(Buffer.from(s, "base64"));

function CJ(o: any): string {
  const k = Object.keys(o).sort();
  let p: string[] = [];
  for (const x of k) {
    const v = o[x];
    p.push(JSON.stringify(x) + ":" + (typeof v === "object" && v !== null && !Array.isArray(v) ? CJ(v) : JSON.stringify(v)));
  }
  return "{" + p.join(",") + "}";
}

let key: CryptoKey, sid: string, n = 0;

async function post(path: string, body: any) {
  const r = await fetch(BASE + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
  const t = await r.text();
  let j: any; try { j = JSON.parse(t); } catch { j = { raw: t.slice(0, 300) }; }
  return { status: r.status, j };
}

export async function boot() {
  // 1. guest session
  const s = await post("/api/session", {});
  const guest_token = s.j.guest_token;
  // 2. ECDH keypair
  const kp = await crypto.subtle.generateKey(EC, true, ["deriveBits"]);
  const raw = await crypto.subtle.exportKey("raw", kp.publicKey);
  const hs = await post("/api/transport/handshake", { guest_token, client_pub: b64(new Uint8Array(raw)) });
  const j = hs.j;
  if (!j.server_pub) return { error: "handshake failed", hs };
  const sp = await crypto.subtle.importKey("raw", ub(j.server_pub), EC, false, []);
  const bits = await crypto.subtle.deriveBits({ name: "ECDH", public: sp }, kp.privateKey, 256);
  const ikm = await crypto.subtle.importKey("raw", bits, "HKDF", false, ["deriveBits"]);
  const kb = await crypto.subtle.deriveBits({ name: "HKDF", hash: "SHA-256", salt: ub(j.salt), info: INFO }, ikm, 256);
  key = await crypto.subtle.importKey("raw", kb, ALG, false, ["encrypt", "decrypt"]);
  sid = j.sid; n = 0;
  return { ok: true, sid, handshake: j };
}

export async function call(op: string, args: any = {}) {
  const seq = ++n;
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const pt = te.encode(CJ({ op, args }));
  const aad = te.encode(CJ({ seq, sid, v: 1 }));
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: ALG, iv, additionalData: aad }, key, pt));
  const env = { sid, seq, iv: b64(iv), ct: b64(ct.slice(0, -16)), tag: b64(ct.slice(-16)) };
  const r = await fetch(BASE + "/api/gateway", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(env) });
  const t = await r.text();
  let j: any; try { j = JSON.parse(t); } catch { return { status: r.status, raw: t.slice(0, 400) }; }
  if (j.error) return { status: r.status, error: j.error, j };
  try {
    const buf = new Uint8Array([...ub(j.ct), ...ub(j.tag)]);
    const aad2 = te.encode(CJ({ seq: j.seq, sid, v: 1 }));
    const out = await crypto.subtle.decrypt({ name: ALG, iv: ub(j.iv), additionalData: aad2 }, key, buf);
    return { status: r.status, j, out: JSON.parse(new TextDecoder().decode(out)) };
  } catch (e) {
    return { status: r.status, j, decryptError: String(e) };
  }
}

if (import.meta.main) {
  const bootRes = await boot();
  console.log("BOOT", JSON.stringify(bootRes).slice(0, 500));
  if (bootRes.ok) {
    for (const [op, args] of [["status", {}], ["ping", {}], ["search", { q: "cpu" }]] as any) {
      const r = await call(op, args);
      console.log("=== OP", op, JSON.stringify(r).slice(0, 900));
    }
  }
}

export async function sqli(q: string) { return await call("search", { q }); }
