export const sample = Object.freeze([
  { id: 'demo-breakfast', category: 'Meals', note: 'Had toast and fruit at breakfast.', next: '', at: '2026-11-13T00:30:00Z' },
  { id: 'demo-walk', category: 'Activity', note: 'Walked around the courtyard with family.', next: 'Ask if they would like company tomorrow.', at: '2026-11-13T01:15:00Z' }
]);

export const categories = ['Meals', 'Daily routine', 'Activity', 'Family coordination'];

export function makeEntry({ category, note, next }, id, at) {
  if (!categories.includes(category) || !note.trim() || note.trim().length > 500 || next.trim().length > 180) {
    throw new Error('Choose a category and enter a note of up to 500 characters.');
  }
  return { category, note: note.trim(), next: next.trim(), id, at };
}

export function handoff(entries, selected, formatDate) {
  return entries.filter(entry => selected.has(entry.id)).map(entry => {
    const followUp = entry.next ? '\nNext: ' + entry.next : '';
    return formatDate(entry.at) + ' · ' + entry.category + '\n' + entry.note + followUp;
  }).join('\n\n');
}

export function sourceOf(response) {
  const source = response.inferenceSource;
  return source === 'ON_DEVICE' || source === 'IN_CLOUD' ? source : 'UNREPORTED';
}
