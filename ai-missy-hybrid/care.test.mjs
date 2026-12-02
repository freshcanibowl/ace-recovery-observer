import test from 'node:test';
import assert from 'node:assert/strict';
import { makeEntry, handoff, sample, sourceOf } from './care.mjs';

test('normalizes valid input and rejects blank or oversized notes', () => {
  const entry = makeEntry({ category: 'Meals', note: ' toast ', next: ' ask tomorrow ' }, '1', '2026-11-13');
  assert.equal(entry.note, 'toast');
  assert.equal(entry.next, 'ask tomorrow');
  for (const note of ['   ', 'a'.repeat(501)]) {
    assert.throws(() => makeEntry({ category: 'Meals', note, next: '' }, '1', '2026-11-13'));
  }
});

test('handoff includes only selected entries and preserves the stated next action', () => {
  const text = handoff(sample, new Set(['demo-walk']), at => at);
  assert.match(text, /Next: Ask if they would like company tomorrow\./);
  assert.doesNotMatch(text, /toast/);
  assert.equal(handoff(sample, new Set(), at => at), '');
});

test('inference source is never inferred from the configured mode', () => {
  assert.equal(sourceOf({ inferenceSource: 'ON_DEVICE' }), 'ON_DEVICE');
  assert.equal(sourceOf({ inferenceSource: 'IN_CLOUD' }), 'IN_CLOUD');
  assert.equal(sourceOf({ mode: 'PREFER_ON_DEVICE' }), 'UNREPORTED');
});
