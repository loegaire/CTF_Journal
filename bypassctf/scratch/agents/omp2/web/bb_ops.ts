import { boot, call } from "./bb_client.ts";
await boot();
const ops = ["help","whoami","me","operator","login","auth","token","tokens","admin","debug","exec","read","get","flag","metrics","nodes","config","rules","list","ops","query","sql","search2","export","dump","backup","impersonate","sudo","register","session","keys"];
for (const op of ops) {
  const r = await call(op, {});
  const s = JSON.stringify(r.out || r);
  console.log(op.padEnd(12), "=>", s.slice(0, 220));
}
// sql error behavior
for (const q of ["'", '"', "\\", "')", "' OR '1'='1", "' OR 1=1 -- ", "x' OR '1'='1"]) {
  const r = await call("search", { q });
  console.log("Q", JSON.stringify(q), "=>", JSON.stringify(r.out || r).slice(0, 400));
}
