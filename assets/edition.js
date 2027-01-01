(() => {
  const date = new Date();
  const year = Math.max(2027, date.getUTCFullYear());
  const quarter = Math.floor(date.getUTCMonth() / 3) + 1;
  const stamp = new Date(Date.UTC(year, date.getUTCMonth(), 1)).toISOString().slice(0, 10);
  document.querySelectorAll('[data-wg-year]').forEach((node) => {
    node.textContent = String(year);
  });
  document.querySelectorAll('[data-wg-edition]').forEach((node) => {
    node.textContent = `Longitudinal Open Research · Updated Q${quarter} ${year}`;
    node.setAttribute('datetime', stamp);
  });
})();
