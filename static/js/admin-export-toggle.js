// «Выбрать все» в форме экспорта админки. Вынесено из inline onchange: CSP запрещает inline-обработчики.
document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.querySelector(".select-toggle");
  if (!toggle) return;
  toggle.addEventListener("change", function () {
    document.querySelectorAll('.selectable-field-export-row input[type="checkbox"]').forEach(function (cb) {
      cb.checked = toggle.checked;
    });
  });
});
