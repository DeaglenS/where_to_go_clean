
/**
 * Very small drag-and-drop reordering for Django TabularInline.
 * It sets sequential values into the hidden/visible `position` inputs.
 */
(function () {
  function ready(fn) {
    if (document.readyState !== 'loading'){ fn(); }
    else { document.addEventListener('DOMContentLoaded', fn); }
  }

  ready(function () {
    var inlines = document.querySelectorAll('div.inline-group tbody');
    inlines.forEach(function (tbody) {
      tbody.querySelectorAll('tr.form-row').forEach(function (row) {
        row.draggable = true;
        row.addEventListener('dragstart', function (e) {
          e.dataTransfer.setData('text/plain', 'dragging');
          row.classList.add('dragging');
        });
        row.addEventListener('dragend', function () {
          row.classList.remove('dragging');
          renumber(tbody);
        });
        row.addEventListener('dragover', function (e) {
          e.preventDefault();
          var dragging = tbody.querySelector('.dragging');
          var after = getDragAfterElement(tbody, e.clientY);
          if (after == null) {
            tbody.appendChild(dragging);
          } else {
            tbody.insertBefore(dragging, after);
          }
        });
      });
    });

    function getDragAfterElement(container, y) {
      const els = [...container.querySelectorAll('tr.form-row:not(.dragging)')];
      return els.reduce((closest, child) => {
        const box = child.getBoundingClientRect();
        const offset = y - box.top - box.height / 2;
        if (offset < 0 && offset > closest.offset) {
          return { offset: offset, element: child };
        } else {
          return closest;
        }
      }, { offset: Number.NEGATIVE_INFINITY }).element;
    }

    function renumber(tbody) {
      var rows = tbody.querySelectorAll('tr.form-row');
      rows.forEach(function (row, idx) {
        var input = row.querySelector('input[name$="-position"]');
        if (input) { input.value = idx; }
      });
    }
  });
})();
