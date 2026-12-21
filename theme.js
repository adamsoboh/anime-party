/* Light/dark mode. Light by default; the choice is kept on this device only (localStorage "ap-mode").
   Loaded in <head> so the page paints in the right mode with no flash. Any element with data-mode-toggle flips it. */
(function () {
  var K = "ap-mode", d = document.documentElement;
  function get() { try { return localStorage.getItem(K) === "dark" ? "dark" : "light"; } catch (e) { return "light"; } }
  function apply(m) { d.setAttribute("data-mode", m); }
  apply(get());
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-mode-toggle]");
    if (!b) return;
    var m = d.getAttribute("data-mode") === "dark" ? "light" : "dark";
    apply(m);
    try { localStorage.setItem(K, m); } catch (err) {}
  });
  window.addEventListener("storage", function (e) { if (e.key === K) apply(get()); });
})();
