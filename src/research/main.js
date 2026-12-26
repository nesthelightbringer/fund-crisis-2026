import './research.css';
import m7Data from 'virtual:research-m7';
import { renderM7BarsHtml } from './render.js';

function initPolicyExplorer() {
  const root = document.querySelector('[data-m7-root]');
  const rowsEl = document.getElementById('m7-rows');
  const statusEl = document.getElementById('m7-status');
  if (!root || !rowsEl || !statusEl) return;

  const states = m7Data?.states;
  if (!states || !Object.keys(states).length) {
    rowsEl.innerHTML = '<p class="m7-error">Simulation data could not be loaded. See the scenario table below.</p>';
    statusEl.textContent = 'Interactive view unavailable; see the full scenario table below.';
    return;
  }

  function update() {
    const x0 = root.querySelector('input[name="m7-x0"]:checked')?.value || '0.1';
    const L = root.querySelector('input[name="m7-L"]:checked')?.value || '5';
    const key = `${x0}_${L}`;
    const state = states[key];
    if (!state) {
      rowsEl.innerHTML = '<p class="m7-error">No simulation row found for this selection.</p>';
      statusEl.textContent = 'No data available for the selected scenario.';
      return;
    }

    rowsEl.innerHTML = renderM7BarsHtml(state);
    const lockText = state.lockDays === 0 ? 'no price lock' : `${state.lockDays}-day floor lock`;
    statusEl.textContent = `Showing ${state.x0Pct}% redemption with ${lockText}. Baseline forced-sale loss = ${state.baseLossBn.toFixed(2)} bn TL (index = 100). Scale fixed at 0 to 60 NAV points.`;
  }

  root.addEventListener('change', update);
}

initPolicyExplorer();
