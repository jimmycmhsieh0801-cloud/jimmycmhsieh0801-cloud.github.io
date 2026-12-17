// 非冷凍方案一／二、非蝦皮小舖；5.5% 與 4% 為示例，實際分類及加收依後台填入。
/* Taiwan Financial & Utility Hub - UI v2 (Exact-parity Hero Preview + Filter) */
(function () {
  "use strict";

  // 1. Reading progress bar
  var bar = document.getElementById("twUiProgress");
  if (bar) {
    var updateProgress = function () {
      var doc = document.documentElement;
      var scrollTop = window.scrollY || doc.scrollTop || 0;
      var maxScroll = (doc.scrollHeight || 0) - window.innerHeight;
      var pct = maxScroll > 0 ? Math.min(100, Math.max(0, (scrollTop / maxScroll) * 100)) : 0;
      bar.style.width = pct.toFixed(1) + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
  }

  // 2. Hero live Shopee preview (exact same formula as calcShopeeMargin in tw_ecommerce_margin_calc/app.js)
  var slider = document.getElementById("twUiPreviewPrice");
  if (slider) {
    var netEl = document.getElementById("twUiPreviewNet");
    var subEl = document.getElementById("twUiPreviewSub");
    var linkEl = document.getElementById("twUiPreviewLink");
    var updatePreview = function () {
      var s = Math.max(100, Number(slider.value) || 1000);
      var c = Math.round(s * 0.5);
      var comm = s * 0.055;
      var promo = s * 0.04;
      var payFee = (s + 60) * 0.025;
      var plan = s >= 1000 ? "cap" : "pct";
      var freeShipFee = (plan === "cap" && s > 99) ? 65 : s * 0.065;
      var totalFee = Math.round(comm + promo) + Math.round(payFee) + Math.round(freeShipFee);
      var feePct = Math.round((totalFee / s) * 1000) / 10;
      var netProfit = Math.round(s - c - totalFee);
      if (netEl) netEl.textContent = "NT$ " + netProfit.toLocaleString();
      if (subEl) {
        subEl.textContent = "售價 NT$ " + s.toLocaleString() + "｜非冷凍示例：成本50%、成交5.5%、其他4%｜總抽成 NT$ " + totalFee.toLocaleString() + " (" + feePct + "%)";
      }
      if (linkEl) {
        linkEl.href = "https://jimmycmhsieh0801-cloud.github.io/tw-ecommerce-margin-calc/?sellPrice=" + s + "&costPrice=" + c + "&freeShipPlan=" + plan;
      }
    };
    slider.addEventListener("input", updatePreview);
    updatePreview();
  }

  // 3. Category tabs & live search
  var tabs = document.querySelectorAll(".tw-ui-tab");
  var searchInput = document.getElementById("twUiSearch");
  var items = document.querySelectorAll("[data-tw-cat]");
  if (tabs.length && items.length) {
    var activeCat = "all";
    var applyFilter = function () {
      var q = searchInput ? (searchInput.value || "").trim().toLowerCase() : "";
      items.forEach(function (el) {
        var cat = el.getAttribute("data-tw-cat") || "other";
        var txt = (el.textContent || "").toLowerCase();
        var catMatch = activeCat === "all" || cat === activeCat;
        var qMatch = !q || txt.indexOf(q) !== -1;
        if (catMatch && qMatch) {
          el.classList.remove("tw-ui-hidden");
        } else {
          el.classList.add("tw-ui-hidden");
        }
      });
    };
    tabs.forEach(function (btn) {
      btn.addEventListener("click", function () {
        tabs.forEach(function (b) { b.classList.remove("active"); });
        btn.classList.add("active");
        activeCat = btn.getAttribute("data-cat") || "all";
        applyFilter();
      });
    });
    if (searchInput) {
      searchInput.addEventListener("input", applyFilter);
    }
  }
})();
