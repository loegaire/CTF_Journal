// search configurations: n=3, alphabet size s, three copies with note lengths d1..d3
// steps a_i = d_i - 2 must divide L = s^3; d1+d2+d3 = 2284 (so body = 4095)
function divisors(L) {
  const ds = [];
  for (let d = 1; d * d <= L; d++) if (L % d === 0) { ds.push(d); if (d !== L / d) ds.push(L / d); }
  return ds.sort((a, b) => a - b);
}
const TARGET = 2284;
const results = [];
for (let s = 20; s <= 95; s++) {
  const L = s ** 3;
  const ds = divisors(L).filter(d => d >= 1 && d <= 1022);
  const set = new Set(ds);
  let best = null;
  for (let i = 0; i < ds.length; i++) {
    for (let j = i; j < ds.length; j++) {
      const need = TARGET - (ds[i] + 2) - (ds[j] + 2) - 2; // third step
      if (need <= 0) continue;
      if (set.has(need)) {
        const notes = L / ds[i] + L / ds[j] + L / need;
        if (!best || notes < best.notes) best = { a: ds[i], b: ds[j], c: need, notes };
      }
    }
  }
  if (best) results.push({ s, L, ...best });
}
results.sort((a, b) => a.notes - b.notes);
console.log(results.slice(0, 15));
