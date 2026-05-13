/* ============================================================
   wizard.js — Logika multi-step form SI-MAPAN
   ============================================================ */

const TOTAL_STEPS = 7;
const STEP_NAMES = [
  'Profil Bisnis',
  'Potensi Pasar',
  'Kelayakan Modal',
  'Kesiapan Operasional',
  'Analisis Kompetitor',
  'Kelayakan Regulasi',
  'Tren & Peluang Pasar',
];

let currentStep = 1;

// ── DOM Refs ──────────────────────────────────────────────────
const progressFill = document.getElementById('progress-fill');
const currentStepNum = document.getElementById('current-step-num');
const stepNameLabel = document.getElementById('step-name-label');
const btnPrev = document.getElementById('btn-prev');
const btnNext = document.getElementById('btn-next');

// ── Init ──────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  updateUI();
  initCharCounters();
  initFormatters();
  initRadioCards();

  // Submit button
  document.getElementById('submit-btn').addEventListener('click', submitAnalysis);
});

// ── Step Navigation ───────────────────────────────────────────
function goStep(dir) {
  if (dir === 1 && !validateStep(currentStep)) return;

  const current = document.getElementById(`step-${currentStep}`);
  const next = document.getElementById(`step-${currentStep + dir}`);
  if (!next) return;

  current.classList.remove('active');
  next.classList.add('active');
  currentStep += dir;
  updateUI();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function updateUI() {
  // Progress bar
  const pct = (currentStep / TOTAL_STEPS) * 100;
  progressFill.style.width = pct + '%';

  // Labels
  currentStepNum.textContent = currentStep;
  stepNameLabel.textContent = STEP_NAMES[currentStep - 1];

  // Step dots
  document.querySelectorAll('.step-dot').forEach((dot, i) => {
    dot.classList.remove('active', 'done');
    if (i + 1 === currentStep) dot.classList.add('active');
    else if (i + 1 < currentStep) dot.classList.add('done');
  });

  // Nav buttons
  btnPrev.style.display = currentStep > 1 ? 'inline-flex' : 'none';

  if (currentStep === TOTAL_STEPS) {
    btnNext.style.display = 'none';
  } else {
    btnNext.style.display = 'inline-flex';
  }
}

// ── Validation ────────────────────────────────────────────────
function validateStep(step) {
  const stepEl = document.getElementById(`step-${step}`);
  const errors = [];

  if (step === 1) {
    const fields = ['nama_bisnis', 'jenis_usaha', 'lokasi_usaha', 'target_konsumen', 'modal_awal', 'pengalaman_bisnis'];
    fields.forEach(f => {
      const el = document.getElementById(f);
      if (!el || !el.value.trim()) {
        errors.push(f);
        el && el.classList.add('input-error');
      } else {
        el.classList.remove('input-error');
      }
    });
  } else {
    // Validasi radio groups di step ini
    const radios = stepEl.querySelectorAll('.radio-group');
    radios.forEach(group => {
      const name = group.querySelector('input[type="radio"]')?.name;
      if (name && !document.querySelector(`input[name="${name}"]:checked`)) {
        errors.push(name);
        group.classList.add('radio-error');
      } else {
        group.classList.remove('radio-error');
      }
    });

    // Validasi select
    stepEl.querySelectorAll('select[required]').forEach(sel => {
      if (!sel.value) {
        errors.push(sel.name);
        sel.classList.add('input-error');
      } else {
        sel.classList.remove('input-error');
      }
    });

    // Validasi textarea
    stepEl.querySelectorAll('textarea[required]').forEach(ta => {
      if (!ta.value.trim() || ta.value.trim().length < 20) {
        errors.push(ta.name);
        ta.classList.add('input-error');
      } else {
        ta.classList.remove('input-error');
      }
    });

    // Validasi biaya ops (step 3)
    if (step === 3) {
      const biaya = document.getElementById('biaya_ops');
      if (!biaya.value || parseFloat(biaya.value) <= 0) {
        errors.push('biaya_ops');
        biaya.classList.add('input-error');
      } else {
        biaya.classList.remove('input-error');
      }
    }
  }

  if (errors.length > 0) {
    showToast('⚠ Mohon lengkapi semua isian yang diperlukan.', 'warning');
    // Scroll to first error
    const firstError = stepEl.querySelector('.input-error, .radio-error');
    if (firstError) firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
    return false;
  }
  return true;
}

// ── Collect Form Data ─────────────────────────────────────────
function collectFormData() {
  const get = id => document.getElementById(id)?.value?.trim() || '';
  const getRadio = name => {
    const checked = document.querySelector(`input[name="${name}"]:checked`);
    return checked ? parseInt(checked.value) : null;
  };
  const getSelect = id => {
    const val = document.getElementById(id)?.value;
    return val ? parseInt(val) : null;
  };

  const profil = {
    nama_bisnis: get('nama_bisnis'),
    jenis_usaha: get('jenis_usaha'),
    lokasi_usaha: get('lokasi_usaha'),
    target_konsumen: get('target_konsumen'),
    modal_awal: parseFloat(get('modal_awal')) || 0,
    pengalaman_bisnis: get('pengalaman_bisnis'),
  };

  const dimensi = [
    {
      id: 1, nama: 'potensi_pasar',
      skor: [getRadio('dim1_p1'), getSelect('dim1_p2'), getRadio('dim1_p3')],
      catatan: get('dim1_catatan'),
    },
    {
      id: 2, nama: 'kelayakan_modal',
      skor: [getRadio('dim2_p1'), getSelect('dim2_p2'), getSelect('dim2_p3')],
      biaya_ops: parseFloat(get('biaya_ops')) || 0,
      catatan: get('dim2_catatan'),
    },
    {
      id: 3, nama: 'operasional',
      skor: [getRadio('dim3_p1'), getRadio('dim3_p2'), getSelect('dim3_p3')],
      catatan: get('dim3_catatan'),
    },
    {
      id: 4, nama: 'kompetitor',
      skor: [getRadio('dim4_p1'), getRadio('dim4_p2'), getSelect('dim4_p3')],
      catatan: get('dim4_catatan'),
    },
    {
      id: 5, nama: 'regulasi',
      skor: [getRadio('dim5_p1'), getSelect('dim5_p2'), getRadio('dim5_p3')],
      catatan: get('dim5_catatan'),
    },
    {
      id: 6, nama: 'tren_peluang',
      skor: [getRadio('dim6_p1'), getRadio('dim6_p2'), getSelect('dim6_p3')],
      catatan: get('dim6_catatan'),
    },
  ];

  return { profil, dimensi };
}

// ── Submit ────────────────────────────────────────────────────
async function submitAnalysis() {
  if (!validateStep(7)) return;

  const submitBtn = document.getElementById('submit-btn');
  const submitText = document.getElementById('submit-text');
  const submitLoading = document.getElementById('submit-loading');

  submitBtn.disabled = true;
  submitText.classList.add('hidden');
  submitLoading.classList.remove('hidden');

  const data = collectFormData();

  try {
    const res = await fetch('/api/analysis/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    const result = await res.json();

    if (res.ok && result.success) {
      showToast('✅ Analisis selesai! Mengalihkan ke dashboard...', 'success');
      setTimeout(() => {
        window.location.href = result.redirect;
      }, 800);
    } else {
      throw new Error(result.error || 'Terjadi kesalahan.');
    }
  } catch (err) {
    showToast('❌ ' + err.message, 'danger');
    submitBtn.disabled = false;
    submitText.classList.remove('hidden');
    submitLoading.classList.add('hidden');
  }
}

// ── Char Counters ─────────────────────────────────────────────
function initCharCounters() {
  document.querySelectorAll('textarea').forEach(ta => {
    const counterEl = document.querySelector(`.char-count[data-target="${ta.id}"]`);
    if (!counterEl) return;

    const update = () => {
      const len = ta.value.length;
      counterEl.textContent = `${len} / 500 karakter`;
      counterEl.style.color = len < 20 ? 'var(--danger)' : len > 400 ? 'var(--warning)' : 'var(--text-400)';
    };
    ta.addEventListener('input', update);
    update();
  });
}

// ── Currency Formatters ───────────────────────────────────────
function initFormatters() {
  const modalInput = document.getElementById('modal_awal');
  const modalDisplay = document.getElementById('modal-display');
  const biayaInput = document.getElementById('biaya_ops');
  const biayaDisplay = document.getElementById('biaya-display');

  const formatRp = (val, el) => {
    const num = parseFloat(val);
    if (!isNaN(num) && num > 0) {
      el.textContent = '≈ Rp ' + num.toLocaleString('id-ID');
    } else {
      el.textContent = '';
    }
  };

  if (modalInput && modalDisplay) {
    modalInput.addEventListener('input', () => formatRp(modalInput.value, modalDisplay));
  }
  if (biayaInput && biayaDisplay) {
    biayaInput.addEventListener('input', () => formatRp(biayaInput.value, biayaDisplay));
  }
}

// ── Auto-clear error on input ─────────────────────────────────
function initRadioCards() {
  document.querySelectorAll('.radio-card input').forEach(radio => {
    radio.addEventListener('change', () => {
      const group = radio.closest('.radio-group');
      if (group) group.classList.remove('radio-error');
    });
  });
  document.querySelectorAll('.form-input, .form-select, .form-textarea').forEach(el => {
    el.addEventListener('input', () => el.classList.remove('input-error'));
    el.addEventListener('change', () => el.classList.remove('input-error'));
  });
}

// ── Toast Notifications ───────────────────────────────────────
function showToast(message, type = 'info') {
  const container = document.querySelector('.flash-container') || (() => {
    const c = document.createElement('div');
    c.className = 'flash-container';
    document.body.appendChild(c);
    return c;
  })();

  const toast = document.createElement('div');
  toast.className = `flash flash-${type}`;
  toast.innerHTML = `<span>${message}</span><button onclick="this.parentElement.remove()" class="flash-close">✕</button>`;
  container.appendChild(toast);

  setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 500); }, 4000);
}
