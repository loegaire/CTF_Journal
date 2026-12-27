(function () {
  function msg(t, ok) {
    var m = document.getElementById("msg");
    m.textContent = t;
    m.className = "mt-5 text-sm " + (ok ? "text-green" : "text-red");
  }
  document.querySelectorAll(".refund-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var orderId = btn.getAttribute("data-order");
      btn.disabled = true;
      fetch("/api/refund", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ orderId: orderId }),
      })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (d.ok) {
            document.getElementById("wallet").textContent = "$" + d.wallet;
            msg("Refund credited: $" + d.credited + ". New balance $" + d.wallet + ".", true);
            setTimeout(function () { location.reload(); }, 900);
          } else {
            msg(d.error || "Refund failed.", false);
            btn.disabled = false;
          }
        })
        .catch(function () { msg("Network error.", false); btn.disabled = false; });
    });
  });
})();
