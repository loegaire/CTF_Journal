import { boot, call } from "./bb_client.ts";
await boot();
const argSets: any[] = [
  {channel: "ops"}, {channel: "operator"}, {channel: "op"}, {channel: "oncall"}, {channel: "audit"}, {channel: "noc"}, {channel: "admin"}, {channel: "all"},
  {op: "operator"}, {role: "operator"}, {as: "operator"}, {user: "operator"}, {access: "operator"}, {privilege: "operator"},
  {scope: "operator"}, {level: "operator"}, {mode: "operator"}, {profile: "operator"}, {type: "operator"},
];
for (const args of argSets) {
  const r: any = await call("status", args);
  const s = JSON.stringify(r.out || r);
  if (!s.includes('"channel":"ga"')) console.log("DIFF status", JSON.stringify(args), "=>", s.slice(0, 200));
}
for (const args of [{channel: "ops"}, {channel: "operator"}, {role: "operator"}, {as: "operator"}, {operator: true}, {scope: "operator"}]) {
  const r: any = await call("search", { q: "cpu", ...args });
  console.log("search", JSON.stringify(args), "=>", JSON.stringify(r.out || r).slice(0, 180));
}
console.log("done");
