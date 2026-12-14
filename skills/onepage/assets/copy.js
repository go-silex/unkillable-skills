(() => {
  const actions = document.getElementById('onepage-actions');
  const link = actions.querySelector('a');
  const button = actions.querySelector('button');
  const status = actions.querySelector('[aria-live]');
  if (!navigator.clipboard || !navigator.clipboard.writeText) return;
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(decodeURIComponent(link.getAttribute('href').split(',')[1]));
      status.textContent = status.dataset.copied;
    } catch {
      status.textContent = status.dataset.failed;
    }
  });
})();
