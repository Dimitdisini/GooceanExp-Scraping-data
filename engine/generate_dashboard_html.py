#!/usr/bin/env python3
"""
Generates the self-contained Gocean Intelligence & Blasting Dashboard HTML.
Embeds the latest data/buyers_dashboard.json so it functions both via HTTP server
and offline via direct file:// double-click.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "buyers_dashboard.json"
OUTPUT_HTML = BASE_DIR / "dashboard.html"

def generate():
    if not DATA_FILE.exists():
        print(f"[!] Error: {DATA_FILE} not found.")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        buyers_data = json.load(f)

    json_str = json.dumps(buyers_data, ensure_ascii=False)

    html_content = f'''<!DOCTYPE html>
<html lang="en" class="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Gocean Intelligence - US Seafood Buyer & Blasting Console</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          colors: {{
            brand: {{
              50: '#f0fdf4',
              100: '#dcfce7',
              500: '#22c55e',
              600: '#16a34a',
              700: '#15803d',
            }},
            ocean: {{
              50: '#f0f9ff',
              500: '#0ea5e9',
              600: '#0284c7',
              900: '#0c4a6e',
            }},
            darkbg: '#090d16',
            cardbg: '#0f172a',
            borderbg: '#1e293b'
          }}
        }}
      }}
    }}
  </script>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background-color: #090d16;
      color: #f1f5f9;
    }}
    /* Custom scrollbar */
    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    ::-webkit-scrollbar-track {{
      background: #090d16;
    }}
    ::-webkit-scrollbar-thumb {{
      background: #1e293b;
      border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
      background: #334155;
    }}
  </style>
</head>
<body class="min-h-screen flex flex-col antialiased selection:bg-brand-500 selection:text-white">

  <!-- TOP NAV -->
  <header class="border-b border-slate-800 bg-slate-950/80 backdrop-blur sticky top-0 z-30">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
      <div class="flex items-center space-x-3">
        <div class="w-9 h-9 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-lg">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        </div>
        <div>
          <div class="flex items-center space-x-2">
            <h1 class="text-base font-semibold text-white tracking-tight">Gocean Export Intelligence</h1>
            <span class="text-xs px-2 py-0.5 rounded-full font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">US Customs ACE</span>
          </div>
          <p class="text-xs text-slate-400">Targeting US Seafood Importers & Cold Outreach Pipeline</p>
        </div>
      </div>

      <div class="flex items-center space-x-3">
        <button id="btn-export-csv" onclick="exportFilteredCSV()" class="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-md text-xs font-medium text-slate-300 bg-slate-800/80 hover:bg-slate-700 border border-slate-700 transition">
          <svg class="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
          </svg>
          <span>Export CSV</span>
        </button>
        <button id="btn-sync" onclick="syncData()" class="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-md text-xs font-medium text-emerald-400 bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/20 transition">
          <svg id="sync-spinner" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
          </svg>
          <span>Refresh</span>
        </button>
      </div>
    </div>
  </header>

  <!-- MAIN CONTAINER -->
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">

    <!-- KPI STATS CARDS -->
    <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4">
        <div class="text-xs font-medium text-slate-400 uppercase tracking-wider">Total Leads Indexed</div>
        <div class="mt-2 flex items-baseline space-x-2">
          <span id="stat-total" class="text-2xl font-bold text-white">0</span>
          <span class="text-xs text-slate-500">Importers</span>
        </div>
        <div class="mt-1 text-[11px] text-slate-500">US Customs Sea Manifests</div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4 relative overflow-hidden">
        <div class="absolute top-0 right-0 w-2 h-full bg-emerald-500"></div>
        <div class="text-xs font-medium text-emerald-400 uppercase tracking-wider">Ready to Blast</div>
        <div class="mt-2 flex items-baseline space-x-2">
          <span id="stat-ready" class="text-2xl font-bold text-emerald-400">0</span>
          <span class="text-xs text-emerald-500/80">Verified</span>
        </div>
        <div class="mt-1 text-[11px] text-slate-500">MX Active & Valid Emails</div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4 relative overflow-hidden">
        <div class="absolute top-0 right-0 w-2 h-full bg-sky-500"></div>
        <div class="text-xs font-medium text-sky-400 uppercase tracking-wider">Blasted / Sent</div>
        <div class="mt-2 flex items-baseline space-x-2">
          <span id="stat-blasted" class="text-2xl font-bold text-sky-400">0</span>
          <span class="text-xs text-sky-500/80">Outreach</span>
        </div>
        <div class="mt-1 text-[11px] text-slate-500">Pitches dispatched</div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4 relative overflow-hidden">
        <div class="absolute top-0 right-0 w-2 h-full bg-amber-500"></div>
        <div class="text-xs font-medium text-amber-400 uppercase tracking-wider">Replied / Warm</div>
        <div class="mt-2 flex items-baseline space-x-2">
          <span id="stat-replied" class="text-2xl font-bold text-amber-400">0</span>
          <span id="stat-rate" class="text-xs text-amber-500/80">50% Rate</span>
        </div>
        <div class="mt-1 text-[11px] text-slate-500">Interested in pricing</div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-xl p-4 col-span-2 md:col-span-1">
        <div class="text-xs font-medium text-slate-400 uppercase tracking-wider">12M FCL Volume</div>
        <div class="mt-2 flex items-baseline space-x-2">
          <span id="stat-fcl" class="text-2xl font-bold text-white">0</span>
          <span class="text-xs text-slate-500">Containers</span>
        </div>
        <div class="mt-1 text-[11px] text-slate-500">Annual market demand</div>
      </div>
    </div>

    <!-- CONTROLS & TABS -->
    <div class="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-4">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <!-- Status Tabs -->
        <div class="flex flex-wrap gap-1.5 p-1 bg-slate-950 rounded-lg border border-slate-800/80 text-xs">
          <button onclick="setFilterTab('all')" id="tab-all" class="px-3 py-1.5 rounded-md font-medium text-white bg-slate-800 transition">
            All Buyers (<span id="count-all">0</span>)
          </button>
          <button onclick="setFilterTab('ready')" id="tab-ready" class="px-3 py-1.5 rounded-md font-medium text-slate-400 hover:text-white transition">
            Ready to Blast (<span id="count-ready">0</span>)
          </button>
          <button onclick="setFilterTab('blasted')" id="tab-blasted" class="px-3 py-1.5 rounded-md font-medium text-slate-400 hover:text-white transition">
            Blasted (<span id="count-blasted">0</span>)
          </button>
          <button onclick="setFilterTab('replied')" id="tab-replied" class="px-3 py-1.5 rounded-md font-medium text-slate-400 hover:text-white transition">
            Replied (<span id="count-replied">0</span>)
          </button>
          <button onclick="setFilterTab('need_enrichment')" id="tab-need_enrichment" class="px-3 py-1.5 rounded-md font-medium text-slate-400 hover:text-white transition">
            Need Enrichment (<span id="count-need_enrichment">0</span>)
          </button>
        </div>

        <!-- Search Bar -->
        <div class="relative w-full sm:w-72">
          <input type="text" id="search-input" oninput="applyFilters()" placeholder="Search company, supplier, state..." 
                 class="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 transition">
          <svg class="w-4 h-4 text-slate-500 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
        </div>
      </div>
    </div>

    <!-- TABLE VIEW -->
    <div class="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-sm">
      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs text-slate-300">
          <thead class="bg-slate-950/70 border-b border-slate-800 text-[11px] text-slate-400 uppercase tracking-wider">
            <tr>
              <th scope="col" class="py-3.5 px-4 font-semibold">Company / Importer</th>
              <th scope="col" class="py-3.5 px-4 font-semibold">Contact Email & Verification</th>
              <th scope="col" class="py-3.5 px-4 font-semibold">12M FCL Volume</th>
              <th scope="col" class="py-3.5 px-4 font-semibold">Existing Indonesian Suppliers</th>
              <th scope="col" class="py-3.5 px-4 font-semibold">Status</th>
              <th scope="col" class="py-3.5 px-4 font-semibold text-right">Actions</th>
            </tr>
          </thead>
          <tbody id="buyers-table-body" class="divide-y divide-slate-800/60 font-normal">
            <!-- Rendered by JS -->
          </tbody>
        </table>
      </div>

      <!-- Empty State -->
      <div id="empty-state" class="hidden py-12 text-center text-slate-400">
        <svg class="mx-auto h-8 w-8 text-slate-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
        </svg>
        <p class="text-xs font-medium">No seafood buyers match the current filter criteria.</p>
      </div>
    </div>

  </main>

  <!-- COLD EMAIL GENERATOR MODAL -->
  <div id="email-modal" class="hidden fixed inset-0 z-50 overflow-y-auto bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="bg-slate-900 border border-slate-800 rounded-xl max-w-2xl w-full p-6 space-y-4 shadow-2xl relative">
      <div class="flex items-center justify-between pb-3 border-b border-slate-800">
        <div>
          <h3 class="text-base font-semibold text-white flex items-center space-x-2">
            <span>Direct Sourcing Pitch</span>
            <span id="modal-target-company" class="text-xs px-2 py-0.5 rounded bg-slate-800 text-emerald-400 font-mono">Company</span>
          </h3>
          <p class="text-xs text-slate-400">Automated B2B Cold Email Tailored to Indonesian Seafood Import History</p>
        </div>
        <button onclick="closeEmailModal()" class="text-slate-400 hover:text-white transition">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Buyer Fast Facts -->
      <div class="grid grid-cols-3 gap-2 p-3 bg-slate-950 rounded-lg text-xs border border-slate-800">
        <div>
          <span class="text-slate-500 block text-[10px] uppercase">Recipient Email</span>
          <span id="modal-email" class="font-mono text-emerald-400 font-medium">email@domain.com</span>
        </div>
        <div>
          <span class="text-slate-500 block text-[10px] uppercase">12M Import Volume</span>
          <span id="modal-fcl" class="text-white font-medium">0 FCL Containers</span>
        </div>
        <div>
          <span class="text-slate-500 block text-[10px] uppercase">Supplier History</span>
          <span id="modal-suppliers" class="text-white font-medium truncate block">BMI / BMS</span>
        </div>
      </div>

      <!-- Subject Line -->
      <div class="space-y-1">
        <label class="text-xs font-medium text-slate-300">Subject Line</label>
        <input type="text" id="modal-subject" class="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-emerald-500 font-mono">
      </div>

      <!-- Email Body -->
      <div class="space-y-1">
        <label class="text-xs font-medium text-slate-300">Email Pitch Body</label>
        <textarea id="modal-body" rows="9" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs text-slate-200 focus:outline-none focus:border-emerald-500 font-mono leading-relaxed"></textarea>
      </div>

      <!-- Actions -->
      <div class="flex items-center justify-between pt-2">
        <div class="flex items-center space-x-2">
          <button onclick="copyEmailText()" class="px-3 py-1.5 rounded-lg text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700 transition">
            Copy Text
          </button>
          <a id="modal-mailto-link" href="#" target="_blank" class="px-3 py-1.5 rounded-lg text-xs font-medium text-white bg-emerald-600 hover:bg-emerald-500 transition inline-flex items-center space-x-1">
            <span>Open in Mail / Gmail</span>
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/>
            </svg>
          </a>
        </div>
        <button onclick="markCurrentAsBlasted()" class="px-4 py-1.5 rounded-lg text-xs font-medium text-sky-400 bg-sky-500/10 hover:bg-sky-500/20 border border-sky-500/30 transition">
          Mark as Blasted
        </button>
      </div>
    </div>
  </div>

  <!-- EMBEDDED DATABASE -->
  <script>
    // Embedded dataset for zero-server offline compatibility
    const EMBEDDED_BUYERS = {json_str};

    let allBuyers = [...EMBEDDED_BUYERS];
    let currentFilterTab = 'all';
    let activeModalBuyer = null;

    // Initialize
    document.addEventListener('DOMContentLoaded', () => {{
      // Try to fetch live from server if available
      syncData();
    }});

    async function syncData() {{
      const spinner = document.getElementById('sync-spinner');
      spinner.classList.add('animate-spin');

      try {{
        const resp = await fetch('/api/buyers');
        if (resp.ok) {{
          const data = await resp.json();
          if (data.buyers && data.buyers.length > 0) {{
            allBuyers = data.buyers;
          }}
        }}
      }} catch (err) {{
        console.log('Running in local offline mode with embedded data.');
      }} finally {{
        spinner.classList.remove('animate-spin');
        updateDashboard();
      }}
    }}

    function updateDashboard() {{
      updateStats();
      renderTable();
    }}

    function updateStats() {{
      const total = allBuyers.length;
      const ready = allBuyers.filter(b => b.status === 'Ready to Blast').length;
      const blasted = allBuyers.filter(b => b.status === 'Blasted').length;
      const replied = allBuyers.filter(b => b.status === 'Replied').length;
      const needEnrich = allBuyers.filter(b => b.status === 'Need Enrichment').length;
      const totalFcl = allBuyers.reduce((sum, b) => sum + (b.shipments_12m || 0), 0);

      document.getElementById('stat-total').innerText = total;
      document.getElementById('stat-ready').innerText = ready;
      document.getElementById('stat-blasted').innerText = blasted;
      document.getElementById('stat-replied').innerText = replied;
      document.getElementById('stat-fcl').innerText = totalFcl.toLocaleString();

      if (blasted > 0) {{
        const rate = Math.round((replied / blasted) * 100);
        document.getElementById('stat-rate').innerText = `${{rate}}% Rate`;
      }}

      // Tab counts
      document.getElementById('count-all').innerText = total;
      document.getElementById('count-ready').innerText = ready;
      document.getElementById('count-blasted').innerText = blasted;
      document.getElementById('count-replied').innerText = replied;
      document.getElementById('count-need_enrichment').innerText = needEnrich;
    }}

    function setFilterTab(tabName) {{
      currentFilterTab = tabName;
      ['all', 'ready', 'blasted', 'replied', 'need_enrichment'].forEach(t => {{
        const btn = document.getElementById(`tab-${{t}}`);
        if (t === tabName) {{
          btn.className = 'px-3 py-1.5 rounded-md font-medium text-white bg-slate-800 transition';
        }} else {{
          btn.className = 'px-3 py-1.5 rounded-md font-medium text-slate-400 hover:text-white transition';
        }}
      }});
      renderTable();
    }}

    function getFilteredBuyers() {{
      const query = (document.getElementById('search-input').value || '').toLowerCase().trim();

      return allBuyers.filter(b => {{
        // Tab filter
        if (currentFilterTab === 'ready' && b.status !== 'Ready to Blast') return false;
        if (currentFilterTab === 'blasted' && b.status !== 'Blasted') return false;
        if (currentFilterTab === 'replied' && b.status !== 'Replied') return false;
        if (currentFilterTab === 'need_enrichment' && b.status !== 'Need Enrichment') return false;

        // Search query
        if (query) {{
          const cname = (b.company_name || '').toLowerCase();
          const email = (b.primary_email || '').toLowerCase();
          const state = (b.state || '').toLowerCase();
          const suppliers = (b.indonesian_suppliers || []).join(' ').toLowerCase();
          if (!cname.includes(query) && !email.includes(query) && !state.includes(query) && !suppliers.includes(query)) {{
            return false;
          }}
        }}
        return true;
      }});
    }}

    function renderTable() {{
      const tbody = document.getElementById('buyers-table-body');
      const emptyState = document.getElementById('empty-state');
      const filtered = getFilteredBuyers();

      if (filtered.length === 0) {{
        tbody.innerHTML = '';
        emptyState.classList.remove('hidden');
        return;
      }}

      emptyState.classList.add('hidden');
      tbody.innerHTML = filtered.map(b => {{
        const statusBadge = getStatusBadge(b.status);
        const suppliersList = (b.indonesian_suppliers || []).map(s => 
          `<span class="inline-block px-1.5 py-0.5 text-[10px] bg-slate-800 border border-slate-700/60 rounded text-slate-300 mr-1">${{s.replace('PT ', '')}}</span>`
        ).join('');

        const emailCell = b.primary_email ? `
          <div class="space-y-0.5">
            <div class="flex items-center space-x-1.5">
              <span class="font-mono text-emerald-400 font-medium">${{b.primary_email}}</span>
              <button onclick="copyToClipboard('${{b.primary_email}}')" title="Copy Email" class="text-slate-500 hover:text-slate-300">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
              </button>
            </div>
            <div class="text-[10px] text-slate-500 flex items-center space-x-1">
              <span class="inline-block w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              <span>Confidence: ${{b.confidence_score}}% (${{b.contact_type || 'Verified'}})</span>
            </div>
          </div>
        ` : `
          <div class="text-slate-500 italic flex items-center space-x-1">
            <span class="inline-block w-1.5 h-1.5 rounded-full bg-slate-600"></span>
            <span>No email found yet</span>
          </div>
        `;

        const websiteLink = b.website ? 
          `<a href="https://${{b.website}}" target="_blank" class="text-xs text-sky-400 hover:underline flex items-center space-x-1">
            <span>${{b.website}}</span>
            <svg class="w-3 h-3 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
          </a>` : '';

        return `
          <tr class="hover:bg-slate-800/40 transition group">
            <td class="py-3 px-4">
              <div class="font-medium text-white text-sm flex items-center space-x-2">
                <span>${{b.company_name}}</span>
                <span class="px-1.5 py-0.2 rounded text-[10px] bg-slate-800 text-slate-400 font-mono">${{b.state}}</span>
              </div>
              <div class="mt-0.5">${{websiteLink}}</div>
              <div class="text-[11px] text-slate-500 truncate max-w-xs mt-0.5">${{b.address || ''}}</div>
            </td>

            <td class="py-3 px-4">
              ${{emailCell}}
            </td>

            <td class="py-3 px-4 whitespace-nowrap">
              <div class="text-white font-medium">${{b.shipments_12m || 0}} FCL <span class="text-slate-500 font-normal">/ yr</span></div>
              <div class="text-[11px] text-slate-500">Total: ${{b.total_shipments || 0}} containers</div>
            </td>

            <td class="py-3 px-4 max-w-xs">
              <div class="flex flex-wrap gap-1">${{suppliersList || '<span class="text-slate-600">-</span>'}}</div>
            </td>

            <td class="py-3 px-4 whitespace-nowrap">
              ${{statusBadge}}
              ${{b.blasted_at ? `<div class="text-[10px] text-slate-500 mt-1">Blasted: ${{b.blasted_at}}</div>` : ''}}
            </td>

            <td class="py-3 px-4 text-right whitespace-nowrap space-x-1">
              <button onclick="openEmailModal('${{b.id}}')" class="px-2.5 py-1 text-xs font-medium rounded bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 border border-emerald-500/30 transition">
                Pitch Draft
              </button>
              <select onchange="updateBuyerStatus('${{b.id}}', this.value)" class="bg-slate-950 border border-slate-800 rounded px-2 py-1 text-[11px] text-slate-300 focus:outline-none">
                <option value="Ready to Blast" ${{b.status === 'Ready to Blast' ? 'selected' : ''}}>Ready</option>
                <option value="Blasted" ${{b.status === 'Blasted' ? 'selected' : ''}}>Blasted</option>
                <option value="Replied" ${{b.status === 'Replied' ? 'selected' : ''}}>Replied</option>
                <option value="Need Enrichment" ${{b.status === 'Need Enrichment' ? 'selected' : ''}}>Enrich</option>
              </select>
            </td>
          </tr>
        `;
      }}).join('');
    }}

    function getStatusBadge(status) {{
      switch(status) {{
        case 'Ready to Blast':
          return '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">Ready to Blast</span>';
        case 'Blasted':
          return '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-sky-500/10 text-sky-400 border border-sky-500/20">Blasted / Sent</span>';
        case 'Replied':
          return '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-amber-500/10 text-amber-400 border border-amber-500/20">Replied / Warm</span>';
        default:
          return '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-slate-800 text-slate-400 border border-slate-700">Need Enrichment</span>';
      }}
    }}

    function openEmailModal(buyerId) {{
      const buyer = allBuyers.find(b => b.id === buyerId);
      if (!buyer) return;
      activeModalBuyer = buyer;

      document.getElementById('modal-target-company').innerText = buyer.company_name;
      document.getElementById('modal-email').innerText = buyer.primary_email || 'procurement@' + (buyer.website || 'importer.com');
      document.getElementById('modal-fcl').innerText = `${{buyer.shipments_12m || 0}} FCL Containers`;
      document.getElementById('modal-suppliers').innerText = (buyer.indonesian_suppliers || []).join(', ') || 'Indonesian Packers';

      const subject = `Direct Indonesian Seafood Supply (FOB/CIF) - ${{buyer.company_name}} Sourcing Allocation`;
      const body = `Dear Procurement Team at ${{buyer.company_name}},

We noticed ${{buyer.company_name}}'s regular container imports of Frozen Vannamei Shrimp and Cephalopods from Indonesia (over ${{buyer.shipments_12m || 0}} FCL in the last 12 months).

Gocean is an Indonesian seafood export & trading partner based in Surabaya, connecting US direct seafood importers with certified processing facilities (HACCP, US FDA Foreign Supplier Verification registered, BAP compliant).

We currently have immediate container allocation for Q1 2027 loading:
- Frozen Vannamei Shrimp (IQF / Block, HLSO, PDTO, Raw & Cooked, sizes 16/20, 21/25, 26/30, 31/40)
- Frozen Baby Octopus (Whole Cleaned, Flower style, Block & IQF)
- Frozen Squid / Cuttlefish (Tubes & Tentacles)

Are you open to reviewing our current FOB Surabaya and CIF US West Coast spot quotation for next month's loading schedule?

Best regards,

Dimitri Ahmad
Head of Sourcing & Trade Desk | Gocean Export
Surabaya, Indonesia
WhatsApp: +62 812-XXXX-XXXX
Website: gocean.id`;

      document.getElementById('modal-subject').value = subject;
      document.getElementById('modal-body').value = body;

      const recipient = buyer.primary_email || '';
      const mailtoUrl = `mailto:${{encodeURIComponent(recipient)}}?subject=${{encodeURIComponent(subject)}}&body=${{encodeURIComponent(body)}}`;
      document.getElementById('modal-mailto-link').href = mailtoUrl;

      document.getElementById('email-modal').classList.remove('hidden');
    }}

    function closeEmailModal() {{
      document.getElementById('email-modal').classList.add('hidden');
      activeModalBuyer = null;
    }}

    function copyEmailText() {{
      const subject = document.getElementById('modal-subject').value;
      const body = document.getElementById('modal-body').value;
      const fullText = `Subject: ${{subject}}\\n\\n${{body}}`;
      copyToClipboard(fullText);
      alert('Email pitch copied to clipboard.');
    }}

    async function markCurrentAsBlasted() {{
      if (!activeModalBuyer) return;
      await updateBuyerStatus(activeModalBuyer.id, 'Blasted', 'Pitch dispatched via dashboard modal.');
      closeEmailModal();
    }}

    async function updateBuyerStatus(buyerId, newStatus, customNotes) {{
      const buyer = allBuyers.find(b => b.id === buyerId);
      if (buyer) {{
        buyer.status = newStatus;
        if (newStatus === 'Blasted') {{
          buyer.blasted_at = new Date().toISOString().replace('T', ' ').substring(0, 16) + ' WIB';
        }}
        if (customNotes) {{
          buyer.notes = customNotes;
        }}
      }}

      // Post update to local server if live
      try {{
        await fetch(`/api/buyers/${{encodeURIComponent(buyerId)}}/status`, {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ status: newStatus, notes: customNotes || '' }})
        }});
      }} catch(e) {{
        console.log('Saved to local session state.');
      }}

      updateDashboard();
    }}

    function copyToClipboard(text) {{
      navigator.clipboard.writeText(text);
    }}

    function exportFilteredCSV() {{
      const filtered = getFilteredBuyers();
      if (filtered.length === 0) return;

      const headers = ['ID', 'Company Name', 'Status', 'State', 'Website', 'Primary Contact Email', 'Confidence Score', '12M Shipments (FCL)', 'Total Shipments', 'Existing Indonesian Suppliers', 'Blasted At', 'Notes'];
      const rows = filtered.map(b => [
        `"${{b.id}}"`,
        `"${{b.company_name.replace(/"/g, '""')}}"`,
        `"${{b.status}}"`,
        `"${{b.state}}"`,
        `"${{b.website || ''}}"`,
        `"${{b.primary_email || ''}}"`,
        `"${{b.confidence_score}}%"`,
        b.shipments_12m || 0,
        b.total_shipments || 0,
        `"${{(b.indonesian_suppliers || []).join('; ')}}"`,
        `"${{b.blasted_at || '-'}}"`,
        `"${{(b.notes || '').replace(/"/g, '""')}}"`
      ]);

      const csvContent = "data:text/csv;charset=utf-8," + [headers.join(','), ...rows.map(e => e.join(','))].join('\\n');
      const encodedUri = encodeURI(csvContent);
      const link = document.createElement("a");
      link.setAttribute("href", encodedUri);
      link.setAttribute("download", `gocean_blasting_dashboard_${{currentFilterTab}}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }}
  </script>
</body>
</html>'''

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"[OK] Successfully generated: {OUTPUT_HTML} ({len(html_content):,} bytes)")

if __name__ == "__main__":
    generate()
