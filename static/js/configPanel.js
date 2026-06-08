/* ══════════════════════════════════════════════
   OrbitLab — Config Panel
   Bidirectional JSON ↔ Simulation sync panel in the sandbox.

   Depends on sandboxSim.js exporting:
     window.exportConfig()
     window.importConfig(cfg)
     window.computeEnergyFromConfig(cfg)
     window.simParams  (for running state check)
   ══════════════════════════════════════════════ */

(function () {
  'use strict';

  var SYNC_INTERVAL = 600;  // ms between auto-syncs while paused
  var syncTimer = null;

  /* ── DOM refs (initialised on DOMContentLoaded) ── */
  var textarea, errorEl, energyEl, copyBtn, applyBtn;

  function init() {
    textarea  = document.getElementById('config-textarea');
    errorEl   = document.getElementById('config-error');
    energyEl  = document.getElementById('energy-readout');
    copyBtn   = document.getElementById('config-copy-btn');
    applyBtn  = document.getElementById('config-apply-btn');

    if (!textarea) return;  // Panel not present on this page

    /* Apply on button click */
    if (applyBtn) {
      applyBtn.addEventListener('click', applyFromPanel);
    }

    /* Apply on Ctrl+Enter inside textarea */
    textarea.addEventListener('keydown', function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        applyFromPanel();
      }
    });

    /* Copy to clipboard */
    if (copyBtn) {
      copyBtn.addEventListener('click', function () {
        if (!textarea.value) return;
        navigator.clipboard.writeText(textarea.value).then(function () {
          var orig = copyBtn.textContent;
          copyBtn.textContent = 'Copied!';
          setTimeout(function () { copyBtn.textContent = orig; }, 1500);
        });
      });
    }

    /* Live validation as user types */
    textarea.addEventListener('input', function () {
      liveValidate();
    });

    /* Start the sync timer */
    startSyncTimer();

    /* Initial population */
    syncToPanel();
  }

  /* ── Sync: Simulation → Panel ── */
  function syncToPanel() {
    if (!textarea) return;
    if (isRunning()) {
      textarea.setAttribute('data-running', 'true');
      return;
    }
    textarea.removeAttribute('data-running');

    if (typeof window.exportConfig !== 'function') return;
    var cfg = window.exportConfig();
    textarea.value = JSON.stringify(cfg, null, 2);
    updateEnergyReadout(cfg);
    clearError();
  }

  function startSyncTimer() {
    if (syncTimer) clearInterval(syncTimer);
    syncTimer = setInterval(syncToPanel, SYNC_INTERVAL);
  }

  /* ── Apply: Panel → Simulation ── */
  function applyFromPanel() {
    if (!textarea) return;
    var raw = textarea.value.trim();
    if (!raw) return;

    var cfg;
    try {
      cfg = JSON.parse(raw);
    } catch (e) {
      showError('Parse error: ' + e.message);
      return;
    }

    if (typeof window.importConfig !== 'function') return;
    window.importConfig(cfg);
    clearError();
    updateEnergyReadout(cfg);

    /* Flash the textarea border green briefly */
    textarea.style.borderColor = '#4caf50';
    setTimeout(function () { textarea.style.borderColor = ''; }, 800);
  }

  /* ── Live Validate (no apply) ── */
  function liveValidate() {
    var raw = textarea.value.trim();
    if (!raw) { clearError(); updateEnergyReadout(null); return; }
    try {
      var cfg = JSON.parse(raw);
      clearError();
      textarea.style.borderColor = '';
      updateEnergyReadout(cfg);
    } catch (e) {
      showError(e.message);
      textarea.style.borderColor = '#ef5350';
      updateEnergyReadout(null);
    }
  }

  /* ── Energy Readout ── */
  function updateEnergyReadout(cfg) {
    if (!energyEl) return;
    if (!cfg || typeof window.computeEnergyFromConfig !== 'function') {
      energyEl.textContent = '';
      return;
    }
    var E = window.computeEnergyFromConfig(cfg);
    var bound = E < 0;
    energyEl.textContent = 'E \u2248 ' + E.toFixed(0) + '  ' + (bound ? '(bound)' : '(hyperbolic)');
    energyEl.style.color = bound ? 'var(--color-success, #4caf50)' : 'var(--color-warn, #ff9800)';
  }

  /* ── Helpers ── */
  function isRunning() {
    /* Check the play button text as a proxy — avoids exposing internal state */
    var btn = document.getElementById('btn-play');
    return btn && btn.textContent.indexOf('Pause') !== -1;
  }

  function showError(msg) {
    if (errorEl) { errorEl.textContent = msg; }
  }

  function clearError() {
    if (errorEl) { errorEl.textContent = ''; }
  }

  /* ── Public API ── */
  window.configPanel = {
    sync:  syncToPanel,
    apply: applyFromPanel,
  };

  /* ── Boot ── */
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    // sandboxSim.js runs in an IIFE — wait a tick so it finishes first
    setTimeout(init, 0);
  }
})();
