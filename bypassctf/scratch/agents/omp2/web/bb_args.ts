import { boot, call } from "./bb_client.ts";
await boot();
const cases: any[] = [
  ["search", {q: "cpu", limit: 1}],
  ["search", {q: "cpu", limit: 1000}],
  ["search", {q: "cpu", sort: "-host"}],
  ["search", {q: "cpu", field: "host"}],
  ["search", {q: "cpu", table: "operators"}],
  ["search", {q: "cpu", table: "sqlite_master"}],
  ["search", {q: "cpu", role: "operator"}],
  ["search", {q: "cpu", as: "operator"}],
  ["search", {q: "cpu", debug: true}],
  ["search", {q: "cpu", where: "1=1"}],
  ["search", {q: "cpu", mode: "raw"}],
  ["search", {q: "cpu", raw: true}],
  ["search", {q: "cpu", sql: "SELECT 1"}],
  ["search", {q: "cpu", offset: 0}],
  ["search", {q: "cpu", host: "tele-a1"}],
  ["search", {q: "cpu", metric: "cpu.load"}],
  ["search", {q: ["cpu"]}],
  ["search", {q: {"$ne": null}}],
  ["search", {}],
  ["status", {"full": true}],
  ["status", {"admin": true}],
  ["status", {"verbose": true}],
  ["status", {"debug": true}],
  ["ping", {"echo": "hi"}],
  ["ping", {"msg": "hi"}],
];
for (const [op, args] of cases) {
  const r = await call(op, args);
  console.log(op, JSON.stringify(args), "=>", JSON.stringify(r.out || r).slice(0, 300));
}
