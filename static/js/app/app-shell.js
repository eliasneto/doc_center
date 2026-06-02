(function () {
  var shell = document.querySelector('[data-module="dc-app-shell"]');

  if (!shell) {
    return;
  }

  var toggle = shell.querySelector('[data-sidebar-toggle]');

  if (!toggle) {
    return;
  }

  toggle.addEventListener('click', function () {
    shell.classList.toggle('is-sidebar-open');
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      shell.classList.remove('is-sidebar-open');
    }
  });
})();
