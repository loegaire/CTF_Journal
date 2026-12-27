import { boot, call } from "./bb_client.ts";
await boot();
const terms = ["operator","token","key","secret","flag","auth","admin","pass","pwd","cred","session","guest","access","op.","internal","debug","root","sudo","priv","role","user","identity","cert","hash","audit","telemetry","archive","backup","dump","trace","log"];
for (const t of terms) {
  const r: any = await call("search", { q: t });
  if (r.out && r.out.count > 0) console.log(t, "=>", JSON.stringify(r.out.rows).slice(0, 500));
}
console.log("done");
