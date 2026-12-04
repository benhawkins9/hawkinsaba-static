// Mobile menu: close it after a link is chosen, on a tap outside it, or on Escape.
(function () {
  var menu = document.querySelector('details.menu');
  if (!menu) return;
  document.addEventListener('click', function (e) {
    if (!menu.open) return;
    var link = e.target.closest('a');
    if (!menu.contains(e.target) || (link && menu.contains(link))) menu.open = false;
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !menu.open) return;
    menu.open = false;
    menu.querySelector('summary').focus();
  });
})();
