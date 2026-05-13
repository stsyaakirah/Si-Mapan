/* ============================================================
   dashboard.js — Chart.js visualisasi & dashboard logic
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const rawData = document.getElementById('chart-data');
  if (!rawData) return;

  let data;
  try {
    data = JSON.parse(rawData.textContent);
  } catch (e) {
    console.error('Gagal parse chart data:', e);
    return;
  }

  initRadarChart(data);
  initBarChart(data);
  initBepChart(data);
  renderMarkdown();
});

// ── 1. Radar Chart — AHP Scores ───────────────────────────────
function initRadarChart(data) {
  const ctx = document.getElementById('radarChart');
  if (!ctx) return;

  const ahp = data.ahp || {};
  const skor = ahp.skor_final_dimensi || {};

  const labels = ['Potensi Pasar', 'Kelayakan Modal', 'Kesiapan\nOperasional', 'Analisis\nKompetitor', 'Kelayakan\nRegulasi', 'Tren &\nPeluang'];
  const keys = ['pasar', 'modal', 'operasional', 'kompetitor', 'regulasi', 'tren'];
  const values = keys.map(k => parseFloat(skor[k] || 0).toFixed(2));

  new Chart(ctx, {
    type: 'radar',
    data: {
      labels,
      datasets: [{
        label: 'Skor Dimensi',
        data: values,
        backgroundColor: 'rgba(16, 185, 129, 0.15)',
        borderColor: 'rgba(16, 185, 129, 0.9)',
        borderWidth: 2,
        pointBackgroundColor: '#10b981',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: '#10b981',
        pointRadius: 5,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          min: 0,
          max: 5,
          ticks: {
            stepSize: 1,
            color: '#64748b',
            backdropColor: 'transparent',
            font: { size: 10 },
          },
          grid: { color: 'rgba(255,255,255,0.07)' },
          angleLines: { color: 'rgba(255,255,255,0.07)' },
          pointLabels: {
            color: '#94a3b8',
            font: { size: 11, family: 'Inter' },
          },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` Skor: ${ctx.raw}`,
          },
          backgroundColor: '#1a2236',
          borderColor: '#10b981',
          borderWidth: 1,
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
        },
      },
    },
  });
}

// ── 2. Bar Chart — TOPSIS Ranking ─────────────────────────────
function initBarChart(data) {
  const ctx = document.getElementById('barChart');
  if (!ctx) return;

  const topsis = data.topsis || [];
  // Sort by rank
  const sorted = [...topsis].sort((a, b) => a.rank - b.rank);

  const labels = sorted.map(s => `${s.kode} — ${s.nama}`);
  const values = sorted.map(s => parseFloat(s.ci || 0));
  const colors = sorted.map((s, i) =>
    i === 0 ? 'rgba(16,185,129,0.85)' : 'rgba(59,130,246,0.6)'
  );
  const borders = sorted.map((s, i) =>
    i === 0 ? '#10b981' : '#3b82f6'
  );

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Skor Preferensi (Ci)',
        data: values,
        backgroundColor: colors,
        borderColor: borders,
        borderWidth: 2,
        borderRadius: 8,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: 'y',
      scales: {
        x: {
          min: 0, max: 1,
          ticks: { color: '#64748b', font: { size: 11 } },
          grid: { color: 'rgba(255,255,255,0.05)' },
        },
        y: {
          ticks: { color: '#94a3b8', font: { size: 11 } },
          grid: { display: false },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1a2236',
          borderColor: '#10b981',
          borderWidth: 1,
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          callbacks: {
            label: ctx => ` Ci = ${ctx.raw.toFixed(4)}`,
          },
        },
      },
    },
  });
}

// ── 3. Line Chart — BEP Proyeksi ──────────────────────────────
function initBepChart(data) {
  const ctx = document.getElementById('bepChart');
  if (!ctx) return;

  const pf = data.proyeksi_keuangan || {};
  const grafik = pf.grafik_bep || [];
  if (!grafik.length) return;

  const labels = grafik.map(g => `Bln ${g.bulan}`);
  const pendapatan = grafik.map(g => g.pendapatan_kumulatif);
  const biaya = grafik.map(g => g.biaya_kumulatif);

  new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Pendapatan Kumulatif',
          data: pendapatan,
          borderColor: '#10b981',
          backgroundColor: 'rgba(16,185,129,0.08)',
          fill: true,
          tension: 0.4,
          pointRadius: 3,
          borderWidth: 2,
        },
        {
          label: 'Biaya Kumulatif',
          data: biaya,
          borderColor: '#ef4444',
          backgroundColor: 'rgba(239,68,68,0.05)',
          fill: true,
          tension: 0.4,
          pointRadius: 3,
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          ticks: { color: '#64748b', font: { size: 9 }, maxTicksLimit: 12 },
          grid: { color: 'rgba(255,255,255,0.04)' },
        },
        y: {
          ticks: {
            color: '#64748b', font: { size: 9 },
            callback: val => 'Rp ' + (val / 1e6).toFixed(1) + 'jt',
          },
          grid: { color: 'rgba(255,255,255,0.04)' },
        },
      },
      plugins: {
        legend: {
          labels: { color: '#94a3b8', font: { size: 10 }, boxWidth: 12 },
        },
        tooltip: {
          backgroundColor: '#1a2236',
          borderColor: '#334155',
          borderWidth: 1,
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          callbacks: {
            label: ctx => ` ${ctx.dataset.label}: Rp ${ctx.raw.toLocaleString('id-ID')}`,
          },
        },
      },
    },
  });
}

// ── 4. Render Markdown Rekomendasi ────────────────────────────
function renderMarkdown() {
  const el = document.getElementById('rekom-text');
  if (!el) return;

  const raw = el.textContent;
  if (typeof marked !== 'undefined') {
    marked.setOptions({ breaks: true, gfm: true });
    el.innerHTML = marked.parse(raw);
    el.classList.add('markdown-content');
    el.style.whiteSpace = 'normal';
  }
}

// ── 5. Delete Analysis ─────────────────────────────────────────
async function deleteAnalysis(sessionId) {
  if (!confirm('Yakin ingin menghapus analisis ini? Tindakan ini tidak dapat dibatalkan.')) return;

  try {
    const res = await fetch(`/api/analysis/${sessionId}/delete`, { method: 'DELETE' });
    const result = await res.json();
    if (res.ok && result.success) {
      window.location.href = '/history';
    } else {
      alert('Gagal menghapus: ' + (result.message || 'Terjadi kesalahan'));
    }
  } catch (err) {
    alert('Gagal menghapus analisis: ' + err.message);
  }
}
