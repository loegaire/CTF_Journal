const { buildCover } = (() => {
  // minimal inline copy of the cover generator
  function deBruijn(k,n){const a=new Array(k*n).fill(0),seq=[];(function db(t,p){if(t>n){if(n%p===0)for(let j=1;j<=p;j++)seq.push(a[j]);}else{a[t]=a[t-p];db(t+1,p);for(let j=a[t-p]+1;j<k;j++){a[t]=j;db(t+1,t);}}})(1,1);return seq;}
  function splitCover(seq,noteLen,alphabet){const L=seq.length,step=noteLen-2,notes=[];for(let start=0;start<L;start+=step){let s='';for(let i=0;i<noteLen;i++)s+=alphabet[seq[(start+i)%L]];notes.push(s);if(start+step>=L)break;}return notes;}
  function buildCover(alphabet,lens){const seq=deBruijn(alphabet.length,3);let notes=[];for(const l of lens)notes=notes.concat(splitCover(seq,l,alphabet));return notes;}
  return {buildCover};
})();
const A = process.argv[2];
const notes = buildCover(A, [761,761,762]);
for (const n of notes) console.log(n);
