const header = document.querySelector('.site-header');
const menuButton = header.querySelector('.menu-toggle');
const navigation = header.querySelector('#mobile-nav');

function setMenu(open) {
  navigation.hidden = !open;
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? menuButton.dataset.closeLabel : menuButton.dataset.openLabel);
}

menuButton.addEventListener('click', () => setMenu(navigation.hidden));
header.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !navigation.hidden) {
    setMenu(false);
    menuButton.focus();
  }
});
matchMedia('(min-width: 1024px)').addEventListener('change', event => {
  if (event.matches) setMenu(false);
});
function updateHeader() {
  header.classList.toggle('scrolled', window.scrollY > 4);
}
window.addEventListener('scroll', updateHeader, { passive: true });
updateHeader();
