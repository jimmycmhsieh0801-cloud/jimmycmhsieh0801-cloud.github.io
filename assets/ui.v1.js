/* Taiwan Practical Calculator Hub - Progressive Enhancement UI v1 */
(function () {
  "use strict";

  // 1. Reading progress bar (on article/guide pages)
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

  // 2. Hub Index category tabs & live search filter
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
