/* Theme toggle — progressive enhancement.
   Without JS the form posts normally and the server redirects.
   With JS, the same POST returns JSON and nothing navigates. */
(() => {
  const form = document.querySelector('.theme-form');
  if (!form) return;

  const button = form.querySelector('.theme-toggle');
  const status = form.querySelector('[data-theme-status]');
  const root = document.documentElement;
  let transitionTimer;

  const startTransition = () => {
    root.classList.add('theme-switching');
    void root.offsetWidth;
    clearTimeout(transitionTimer);
    transitionTimer = setTimeout(() => root.classList.remove('theme-switching'), 300);
  };

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (button.disabled) return;
    button.disabled = true;

    try {
      const response = await fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
        headers: { 'X-Requested-With': 'fetch' },
        credentials: 'same-origin',
      });
      if (!response.ok) throw new Error('HTTP ' + response.status);

      const data = await response.json();
      startTransition();
      root.dataset.theme = data.theme;
      form.action = data.next_url;
      button.setAttribute('aria-label', data.label);
      button.setAttribute('title', data.label);
      if (status) status.textContent = data.status;
    } catch (error) {
      form.submit();
      return;
    } finally {
      button.disabled = false;
    }
  });
})();
