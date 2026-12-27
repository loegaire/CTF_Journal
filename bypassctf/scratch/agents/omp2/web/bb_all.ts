import { boot, call } from "./bb_client.ts";
await boot();
const r: any = await call("search", { q: "" });
console.log(JSON.stringify(r.out, null, 1));
