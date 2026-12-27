(function () {
  var form = document.getElementById("apply-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var fd = new FormData(form);
      // The storefront submits exactly what the form collects: a plain profile.
      var payload = { store: fd.get("store") || "", profile: { description: fd.get("description") || "" } };
      fetch("/api/seller/apply", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          alert(d.ok ? ("Approved! Store #" + d.storeId) : (d.error || "Application failed"));
          if (d.ok) location.reload();
        })
        .catch(function () { alert("Network error"); });
    });
  }

  var bulk = document.getElementById("bulk-btn");
  if (bulk) {
    bulk.addEventListener("click", function () {
      var manifest = document.getElementById("manifest").value;
      var sig = document.getElementById("sig").value;
      var out = document.getElementById("bulk-msg");
      fetch("/api/seller/bulk", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        // manifest is sent as a raw STRING so the exact signed bytes are preserved.
        body: JSON.stringify({ manifest: manifest, sig: sig }),
      })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          out.textContent = d.ok ? ("Applied " + d.applied + " update(s) to store #" + d.store + (d.note ? " — " + d.note : ""))
                                 : (d.error || "Failed");
          out.className = "mt-4 text-sm " + (d.ok ? "text-green" : "text-red");
        })
        .catch(function () { out.textContent = "Network error"; out.className = "mt-4 text-sm text-red"; });
    });
  }
})();
