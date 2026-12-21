/* Closes the Higherd sites menu on Escape and on a click outside. It opens without JavaScript (details element). */
(function () {
  var menus = document.querySelectorAll('details.hg-menu');
  Array.prototype.forEach.call(menus, function (m) {
    document.addEventListener('click', function (e) { if (m.open && !m.contains(e.target)) m.open = false; });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && m.open) { m.open = false; m.querySelector('summary').focus(); }
    });
  });
})();
