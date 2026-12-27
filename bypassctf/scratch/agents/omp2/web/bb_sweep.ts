import { boot, call } from "./bb_client.ts";
await boot();
const ops = ["admin","login","logout","elevate","become_operator","operator_login","operator.login","op.login","o_login","auth","authenticate","signin","sign_in","user","users","whoami","me","profile","roles","role","grant","escalate","sudo","su","root","shell","exec","run","cmd","debug","eval","read","file","files","get","fetch","list","ls","cat","dump","export","backup","token","tokens","session","sessions","sid","guest","key","keys","secret","secrets","flag","flags","config","env","health","info","version","stats","stat","metrics","metric","rules","telemetry","nodes","node","hosts","host","hello","hi","boot","init","connect","disconnect","close","register","subscribe","watch","stream","logs","log","audit","events","event","alerts","alert","inspect","describe","schema","tables","table","db","database","opstatus","op_status","admin_status","operator_status","operator_status","operator_status","operatorstatus","getflag","get_flag","readflag","read_flag","operator","admin_panel","panel","backdoor","internal","system","sys","process","ps","env_vars","environ","vars","status_all","all","full","raw","verbose","validate","verify","check","probe","fetch_url","http","request"];
const seen: Record<string,string> = {};
for (const op of ops) {
  const r: any = await call(op, {});
  const s = r.out ? JSON.stringify(r.out).slice(0,120) : JSON.stringify({status:r.status, err:r.error}).slice(0,120);
  const key = s.replace(/"[^"]*"/g,'""').slice(0,60);
  seen[key] = (seen[key]||"") + op + ",";
  if (!(r.status === 400 && r.error === "bad envelope")) {
    console.log("DIFF", op, "=>", s);
  }
}
console.log("groups:");
for (const [k, v] of Object.entries(seen)) console.log(" ", v.slice(0,200), "=>", k.slice(0,80));
