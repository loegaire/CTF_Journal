// Generate de Bruijn-based padding notes and verify constant matching length.
function deBruijn(k, n) {
  // k = alphabet size, n = order; returns array of symbol indices length k^n
  const a = new Array(k * n).fill(0);
  const seq = [];
  function db(t, p) {
    if (t > n) {
      if (n % p === 0) for (let j = 1; j <= p; j++) seq.push(a[j]);
    } else {
      a[t] = a[t - p];
      db(t + 1, p);
      for (let j = a[t - p] + 1; j < k; j++) {
        a[t] = j;
        db(t + 1, t);
      }
    }
  }
  db(1, 1);
  return seq;
}

function splitCover(seq, noteLen, alphabet) {
  // cyclic sequence; notes of noteLen with (n-1)=2 overlap; each trigram in exactly one note
  const L = seq.length;
  const step = noteLen - 2;
  const notes = [];
  for (let start = 0; start < L; start += step) {
    let s = '';
    for (let i = 0; i < noteLen; i++) s += alphabet[seq[(start + i) % L]];
    notes.push(s);
    if (start + step >= L) break;
  }
  return notes;
}

function verify(notes, alphabet, n) {
  // For every n-gram over alphabet, compute sum of lengths of notes containing it.
  const sums = new Map();
  for (const note of notes) {
    for (let i = 0; i + n <= note.length; i++) {
      const g = note.slice(i, i + n);
      // count each distinct ngram once per note
      sums.set(g, (sums.get(g) || 0)); // ensure key
    }
  }
  // More efficient: for each note, set of ngrams, add note length once per ngram
  const add = new Map();
  for (const note of notes) {
    const seen = new Set();
    for (let i = 0; i + n <= note.length; i++) seen.add(note.slice(i, i + n));
    for (const g of seen) add.set(g, (add.get(g) || 0) + note.length);
  }
  const vals = new Set(add.values());
  return { distinct: add.size, expected: Math.pow(alphabet.length, n), values: [...vals].slice(0, 10), constant: vals.size === 1 };
}

const alphabet = process.argv[2] || 'abcdefghij_';
const n = 3;
const seq = deBruijn(alphabet.length, n);
console.log('alphabet size', alphabet.length, 'seq len', seq.length);

// three copies: two full 1024, one 236
const cover = [
  ...splitCover(seq, 1024, alphabet),
  ...splitCover(seq, 1024, alphabet),
  ...splitCover(seq, 236, alphabet),
];
console.log('notes:', cover.length, 'total chars', cover.reduce((a, b) => a + b.length, 0));
const v = verify(cover, alphabet, n);
console.log('verify:', JSON.stringify(v));
// with 25 overhead per note
if (v.constant) {
  const [m] = v.values;
  console.log('matched sum', m, 'plus overhead', m + 3 * 25, 'body', 1736 + m + 3 * 25);
}
