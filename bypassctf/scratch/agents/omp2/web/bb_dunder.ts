import { boot, call } from "./bb_client.ts";
await boot();
const ops = ["__class__","__dict__","__init__","__getattr__","__dir__","__doc__","_status","_search","_ping","STATUS","Status","Search","PING","op.status","op.search","op.ping","gateway.status","gw.status","telemetry.status","telemetry.search","metric.search","metrics.search","query","sql.query","db.query","telem.search","operator.elevate","auth.operator","operator_auth","operator-token","op_token","elevate_op","become","impersonate","assume","switch","role","roles","whoami","who_am_i","identity","principal","access_token","operator_token","operator-key","operator_key","apikey","api_key"];
for (const op of ops) {
  const r: any = await call(op, {});
  const s = JSON.stringify(r.out || r).slice(0, 200);
  if (!s.includes('"bad envelope"')) console.log("DIFF", op, "=>", s);
  else console.log("same", op);
}
