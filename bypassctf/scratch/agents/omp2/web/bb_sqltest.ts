import { boot, call } from "./bb_client.ts";
await boot();
for (const q of ["cpu", "%", "_", "' OR 1=1 -- ", "'); SELECT 1 --", "%' UNION SELECT 1,2,3 --"]) {
  const r: any = await call("search", { q });
  console.log("Q=", JSON.stringify(q), "=>", JSON.stringify(r.out || r).slice(0, 500));
}
