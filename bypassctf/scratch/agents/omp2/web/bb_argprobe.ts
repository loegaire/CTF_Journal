import { boot, call } from "./bb_client.ts";
await boot();
const tests: any[] = [
  ["status", {node: "tele-a1"}],
  ["status", {node: "/etc/passwd"}],
  ["status", {node: "../../etc/passwd"}],
  ["status", {name: "x"}],
  ["status", {path: "/etc/passwd"}],
  ["status", {file: "/etc/passwd"}],
  ["status", {host: "tele-a1"}],
  ["status", {detail: "full"}],
  ["status", {verbose: 1}],
  ["ping", {node: "tele-a1"}],
  ["ping", {host: "137.0.0.1"}],
];
for (const [op, args] of tests) {
  const r: any = await call(op, args);
  console.log(op, JSON.stringify(args), "=>", JSON.stringify(r.out || r).slice(0, 250));
}
