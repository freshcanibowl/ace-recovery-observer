import './style.css';
import { explainObservation, isFirebaseConfigured, saveSyntheticObservation } from './firebase.js';

const scenarios = {
  pending: {
    label: 'Pending · no local journal',
    classification: 'HOLD_PENDING_WITHOUT_LOCAL_JOURNAL',
    detail: 'Authority reports a pending operation. No matching local journal was found.',
    summary: 'The status is unresolved. An absent journal does not prove that an action never happened.',
    head: 'a19f…7c2d', journal: 'No matching entry', witness: 'No witness record', confidence: 'Undetermined',
  },
  ambiguous: {
    label: 'Intent · outcome unknown',
    classification: 'HOLD_AMBIGUOUS_LOCAL_ACTION',
    detail: 'A local intent or unfinished outbox entry exists. The result is not known.',
    summary: 'A previous action may or may not have completed. Do not retry it based on this snapshot.',
    head: 'b840…2da1', journal: 'INTENT · 1 item', witness: 'Head matches journal', confidence: 'Undetermined',
  },
  completed: {
    label: 'Local completion · authority pending',
    classification: 'OBSERVED_LOCAL_COMPLETION_HOLD',
    detail: 'The local journal records completion while authority remains pending.',
    summary: 'Local completion is not proof of external completion. This state does not authorize finishing.',
    head: 'c3d2…1198', journal: 'ALLOW · DONE', witness: 'Head matches journal', confidence: 'Undetermined',
  },
  inconsistent: {
    label: 'Inconsistent · quarantined',
    classification: 'HOLD_INCONSISTENT_OR_QUARANTINED',
    detail: 'The witness, journal and current head do not agree.',
    summary: 'The snapshot cannot be reconciled. Preserve the evidence and keep this case on hold.',
    head: 'd718…0b66', journal: 'Mismatch detected', witness: 'Quarantine: active', confidence: 'Undetermined',
  },
  idle: {
    label: 'Idle · no recovery approval',
    classification: 'OBSERVED_IDLE_NOT_RECOVERY_APPROVAL',
    detail: 'Authority and local head appear idle in this synthetic observation.',
    summary: 'An idle snapshot is not permission to run or resume any action.',
    head: 'e502…49ad', journal: 'No pending entry', witness: 'Head matches journal', confidence: 'Undetermined',
  },
};

const state = { selected: 'pending', explanation: '', busy: false, saved: false };
const app = document.querySelector('#app');

function observation() {
  const s = scenarios[state.selected];
  return { classification: s.classification, detail: s.detail, snapshotId: `demo-${state.selected}-${s.head.replace(/[^a-z0-9]/gi, '')}`,
    authority: 'synthetic', localHead: s.head, journal: s.journal, witness: s.witness,
    recoveryAuthorized: false, replayAuthorized: false, releaseGate: 'NO_GO' };
}

function render() {
  const s = scenarios[state.selected];
  app.innerHTML = `
    <header class="topbar">
      <a class="brand" href="#" aria-label="ACE home"><span class="brand-mark">A</span><span>ACE <i>Recovery Observer</i></span></a>
      <div class="top-meta"><span class="live-dot"></span><span>READ-ONLY ENVIRONMENT</span><span class="top-divider"></span><span>BUILD 08 · SYNTHETIC</span></div>
      <button class="icon-button" aria-label="About this tool" data-action="about">?</button>
    </header>
    <main>
      <section class="hero">
        <div class="eyebrow"><span class="eyebrow-line"></span> INCIDENT REVIEW / 01</div>
        <div class="hero-row"><div><h1>Observe first.<br/><em>Decide with evidence.</em></h1>
          <p class="intro">A calm, read-only view of ambiguous recovery states. Understand what the local evidence says—and where it stops.</p></div>
          <div class="hero-stamp"><span class="stamp-ring">ACE</span><span>NO AUTOMATED<br/>RECOVERY</span></div>
        </div>
      </section>
      <section class="workspace">
        <aside class="scenario-panel">
          <div class="section-heading"><span>01</span><h2>Choose a scenario</h2><span class="section-rule"></span></div>
          <p class="section-note">Synthetic fixtures · no patient data</p>
          <div class="scenario-list">${Object.entries(scenarios).map(([key, value], index) => `
            <button class="scenario ${key === state.selected ? 'selected' : ''}" data-scenario="${key}">
              <span class="scenario-index">0${index + 1}</span><span class="scenario-copy"><b>${value.label}</b><small>${value.detail}</small></span>
              <span class="scenario-arrow">↗</span>
            </button>`).join('')}
          </div>
          <div class="side-note"><span class="lock-icon">⌑</span><p><b>Read-only by design</b><br/>This observer never clears pending states, retries, replays, or finishes actions.</p></div>
        </aside>
        <section class="observation-panel">
          <div class="section-heading"><span>02</span><h2>Observed state</h2><span class="section-rule"></span><span class="sample-id">SAMPLE / ${state.selected.toUpperCase()}</span></div>
          <div class="state-card">
            <div class="card-kicker"><span class="hold-icon">!</span><span>REVIEW REQUIRED</span><span class="card-time">SYNTHETIC SNAPSHOT · JUST NOW</span></div>
            <h3>${s.label}</h3><p class="state-detail">${s.summary}</p>
            <div class="state-code">${s.classification}</div>
            <div class="evidence-grid">
              <div><span>LOCAL HEAD</span><b>${s.head}</b></div><div><span>JOURNAL</span><b>${s.journal}</b></div>
              <div><span>WITNESS</span><b>${s.witness}</b></div><div><span>CONFIDENCE</span><b>${s.confidence}</b></div>
            </div>
          </div>
          <div class="decision-strip"><span class="decision-mark">×</span><div><span>RECOVERY AUTHORIZATION</span><b>NOT GRANTED</b></div><span class="decision-divider"></span><div><span>RELEASE GATE</span><b>NO-GO</b></div><span class="decision-lock">LOCKED</span></div>
          <div class="ai-row"><div class="ai-title"><span class="spark">✳</span><div><b>AI explanation</b><small>Plain-language context · never a recommendation</small></div></div><button class="outline-button" data-action="explain" ${state.busy ? 'disabled' : ''}>${state.busy ? 'Preparing…' : 'Explain this state'} <span>↗</span></button></div>
          ${state.explanation ? `<div class="explanation"><div class="explanation-head"><span class="spark">✳</span> OBSERVER NOTE <span class="model-label">${state.explanation.model || 'LOCAL DEMO'}</span></div><p>${escapeHtml(state.explanation.text)}</p></div>` : ''}
          <div class="action-row"><button class="text-button" data-action="copy">Copy snapshot summary <span>↗</span></button><button class="text-button" data-action="save" ${state.saved ? 'disabled' : ''}>${state.saved ? 'Saved to synthetic audit' : 'Save synthetic audit'} <span>＋</span></button></div>
          <div class="integrity-foot"><span class="integrity-dot"></span><span>DEMO SNAPSHOT ID</span><code>${observation().snapshotId}</code><span class="foot-spacer"></span><span>NO RECOVERY ACTIONS</span></div>
        </section>
      </section>
      <section class="guardrail"><span class="guardrail-icon">✳</span><p><b>Human review remains essential.</b> This is synthetic engineering research, not a clinical system. Cross-database observations are not atomic snapshots; preserve a quiescent evidence copy for independent review.</p><a href="#limits">Read the limits <span>↗</span></a></section>
      <footer id="limits"><span>ACE / RECOVERY OBSERVER</span><span>BUILT FOR CAREFUL REVIEW</span><span>SYNTHETIC PREVIEW &nbsp; RELEASE GATE <b class="no-go">NO-GO</b></span></footer>
    </main>
    <div class="toast" role="status"></div>
    <dialog class="about"><button class="dialog-close" data-action="close">×</button><span class="eyebrow">ABOUT THIS PROTOTYPE</span><h2>Observe. Preserve. Review.</h2><p>ACE Recovery Observer is a synthetic-only prototype. Its AI describes supplied evidence labels; it cannot authorize recovery or prove that an external action completed.</p><p>Firebase AI Logic uses on-device inference in supported desktop Chrome, with cloud fallback. Firebase App Check must be configured before live model calls are enabled.</p><button class="outline-button" data-action="close">Understood</button></dialog>`;
}

function escapeHtml(text) { return String(text).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]); }
function notify(message) { const t = document.querySelector('.toast'); t.textContent = message; t.classList.add('show'); setTimeout(() => t.classList.remove('show'), 2600); }

app.addEventListener('click', async (event) => {
  const scenarioButton = event.target.closest('[data-scenario]');
  if (scenarioButton) { state.selected = scenarioButton.dataset.scenario; state.explanation = ''; state.saved = false; render(); return; }
  const action = event.target.closest('[data-action]')?.dataset.action;
  if (!action) return;
  if (action === 'about') { document.querySelector('.about').showModal(); return; }
  if (action === 'close') { document.querySelector('.about').close(); return; }
  if (action === 'copy') {
    await navigator.clipboard.writeText(JSON.stringify(observation(), null, 2)); notify('Synthetic snapshot copied'); return;
  }
  if (action === 'explain') {
    state.busy = true; state.explanation = { text: 'Connecting to the selected AI pathway…' }; render();
    try {
      if (!isFirebaseConfigured) throw new Error('demo');
      const response = await explainObservation(observation());
      state.explanation = response;
    } catch (error) {
      state.explanation = { text: scenarios[state.selected].summary + ' A human reviewer should preserve a quiescent evidence copy and investigate the mismatch. No recovery or replay is authorized.', model: isFirebaseConfigured ? 'AI unavailable · safe fallback' : 'DEMO EXPLANATION · configure Firebase for live AI' };
      if (isFirebaseConfigured && error.message !== 'demo') notify('Live AI unavailable; showing the safe demo explanation');
    }
    state.busy = false; render(); return;
  }
  if (action === 'save') {
    try { await saveSyntheticObservation(observation()); state.saved = true; render(); notify('Synthetic audit saved'); }
    catch { notify('Firebase setup required to save this synthetic audit'); }
  }
});

window.addEventListener('model-progress', (event) => {
  const button = document.querySelector('[data-action="explain"]');
  if (button && event.detail < 1) button.textContent = `Preparing on-device model · ${Math.round(event.detail * 100)}%`;
});

render();
