import {matches, normalize, comparisonIds} from './model.mjs';

const form = document.querySelector('#search');
const cases = [...document.querySelectorAll('[data-case]')].map(element => ({
  element, ...element.dataset, text: normalize([...element.querySelectorAll('.case-meta,.name,.name + span,.details,.brief h3,.brief p')].map(n => n.textContent).join(' '))
}));
const keys = ['q', 'stage', 'practice', 'year'];
const records = new Map(cases.map(({element}) => [element.id, element]));
const tray = document.querySelector('#comparison');
const selections = document.querySelector('#selections');
let chosen = [];

function jumpTo(selector) {
  const target = document.querySelector(selector);
  target.focus({preventScroll: true});
  target.scrollIntoView({block: 'start'});
}

function displayName(record) {
  return record.querySelector('.name').textContent + ', ' + record.querySelector('time').dateTime;
}

function setSelection(ids) {
  chosen = ids;
  const url = new URL(location.href);
  if (ids.length) url.searchParams.set('compare', ids.join(','));
  else url.searchParams.delete('compare');
  if (records.has(url.hash.slice(1))) url.hash = '';
  history.replaceState(null, '', url);
  renderComparison();
  jumpTo(ids.length ? '#comparison-title' : '#list-heading');
}

function comparisonCard(id) {
  const source = records.get(id);
  const card = document.createElement('article');
  const heading = document.createElement('h3');
  heading.textContent = source.querySelector('.name').textContent;
  const summary = document.createElement('p');
  summary.textContent = source.querySelector('.name + span').textContent;
  const outcome = document.createElement('details');
  const toggle = document.createElement('summary');
  toggle.textContent = 'What happened';
  outcome.append(toggle, source.querySelector('.brief h3:nth-of-type(2) + p').cloneNode(true));
  const link = source.querySelector('.more').cloneNode(true);
  link.textContent = 'Open case page →';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = 'Remove';
  remove.setAttribute('aria-label', 'Remove ' + displayName(source));
  remove.addEventListener('click', () => setSelection(chosen.filter(other => other !== id)));
  card.append(source.querySelector('.case-meta').cloneNode(true), heading,
    source.querySelector('.details').cloneNode(true), summary, outcome, link, remove);
  return card;
}

function renderComparison() {
  tray.hidden = !chosen.length;
  document.querySelector('#selection-note').textContent = chosen.length === 1
    ? 'Choose another case below. You can change filters without losing your first choice.'
    : 'Each stage reflects its index date. An investigation alone does not establish wrongdoing.';
  selections.replaceChildren(...chosen.map(comparisonCard));
  for (const [id, record] of records) {
    const button = record.querySelector('.compare');
    const selected = chosen.includes(id);
    const label = selected ? 'Remove' : chosen.length === 2 ? 'View pair' : 'Compare';
    button.textContent = label;
    button.classList.toggle('selected', selected);
    button.setAttribute('aria-label', label === 'View pair' ? label : label + ' ' + displayName(record));
  }
}

for (const [id, record] of records) {
  const button = document.createElement('button');
  button.className = 'compare';
  button.type = 'button';
  button.addEventListener('click', () => {
    if (chosen.includes(id)) setSelection(chosen.filter(other => other !== id));
    else if (chosen.length === 2) jumpTo('#comparison-title');
    else setSelection([...chosen, id]);
  });
  record.append(button);
}
document.querySelector('#clear-pair').addEventListener('click', () => setSelection([]));
document.querySelector('.hint').textContent = 'Open a case to read it here or choose Compare on two cases to see them together.';


function restore() {
  const params = new URL(location.href).searchParams;
  for (const key of keys) form.elements[key].value = (params.get(key) || '').slice(0, 160);
  chosen = comparisonIds(params.get('compare'), records);
  renderComparison();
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
    if (cases.some(({element}) => element.id === url.hash.slice(1))) url.hash = '';
    history.replaceState(null, '', url);
  }
}
form.addEventListener('submit', event => {
  event.preventDefault();
  render(true);
  jumpTo('#list-heading');
});
form.addEventListener('input', () => render(true));
form.addEventListener('reset', () => requestAnimationFrame(() => render(true)));
function reveal() {
  const entry = cases.find(({element}) => element.id === location.hash.slice(1));
  if (entry && !entry.element.hidden) entry.element.querySelector('details').open = true;
}
window.addEventListener('hashchange', reveal);
window.addEventListener('popstate', restore);
restore();
form.hidden = false;
const find = document.createElement("a");
find.href = "#search";
find.textContent = "Search ↓";
find.addEventListener("click", event => {
  event.preventDefault();
  form.scrollIntoView({block:"start"});
  form.elements.q.focus({preventScroll:true});
});
document.querySelector("header a").after(find);
reveal();
