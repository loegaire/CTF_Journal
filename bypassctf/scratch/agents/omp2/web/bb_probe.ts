import { boot, call } from "./bb_client.ts";
const qs = ["", "%", "load", "tele", "cpu%", "_pu", "cpu.load", "zqx", "' OR 1=1 -- ", "') OR 1=1 -- ", "x' UNION SELECT 1,2,3 -- "];
for (const q of qs) {
  await boot();
  const r = await call("search", { q });
  console.log("Q", JSON.stringify(q), "=>", JSON.stringify(r.out || r).slice(0, 500));
  console.log("   rawstatus:", r.status);
}
