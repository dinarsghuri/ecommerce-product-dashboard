/* ═══════════════════════════════════════════════════════════
   E-Commerce Product Dashboard — JavaScript
   ═══════════════════════════════════════════════════════════ */

// ─── Chart.js Global Config ──────────────────────────────
Chart.defaults.color = '#a0a0b8';
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
Chart.defaults.font.family = "'Inter', sans-serif";

const COLORS = {
    fakestore: '#6366f1',
    dummyjson: '#f59e0b',
    books: '#10b981',
};

const GRADIENTS = {};

// ─── Initialize Charts ──────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    loadCharts();
});

async function loadCharts() {
    try {
        const resp = await fetch('/api/stats');
        const data = await resp.json();

        if (data.price_comparison && data.price_comparison.labels.length > 0) {
            renderPriceChart(data.price_comparison);
        }
        if (data.category_chart && data.category_chart.labels.length > 0) {
            renderCategoryChart(data.category_chart);
        }
    } catch (e) {
        console.warn('No chart data available yet. Scrape data first.');
    }
}

function renderPriceChart(data) {
    const ctx = document.getElementById('priceChart');
    if (!ctx) return;

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
            datasets: [
                {
                    label: 'Average Price',
                    data: data.avg_prices,
                    backgroundColor: data.labels.map(l => COLORS[l] || '#6366f1'),
                    borderRadius: 8,
                    borderSkipped: false,
                    barPercentage: 0.6,
                },
                {
                    label: 'Min Price',
                    data: data.min_prices,
                    backgroundColor: data.labels.map(l => {
                        const c = COLORS[l] || '#6366f1';
                        return c + '66';
                    }),
                    borderRadius: 8,
                    borderSkipped: false,
                    barPercentage: 0.6,
                },
                {
                    label: 'Max Price',
                    data: data.max_prices,
                    backgroundColor: data.labels.map(l => {
                        const c = COLORS[l] || '#6366f1';
                        return c + '33';
                    }),
                    borderRadius: 8,
                    borderSkipped: false,
                    barPercentage: 0.6,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'top',
                    labels: { usePointStyle: true, pointStyle: 'rectRounded', padding: 16 },
                },
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { callback: v => '$' + v },
                },
                x: {
                    grid: { display: false },
                },
            },
        },
    });
}

function renderCategoryChart(data) {
    const ctx = document.getElementById('categoryChart');
    if (!ctx) return;

    const colors = [
        '#6366f1', '#8b5cf6', '#a855f7', '#d946ef',
        '#ec4899', '#f43f5e', '#f59e0b', '#10b981',
        '#06b6d4', '#3b82f6',
    ];

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.labels,
            datasets: [{
                data: data.counts,
                backgroundColor: colors.slice(0, data.labels.length),
                borderWidth: 0,
                hoverOffset: 8,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        usePointStyle: true,
                        pointStyle: 'circle',
                        padding: 12,
                        font: { size: 11 },
                    },
                },
            },
        },
    });
}

// ─── Scrape All Sources ──────────────────────────────────────
async function scrapeAll() {
    const btn = document.getElementById('btn-scrape');
    const overlay = document.getElementById('loading-overlay');
    const loadingText = document.getElementById('loading-text');

    btn.classList.add('loading');
    btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg> Scraping...';
    overlay.classList.remove('hidden');
    loadingText.textContent = 'Scraping data from all sources... This may take a moment.';

    try {
        const resp = await fetch('/api/scrape', { method: 'POST' });
        const data = await resp.json();

        if (data.success) {
            showToast(`Successfully scraped ${data.total_scraped} products!`, 'success');
            // Reload page to show new data
            setTimeout(() => window.location.reload(), 1500);
        } else {
            showToast(`Scraping failed: ${data.error}`, 'error');
        }
    } catch (e) {
        showToast(`Network error: ${e.message}`, 'error');
    } finally {
        overlay.classList.add('hidden');
        btn.classList.remove('loading');
        btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg> Scrape All Sources';
    }
}

// ─── Export Data ─────────────────────────────────────────────
function exportData(format) {
    showToast(`Preparing ${format.toUpperCase()} export...`, 'info');
    window.location.href = `/api/export/${format}`;
}

// ─── Filter Products Table ───────────────────────────────────
function filterProducts() {
    const source = document.getElementById('filter-source').value.toLowerCase();
    const search = document.getElementById('filter-search').value.toLowerCase();
    const rows = document.querySelectorAll('#products-table tbody tr');

    rows.forEach(row => {
        const rowSource = row.getAttribute('data-source') || '';
        const rowTitle = row.getAttribute('data-title') || '';

        const matchSource = source === 'all' || rowSource === source;
        const matchSearch = !search || rowTitle.includes(search);

        row.style.display = (matchSource && matchSearch) ? '' : 'none';
    });
}

// ─── Toast Notification ──────────────────────────────────────
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type}`;

    // Show
    toast.classList.remove('hidden');

    // Auto-hide after 4s
    clearTimeout(toast._timeout);
    toast._timeout = setTimeout(() => {
        toast.classList.add('hidden');
    }, 4000);
}
