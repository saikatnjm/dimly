// Shared script for Dimly's guide pages: the language switch (remembered with
// the home page's choice) and copy buttons on commands.
(function () {
  var buttons = document.querySelectorAll("[data-set-lang]");
  function setLang(lang) {
    document.documentElement.lang = lang;
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.setLang === lang)); });
    try { localStorage.setItem("dimly-lang", lang); } catch (e) {}
  }
  var saved = null;
  try { saved = localStorage.getItem("dimly-lang"); } catch (e) {}
  var browserBangla = (navigator.language || "").toLowerCase().indexOf("bn") === 0;
  setLang(saved || (browserBangla ? "bn" : "en"));
  buttons.forEach(function (b) { b.addEventListener("click", function () { setLang(b.dataset.setLang); }); });

  var copyIcon = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 012-2h10"/></svg>';
  var doneIcon = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>';
  document.querySelectorAll(".copy").forEach(function (button) {
    button.innerHTML = copyIcon;
    button.addEventListener("click", function () {
      var text = button.parentNode.querySelector("code").textContent;
      if (!navigator.clipboard) return;
      navigator.clipboard.writeText(text).then(function () {
        button.innerHTML = doneIcon;
        button.setAttribute("data-copied", "");
        setTimeout(function () { button.innerHTML = copyIcon; button.removeAttribute("data-copied"); }, 1600);
      }, function () {});
    });
  });
})();
