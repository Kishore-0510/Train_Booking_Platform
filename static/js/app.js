(() => {
  // Table filtering: <table data-filter-input="#someInput">
  function wireTableFilters() {
    const tables = document.querySelectorAll("table[data-filter-input]");
    tables.forEach((table) => {
      const selector = table.getAttribute("data-filter-input");
      if (!selector) return;
      const input = document.querySelector(selector);
      if (!(input instanceof HTMLInputElement)) return;

      const tbody = table.querySelector("tbody");
      if (!tbody) return;

      const rows = Array.from(tbody.querySelectorAll("tr"));
      const apply = () => {
        const q = input.value.trim().toLowerCase();
        rows.forEach((row) => {
          const text = row.textContent ? row.textContent.toLowerCase() : "";
          row.style.display = q && !text.includes(q) ? "none" : "";
        });
      };
      input.addEventListener("input", apply);
      apply();
    });
  }

  // Simple confirm for buttons: data-confirm="Are you sure?"
  function wireConfirms() {
    document.addEventListener("click", (e) => {
      const target = e.target;
      if (!(target instanceof HTMLElement)) return;
      const msg = target.getAttribute("data-confirm");
      if (!msg) return;
      const ok = window.confirm(msg);
      if (!ok) {
        e.preventDefault();
        e.stopPropagation();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    wireTableFilters();
    wireConfirms();
  });
})();
