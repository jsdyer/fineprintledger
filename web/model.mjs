export function normalize(value) {
  return value.normalize('NFD').replace(/\p{M}/gu, '').replace(/[’']/g, '')
    .replace(/(?<=\d),(?=\d)/g, '').toLocaleLowerCase('en-CA').trim();
}

export function matches(record, filters) {
  const terms = normalize(filters.q).split(/\s+/).filter(Boolean);
  return ['stage', 'practice', 'year'].every(key => !filters[key] || record[key] === filters[key])
    && terms.every(term => record.text.includes(term));
}
