(function () {
  // Staff integrity proof, computed in-browser. A pure-HTTP client must reproduce
  // this exact pipeline (challenge reversal + capability binding + version salt)
  // to be served the ledger. The algorithm lives only here, in the client bundle.
  var LEDGER_SALT = "lumora-ledger-v1";

  function hex(buf) {
    var b = new Uint8Array(buf), s = "";
    for (var i = 0; i < b.length; i++) s += b[i].toString(16).padStart(2, "0");
    return s;
  }
  async function sha256hex(str) {
    var data = new TextEncoder().encode(str);
    var dig = await crypto.subtle.digest("SHA-256", data);
    return hex(dig);
  }
  async function proofFor(challenge, caps) {
    var reversed = challenge.split("").reverse().join("");
    var capStr = caps.slice().sort().join(",");
    var material = reversed + "|" + capStr + "|" + LEDGER_SALT;
    return await sha256hex(material);
  }

  function render(rows) {
    var el = document.getElementById("ledger");
    var html = '<table class="w-full"><thead><tr class="bg-gray-1 text-left text-xs text-dark-4 uppercase">' +
      '<th class="py-2 px-3">Account</th><th class="py-2 px-3">Type</th><th class="py-2 px-3">Amount</th><th class="py-2 px-3">Note</th></tr></thead><tbody>';
    rows.forEach(function (r) {
      html += '<tr class="border-b border-gray-3"><td class="py-2 px-3">' + r.account + '</td><td class="py-2 px-3">' + r.type +
        '</td><td class="py-2 px-3">' + r.amount + '</td><td class="py-2 px-3 font-mono text-xs text-dark">' + r.note + '</td></tr>';
    });
    html += "</tbody></table>";
    el.innerHTML = html;
  }

  (async function () {
    var status = document.getElementById("status");
    try {
      var proof = await proofFor(window.__LCHAL__ || "", window.__CAPS__ || []);
      status.textContent = "proof ok · loading ledger";
      var r = await fetch("/api/internal/ledger", { headers: { "x-ledger-proof": proof } });
      var d = await r.json();
      if (!d.ok) { document.getElementById("ledger").textContent = d.error || "Access denied."; status.textContent = "denied"; return; }
      render(d.rows);
      status.textContent = "loaded " + d.rows.length + " rows";
    } catch (e) {
      document.getElementById("ledger").textContent = "Error: " + e;
      status.textContent = "error";
    }
  })();
})();
