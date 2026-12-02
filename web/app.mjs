import {matches} from './model.mjs';

const form = document.querySelector('#search');
const cases = [...document.querySelectorAll('[data-case]')].map(element => ({
  element, ...element.dataset, text: element.textContent.toLocaleLowerCase('en-CA')
}));
const keys = ['q', 'stage', 'practice', 'year'];

function restore() {
  const params = new URL(location.href).searchParams;
  for (const key of keys) form.elements[key].value = (params.get(key) || '').slice(0, 160);
  render(false);
}
function render(updateUrl) {
  const filters = Object.fromEntries(new FormData(form));
  let count = 0;
  for (const entry of cases) {
    entry.element.hidden = !matches(entry, filters);
    if (!entry.element.hidden) count++;
  }
  document.querySelector('#status').textContent = count + (count === 1 ? ' entry' : ' entries') + ' of ' + cases.length;
  document.querySelector('#empty').hidden = count > 0;
  if (updateUrl) {
    const url = new URL(location.href);
    for (const key of keys) {
      if (filters[key]) url.searchParams.set(key, filters[key]);
      else url.searchParams.delete(key);
    }
    history.replaceState(null, '', url);
  }
}
form.addEventListener('submit', event => { event.preventDefault(); render(true); });
form.addEventListener('input', () => render(true));
form.addEventListener('reset', () => requestAnimationFrame(() => render(true)));
window.addEventListener('popstate', restore);
restore();
form.hidden = false;
