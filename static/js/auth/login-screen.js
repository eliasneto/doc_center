document.addEventListener("DOMContentLoaded", function () {
  var module = document.querySelector('[data-module="dc-auth-login"]');
  if (!module) {
    return;
  }

  module.querySelectorAll("input").forEach(function (input) {
    var syncValueState = function () {
      if (input.value) {
        input.dataset.filled = "true";
      } else {
        delete input.dataset.filled;
      }
    };

    input.addEventListener("input", syncValueState);
    syncValueState();
  });
});
