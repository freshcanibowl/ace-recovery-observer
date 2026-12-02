import { categories, handoff, makeEntry, sample } from './care.mjs';
import { configured, prepareLocal, runHybridDemo, shortenLocally } from './firebase.mjs';

const byId = id => document.getElementById(id);
const storageKey = 'ai-missy-hybrid-entries-v1';
const selected = new Set();
const date = new Intl.DateTimeFormat('en', { dateStyle: 'medium', timeStyle: 'short' });
let entries = [];
let savedPreview = '';
let receipt;
let suggestion;
let storageAvailable = true;

function status(message) { byId('status').textContent = message; }
function aiStatus(message) { byId('ai-status').textContent = message; }

try {
  const raw = localStorage.getItem(storageKey);
  if (raw) {
    entries = JSON.parse(raw).map(entry => {
      if (typeof entry.id !== 'string' || Number.isNaN(Date.parse(entry.at))) throw new Error('Invalid entry');
      return makeEntry(entry, entry.id, entry.at);
    });
  }
} catch {
  storageAvailable = false;
  status('Saved notes could not be loaded. Export or restore browser storage before saving again.');
}

function persist(nextEntries) {
  if (!storageAvailable) throw new Error('Browser storage is unavailable.');
  localStorage.setItem(storageKey, JSON.stringify(nextEntries));
  entries = nextEntries;
}

function clearPreview() {
  savedPreview = '';
  byId('handoff').value = '';
  byId('handoff').hidden = true;
  byId('handoff-label').hidden = true;
  byId('copy').disabled = true;
}

function renderEntries() {
  const list = byId('entries');
  list.replaceChildren();
  for (const entry of [...entries].reverse().concat(sample)) {
    const isDemo = sample.includes(entry);
    const item = document.createElement('li');
    const label = document.createElement('label');
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.checked = selected.has(entry.id);
    checkbox.addEventListener('change', () => {
      if (checkbox.checked) selected.add(entry.id);
      else selected.delete(entry.id);
      clearPreview();
      status('');
    });
    const body = document.createElement('span');
    const title = document.createElement('strong');
    title.textContent = entry.category + (isDemo ? ' · Example' : '');
    const time = document.createElement('small');
    time.textContent = date.format(new Date(entry.at));
    body.append(title, time, document.createTextNode(entry.note));
    if (entry.next) {
      const next = document.createElement('small');
      next.textContent = 'Next: ' + entry.next;
      body.append(next);
    }
    label.append(checkbox, body);
    item.append(label);
    if (!isDemo) {
      const remove = document.createElement('button');
      remove.textContent = 'Delete note';
      remove.setAttribute('aria-label', 'Delete note: ' + entry.note);
      remove.addEventListener('click', () => {
        try {
          persist(entries.filter(row => row.id !== entry.id));
          selected.delete(entry.id);
          clearPreview();
          renderEntries();
          byId('note').focus();
          status('Note deleted.');
        } catch {
          status('Could not delete the note from this browser.');
        }
      });
      item.append(remove);
    }
    list.append(item);
  }
}

for (const category of categories) byId('category').add(new Option(category));
byId('note-form').addEventListener('submit', event => {
  event.preventDefault();
  try {
    const entry = makeEntry(Object.fromEntries(new FormData(event.currentTarget)), crypto.randomUUID(), new Date().toISOString());
    persist([...entries, entry]);
    event.currentTarget.reset();
    clearSuggestion();
    selected.add(entry.id);
    clearPreview();
    renderEntries();
    status('Note saved in this browser.');
  } catch (error) {
    status(error.name === 'QuotaExceededError' ? 'Browser storage is full. Your note is still in the form.' : error.message);
  }
});

byId('preview').addEventListener('click', () => {
  savedPreview = handoff([...entries, ...sample.map(entry => ({ ...entry, category: entry.category + ' (fictional example)' }))], selected, at => date.format(new Date(at)));
  if (!savedPreview) return status('Select at least one note to preview.');
  byId('handoff').value = savedPreview;
  byId('handoff').hidden = false;
  byId('handoff-label').hidden = false;
  byId('copy').disabled = false;
  byId('handoff').focus();
  status('Review the preview before copying.');
});

byId('copy').addEventListener('click', async () => {
  if (!savedPreview) return;
  try {
    await navigator.clipboard.writeText(savedPreview);
    status('Handoff copied to your clipboard.');
  } catch {
    byId('handoff').select();
    status('Clipboard access is unavailable. Copy the selected preview manually.');
  }
});

function clearSuggestion() {
  suggestion = undefined;
  byId('suggestion').hidden = true;
}

byId('note').addEventListener('input', clearSuggestion);
byId('prepare').addEventListener('click', async () => {
  byId('prepare').disabled = true;
  aiStatus('Preparing the on-device model…');
  try {
    await prepareLocal(value => aiStatus('Downloading on-device model: ' + Math.round(value * 100) + '%'));
    byId('shorten').hidden = false;
    aiStatus('On-device model ready.');
  } catch {
    aiStatus('On-device AI could not start. You can still save notes and prepare a handoff.');
  } finally {
    byId('prepare').disabled = false;
  }
});

byId('shorten').addEventListener('click', async () => {
  const original = byId('note').value;
  if (!original.trim()) return aiStatus('Enter a note first.');
  byId('shorten').disabled = true;
  clearSuggestion();
  aiStatus('Preparing a suggestion on this device…');
  try {
    const result = await shortenLocally(original);
    if (byId('note').value !== original) return aiStatus('The note changed. Generate a new suggestion when ready.');
    const shorter = result.text.trim();
    if (!shorter || shorter.length > 500) throw new Error('Invalid suggestion.');
    suggestion = shorter;
    byId('suggestion-text').textContent = suggestion;
    byId('suggestion').hidden = false;
    aiStatus('ON_DEVICE · Review the wording before using it.');
  } catch {
    aiStatus('No verified on-device suggestion. Your note is still editable.');
  } finally {
    byId('shorten').disabled = false;
  }
});

byId('use-suggestion').addEventListener('click', () => {
  if (!suggestion) return;
  byId('note').value = suggestion;
  clearSuggestion();
  byId('note').focus();
  aiStatus('Suggestion added to your draft.');
});

byId('probe').addEventListener('click', async () => {
  byId('probe').disabled = true;
  byId('receipt').hidden = true;
  const output = byId('probe-output');
  output.hidden = false;
  output.textContent = 'Running the fictional example…';
  try {
    receipt = await runHybridDemo();
    output.textContent = receipt.source + '\n' + receipt.text;
    byId('receipt').hidden = false;
  } catch (error) {
    output.textContent = 'Inference failed (' + (error.code || error.name || 'unknown') + '). Check connectivity and Firebase App Check.';
  } finally {
    byId('probe').disabled = false;
  }
});

byId('receipt').addEventListener('click', () => {
  const url = URL.createObjectURL(new Blob([JSON.stringify(receipt, null, 2)], { type: 'application/json' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'ai-missy-hybrid-receipt.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

if (!configured) {
  aiStatus('Firebase setup is required for AI. Notes and handoffs are available.');
  byId('prepare').disabled = true;
  byId('probe').disabled = true;
}
renderEntries();
if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js').catch(() => {
    status('Offline reopening could not be enabled.');
  });
}
