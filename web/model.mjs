export function matches(record, filters) {
  const terms = filters.q.trim().toLocaleLowerCase('en-CA').split(/\s+/).filter(Boolean);
  return ['stage', 'practice', 'year'].every(key => !filters[key] || record[key] === filters[key])
    && terms.every(term => record.text.includes(term));
}
