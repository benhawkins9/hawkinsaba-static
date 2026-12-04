// Close open menus after a link is chosen or a tap outside the menu.
(function () {
  const menus = Array.from(document.querySelectorAll('details[data-menu]')).reverse();
  document.addEventListener('click', function (event) {
    const link = event.target.closest('a');
    for (const menu of menus) {
      if (menu.open && (link || !menu.contains(event.target))) menu.open = false;
    }
  });
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    const menu = menus.find(item => item.open && item.contains(document.activeElement));
    if (menu) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
})();

// Keep inquiry details on the device until the visitor sends the prepared text.
document.querySelectorAll('form[data-text-contact]').forEach(function (form) {
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    const name = form.elements.name.value.trim();
    const email = form.elements.email.value.trim();
    const phone = form.elements.phone.value.trim();
    const message = `Hi Jessie, I'd like to talk about your services.\nName: ${name}\nEmail: ${email}\nPhone: ${phone}`;
    const draft = form.querySelector('.contact-draft');
    draft.querySelector('textarea').value = message;
    draft.hidden = false;
    form.querySelector('.contact-fallback').hidden = false;

    const appleMobile = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    const separator = appleMobile ? '&' : '?';
    window.location.href = `${form.dataset.textContact}${separator}body=${encodeURIComponent(message)}`;
  });
  form.hidden = false;
});
