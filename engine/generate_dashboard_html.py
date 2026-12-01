#!/usr/bin/env python3
"""
Generates the pristine Light-Mode Gocean Intelligence & Blasting Console.
Crafted under OpenDesign Craft & Anti-Slop Standards:
- Clean, crisp, high-contrast light theme (zinc/slate canvas, zero dark mode slop).
- Linear / Stripe Dashboard scaffold sidebar.
- Border-delimited KPI strip.
- Dense, readable data table with tabular figures.
- Slide-over drawer for reviewing buyer intelligence & drafting pitches.
- Zero emojis, zero em dashes, zero generic AI boilerplate.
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
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Gocean Export Intelligence - US Seafood Buyer & Blasting Console</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      theme: {{
        extend: {{
          fontFamily: {{
            sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', '"Helvetica Neue"', 'Arial', 'sans-serif'],
            mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'Monaco', 'Consolas', 'monospace']
          }}
        }}
      }}
    }}
  </script>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background-color: #f8fafc;
      color: #0f172a;
    }}
    /* Custom refined scrollbar */
    ::-webkit-scrollbar {{
      width: 5px;
      height: 5px;
    }}
    ::-webkit-scrollbar-track {{
      background: #f1f5f9;
    }}
    ::-webkit-scrollbar-thumb {{
      background: #cbd5e1;
      border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
      background: #94a3b8;
    }}
    .tabular-nums {{
      font-variant-numeric: tabular-nums;
    }}
  </style>
</head>
<body class="h-screen flex overflow-hidden bg-slate-50 text-slate-900 antialiased selection:bg-slate-900 selection:text-white">

  <!-- ========================================================================= -->
  <!-- LEFT SCAFFOLD SIDEBAR (Linear / Stripe Standard) -->
  <!-- ========================================================================= -->
  <aside class="w-64 bg-white border-r border-slate-200 flex flex-col flex-shrink-0 z-30 select-none">
    
    <!-- Workspace Brand Header -->
    <div class="h-14 px-4 flex items-center justify-between border-b border-slate-200/80">
      <div class="flex items-center space-x-2.5">
        <div class="w-7 h-7 rounded bg-slate-950 flex items-center justify-center text-white font-semibold text-xs tracking-wider shadow-sm">
          GO
        </div>
        <div>
          <div class="text-xs font-semibold text-slate-900 tracking-tight leading-none">Gocean Export</div>
          <div class="text-[10px] text-slate-500 mt-0.5">Seafood Trade Desk</div>
        </div>
      </div>
      <span class="text-[10px] px-1.5 py-0.5 rounded font-mono font-medium bg-slate-100 text-slate-600 border border-slate-200">v2.4</span>
    </div>

    <!-- Navigation & Segment Filters -->
    <div class="flex-1 py-4 px-3 space-y-6 overflow-y-auto">
      
      <!-- Primary Status Segment -->
      <div>
        <div class="px-2 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Pipeline Triage</div>
        <nav class="mt-2 space-y-0.5">
          <button onclick="setFilterTab('all')" id="tab-all" class="w-full flex items-center justify-between px-2.5 py-2 text-xs font-medium rounded text-slate-900 bg-slate-100 transition">
            <span class="flex items-center space-x-2">
              <svg class="w-4 h-4 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M4 6h16M4 12h16M4 18h7"/></svg>
              <span>All Importers</span>
            </span>
            <span id="count-all" class="text-[11px] font-mono text-slate-500 tabular-nums">0</span>
          </button>

          <button onclick="setFilterTab('ready')" id="tab-ready" class="w-full flex items-center justify-between px-2.5 py-2 text-xs font-medium rounded text-slate-600 hover:text-slate-900 hover:bg-slate-50 transition">
            <span class="flex items-center space-x-2">
              <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
              <span>Ready to Blast</span>
            </span>
            <span id="count-ready" class="text-[11px] font-mono px-1.5 py-0.2 rounded bg-emerald-50 text-emerald-700 font-semibold border border-emerald-200/60 tabular-nums">0</span>
          </button>

          <button onclick="setFilterTab('blasted')" id="tab-blasted" class="w-full flex items-center justify-between px-2.5 py-2 text-xs font-medium rounded text-slate-600 hover:text-slate-900 hover:bg-slate-50 transition">
            <span class="flex items-center space-x-2">
              <span class="w-2 h-2 rounded-full bg-sky-500"></span>
              <span>Blasted / Sent</span>
            </span>
            <span id="count-blasted" class="text-[11px] font-mono px-1.5 py-0.2 rounded bg-sky-50 text-sky-700 font-medium border border-sky-200/60 tabular-nums">0</span>
          </button>

          <button onclick="setFilterTab('replied')" id="tab-replied" class="w-full flex items-center justify-between px-2.5 py-2 text-xs font-medium rounded text-slate-600 hover:text-slate-900 hover:bg-slate-50 transition">
            <span class="flex items-center space-x-2">
              <span class="w-2 h-2 rounded-full bg-amber-500"></span>
              <span>Replied / Warm</span>
            </span>
            <span id="count-replied" class="text-[11px] font-mono px-1.5 py-0.2 rounded bg-amber-50 text-amber-800 font-semibold border border-amber-200/60 tabular-nums">0</span>
          </button>

          <button onclick="setFilterTab('need_enrichment')" id="tab-need_enrichment" class="w-full flex items-center justify-between px-2.5 py-2 text-xs font-medium rounded text-slate-600 hover:text-slate-900 hover:bg-slate-50 transition">
            <span class="flex items-center space-x-2">
              <span class="w-2 h-2 rounded-full bg-slate-300"></span>
              <span>Need Enrichment</span>
            </span>
            <span id="count-need_enrichment" class="text-[11px] font-mono text-slate-400 tabular-nums">0</span>
          </button>
        </nav>
      </div>

      <!-- Commodity Scope -->
      <div>
        <div class="px-2 text-[10px] font-semibold uppercase tracking-wider text-slate-400">Target Commodities</div>
        <div class="mt-2 space-y-1.5 text-xs">
          <div class="p-2.5 rounded border border-slate-200 bg-white shadow-xs">
            <div class="flex items-center justify-between">
              <span class="font-mono text-[10px] font-semibold text-slate-500">HS 0306.17</span>
              <span class="text-[10px] px-1.5 py-0.2 rounded bg-slate-100 text-slate-600 font-medium">Frozen IQF</span>
            </div>
            <div class="text-[11px] font-medium text-slate-800 mt-1">Shrimp & Prawns (Vannamei)</div>
          </div>

          <div class="p-2.5 rounded border border-slate-200 bg-white shadow-xs">
            <div class="flex items-center justify-between">
              <span class="font-mono text-[10px] font-semibold text-slate-500">HS 0307.52</span>
              <span class="text-[10px] px-1.5 py-0.2 rounded bg-slate-100 text-slate-600 font-medium">Block / Clean</span>
            </div>
            <div class="text-[11px] font-medium text-slate-800 mt-1">Cephalopods (Octopus & Squid)</div>
          </div>
        </div>
      </div>

      <!-- Customs Source Attribution -->
      <div class="p-2.5 rounded border border-slate-200 bg-slate-50 text-[11px] text-slate-600 space-y-1">
        <div class="font-medium text-slate-900">Customs Intelligence Source:</div>
        <div>US Customs and Border Protection Sea Cargo Manifests (ACE Bill of Lading via ImportYeti).</div>
      </div>

    </div>

    <!-- Sidebar Footer -->
    <div class="p-3 border-t border-slate-200 bg-slate-50 flex items-center justify-between text-xs text-slate-600">
      <div class="flex items-center space-x-2">
        <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
        <span class="font-medium text-slate-700 text-[11px]">Database Synchronized</span>
      </div>
      <button onclick="syncData()" title="Sync data with server" class="p-1 hover:text-slate-900 text-slate-500 rounded transition">
        <svg id="sync-spinner" class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
      </button>
    </div>
  </aside>

  <!-- ========================================================================= -->
  <!-- MAIN WORKSPACE VIEWPORT -->
  <!-- ========================================================================= -->
  <div class="flex-1 flex flex-col min-w-0 overflow-hidden bg-slate-50">
    
    <!-- Top Action Bar -->
    <header class="h-14 bg-white border-b border-slate-200 px-6 flex items-center justify-between flex-shrink-0 z-10">
      <div class="flex items-center space-x-3">
        <h2 class="text-sm font-semibold text-slate-900">Buyer Outbound Management</h2>
        <span class="text-slate-300">/</span>
        <span id="active-tab-label" class="text-xs text-slate-500 font-medium">All Importers</span>
      </div>

      <div class="flex items-center space-x-3">
        <!-- Search Input -->
        <div class="relative w-72">
          <input type="text" id="search-input" oninput="applyFilters()" placeholder="Filter company, supplier, state..." 
                 class="w-full bg-slate-50 border border-slate-200 rounded-md pl-8 pr-3 py-1.5 text-xs text-slate-900 placeholder-slate-400 focus:outline-none focus:border-slate-400 focus:bg-white transition">
          <svg class="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
        </div>

        <!-- Export CSV Button -->
        <button onclick="exportFilteredCSV()" class="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-md text-xs font-medium text-slate-700 bg-white hover:bg-slate-50 border border-slate-200 shadow-xs transition">
          <svg class="w-3.5 h-3.5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
          <span>Export CSV</span>
        </button>

        <!-- Blast Email Button -->
        <button onclick="openBlastModal()" class="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-md text-xs font-medium text-white bg-slate-900 hover:bg-slate-800 border border-slate-900 shadow-xs transition">
          <svg class="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/></svg>
          <span>Blast Email</span>
        </button>
      </div>
    </header>

    <!-- Main Content Area -->
    <div class="flex-1 overflow-y-auto p-6 space-y-5">

      <!-- =================================================================== -->
      <!-- BORDER-DELIMITED KPI STRIP (Stripe / Linear Craft) -->
      <!-- =================================================================== -->
      <div class="bg-white border border-slate-200 rounded-lg shadow-xs overflow-hidden">
        <div class="grid grid-cols-2 md:grid-cols-5 divide-y md:divide-y-0 md:divide-x divide-slate-200">
          
          <div class="p-4">
            <div class="text-[11px] font-medium text-slate-500 uppercase tracking-wider">Total Indexed</div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="stat-total" class="text-2xl font-bold text-slate-900 tracking-tight tabular-nums">0</span>
              <span class="text-xs text-slate-500 font-normal">importers</span>
            </div>
            <div class="text-[11px] text-slate-400 mt-0.5">Direct US Consignees</div>
          </div>

          <div class="p-4 bg-emerald-50/30">
            <div class="text-[11px] font-medium text-emerald-800 uppercase tracking-wider">Ready to Blast</div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="stat-ready" class="text-2xl font-bold text-emerald-700 tracking-tight tabular-nums">0</span>
              <span class="text-xs text-emerald-700 font-medium">verified</span>
            </div>
            <div class="text-[11px] text-emerald-600 mt-0.5">MX Active & Verified Email</div>
          </div>

          <div class="p-4">
            <div class="text-[11px] font-medium text-sky-800 uppercase tracking-wider">Blasted / Sent</div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="stat-blasted" class="text-2xl font-bold text-sky-700 tracking-tight tabular-nums">0</span>
              <span class="text-xs text-sky-700 font-medium">dispatched</span>
            </div>
            <div class="text-[11px] text-slate-400 mt-0.5">Cold pitch delivered</div>
          </div>

          <div class="p-4 bg-amber-50/30">
            <div class="text-[11px] font-medium text-amber-800 uppercase tracking-wider">Replied / Warm</div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="stat-replied" class="text-2xl font-bold text-amber-700 tracking-tight tabular-nums">0</span>
              <span id="stat-rate" class="text-xs text-amber-700 font-medium">50% Rate</span>
            </div>
            <div class="text-[11px] text-amber-600 mt-0.5">Interested in FOB Surabaya</div>
          </div>

          <div class="p-4 col-span-2 md:col-span-1">
            <div class="text-[11px] font-medium text-slate-500 uppercase tracking-wider">Annual FCL Volume</div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="stat-fcl" class="text-2xl font-bold text-slate-900 tracking-tight tabular-nums">0</span>
              <span class="text-xs text-slate-500 font-normal">containers</span>
            </div>
            <div class="text-[11px] text-slate-400 mt-0.5">Total demand tracked</div>
          </div>

        </div>
      </div>

      <!-- =================================================================== -->
      <!-- DATA TABLE (High Contrast, Dense, Professional) -->
      <!-- =================================================================== -->
      <div class="bg-white border border-slate-200 rounded-lg shadow-xs overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full text-left text-xs text-slate-700">
            <thead class="bg-slate-50 border-b border-slate-200 text-[11px] font-semibold text-slate-600 uppercase tracking-wider select-none">
              <tr>
                <th scope="col" class="py-3 px-4">Importer / Company</th>
                <th scope="col" class="py-3 px-4">Contact Point & Verification</th>
                <th scope="col" class="py-3 px-4">12M FCL Volume</th>
                <th scope="col" class="py-3 px-4">Indonesian Suppliers</th>
                <th scope="col" class="py-3 px-4">Pipeline Status</th>
                <th scope="col" class="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody id="buyers-table-body" class="divide-y divide-slate-100 font-normal">
              <!-- Rendered by JS -->
            </tbody>
          </table>
        </div>

        <!-- Empty State -->
        <div id="empty-state" class="hidden py-14 text-center">
          <svg class="mx-auto h-8 w-8 text-slate-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
          <p class="text-xs font-semibold text-slate-800">No buyer records match your criteria.</p>
          <p class="text-[11px] text-slate-500 mt-0.5">Try clearing the search filter or switching to another pipeline tab.</p>
        </div>
      </div>

    </div>
  </div>

  <!-- ========================================================================= -->
  <!-- SLIDE-OVER DETAIL & PITCH DRAWER (Linear Style, from the right) -->
  <!-- ========================================================================= -->
  <div id="drawer-backdrop" onclick="closeDrawer()" class="hidden fixed inset-0 bg-slate-900/20 backdrop-blur-xs z-40 transition-opacity"></div>
  
  <aside id="detail-drawer" class="fixed inset-y-0 right-0 w-[560px] bg-white border-l border-slate-200 shadow-2xl z-50 transform translate-x-full transition-transform duration-200 ease-in-out flex flex-col">
    
    <!-- Drawer Header -->
    <div class="h-14 px-6 border-b border-slate-200 flex items-center justify-between flex-shrink-0 bg-slate-50/60">
      <div class="flex items-center space-x-2">
        <span id="drawer-badge-status"></span>
        <span class="text-xs font-mono text-slate-400" id="drawer-id">BUYER-001</span>
      </div>
      <button onclick="closeDrawer()" class="p-1 rounded text-slate-400 hover:text-slate-700 hover:bg-slate-200/60 transition">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
      </button>
    </div>

    <!-- Drawer Scrollable Body -->
    <div class="flex-1 overflow-y-auto p-6 space-y-6 text-xs text-slate-700">
      
      <!-- Company Overview Header -->
      <div>
        <h3 id="drawer-company" class="text-lg font-bold text-slate-900 tracking-tight leading-tight">Company Name</h3>
        <div class="mt-1 flex items-center space-x-3 text-slate-500">
          <span id="drawer-state" class="font-mono text-xs font-medium text-slate-700 bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">WA</span>
          <span id="drawer-website-container"></span>
          <span id="drawer-phone" class="text-slate-500 font-mono text-[11px]">+1 800-000-0000</span>
        </div>
        <p id="drawer-address" class="text-slate-500 mt-2 text-[11px] leading-relaxed">Address details</p>
      </div>

      <!-- Trade Volume Breakdown -->
      <div class="grid grid-cols-2 gap-3 p-3.5 rounded-lg border border-slate-200 bg-slate-50/80">
        <div>
          <span class="text-[10px] font-semibold uppercase tracking-wider text-slate-400">12M Sea Shipments</span>
          <div class="mt-1 text-base font-bold text-slate-900 font-mono tabular-nums"><span id="drawer-12m">0</span> FCL</div>
          <div class="text-[10px] text-slate-500 mt-0.5">Containers imported in last 12 months</div>
        </div>
        <div>
          <span class="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Total Historical Volume</span>
          <div class="mt-1 text-base font-bold text-slate-900 font-mono tabular-nums"><span id="drawer-total">0</span> FCL</div>
          <div class="text-[10px] text-slate-500 mt-0.5">All-time US customs entries</div>
        </div>
      </div>

      <!-- Verified Suppliers in Indonesia -->
      <div>
        <span class="text-[10px] font-semibold uppercase tracking-wider text-slate-400 block mb-1.5">Existing Indonesian Suppliers (Competitors)</span>
        <div id="drawer-suppliers" class="flex flex-wrap gap-1.5">
          <!-- Rendered by JS -->
        </div>
      </div>

      <!-- Customs Product Sample -->
      <div>
        <span class="text-[10px] font-semibold uppercase tracking-wider text-slate-400 block mb-1">Customs Cargo Description Sample</span>
        <div id="drawer-sample" class="p-2.5 rounded bg-slate-50 border border-slate-200 font-mono text-[11px] text-slate-600 leading-relaxed break-words">
          Sample description
        </div>
      </div>

      <!-- Cold Pitch Composer Section -->
      <div class="pt-2 border-t border-slate-200 space-y-3">
        <div class="flex items-center justify-between">
          <span class="text-[11px] font-semibold uppercase tracking-wider text-slate-900">Direct Sourcing Cold Pitch</span>
          <span id="drawer-email-target" class="font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded text-[11px] border border-emerald-200 font-medium">email@domain.com</span>
        </div>

        <div class="space-y-1">
          <label class="text-[11px] font-medium text-slate-600">Pitch Angle (Sesuai Kebutuhan Buyer)</label>
          <select id="drawer-pitch-angle" onchange="refreshDrawerPitch()" class="w-full bg-white border border-slate-200 rounded px-2.5 py-1.5 text-xs text-slate-900 focus:outline-none focus:border-slate-400">
            <option value="auto">Auto-Matched (Recommended)</option>
            <option value="tuna_tilapia">Tuna (Canned/Pouch/Loin) &amp; Marine Tilapia</option>
            <option value="shrimp_va">Frozen Shrimp, Value-Added &amp; Octopus</option>
            <option value="asia_sashimi">Asia / Japan (Sushi Ebi, Sashimi Loin, Banana Shrimp)</option>
            <option value="followup">Follow-Up #1 (Post-Catalog)</option>
          </select>
        </div>

        <div class="space-y-1">
          <label class="text-[11px] font-medium text-slate-600">Subject</label>
          <input type="text" id="drawer-subject" class="w-full bg-slate-50 border border-slate-200 rounded px-2.5 py-1.5 text-xs text-slate-900 font-mono focus:outline-none focus:border-slate-400 focus:bg-white transition">
        </div>

        <div class="space-y-1">
          <label class="text-[11px] font-medium text-slate-600">Email Body</label>
          <textarea id="drawer-body" rows="9" class="w-full bg-slate-50 border border-slate-200 rounded p-2.5 text-xs text-slate-800 font-mono leading-relaxed focus:outline-none focus:border-slate-400 focus:bg-white transition"></textarea>
        </div>

        <!-- Notes / Blasting log -->
        <div class="space-y-1">
          <label class="text-[11px] font-medium text-slate-600">Internal Follow-up Notes</label>
          <input type="text" id="drawer-notes" placeholder="e.g. Sent introductory catalog. Follow up next Tuesday." class="w-full bg-slate-50 border border-slate-200 rounded px-2.5 py-1.5 text-xs text-slate-900 focus:outline-none focus:border-slate-400 focus:bg-white transition">
        </div>
      </div>

    </div>

    <!-- Drawer Footer Actions -->
    <div class="h-16 px-6 border-t border-slate-200 bg-slate-50 flex items-center justify-between flex-shrink-0">
      <div class="flex items-center space-x-2">
        <button onclick="copyDrawerEmailText()" class="px-3 py-1.5 rounded text-xs font-medium text-slate-700 bg-white hover:bg-slate-100 border border-slate-200 shadow-xs transition">
          Copy Text
        </button>
        <a id="drawer-mailto-link" href="#" target="_blank" class="px-3 py-1.5 rounded text-xs font-medium text-white bg-slate-900 hover:bg-slate-800 shadow-xs transition inline-flex items-center space-x-1">
          <span>Open in Mail</span>
          <svg class="w-3 h-3 text-slate-300" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
        </a>
      </div>

      <button onclick="markDrawerBuyerAsBlasted()" class="px-3.5 py-1.5 rounded text-xs font-medium text-sky-800 bg-sky-50 hover:bg-sky-100 border border-sky-200 transition">
        Mark as Blasted
      </button>
    </div>

  </aside>

  <!-- ========================================================================= -->
  <!-- CLIENT JAVASCRIPT & DATA HANDLING -->
  <!-- ========================================================================= -->
  <script>
    const EMBEDDED_BUYERS = {json_str};

    let allBuyers = [...EMBEDDED_BUYERS];
    let currentFilterTab = 'all';
    let activeDrawerBuyer = null;

    document.addEventListener('DOMContentLoaded', () => {{
      syncData();
    }});

    async function syncData() {{
      const spinner = document.getElementById('sync-spinner');
      if (spinner) spinner.classList.add('animate-spin');

      try {{
        const resp = await fetch('/api/buyers');
        if (resp.ok) {{
          const data = await resp.json();
          if (data.buyers && data.buyers.length > 0) {{
            allBuyers = data.buyers;
          }}
        }}
      }} catch (err) {{
        // Offline file:// mode fallback
      }} finally {{
        if (spinner) spinner.classList.remove('animate-spin');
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

      document.getElementById('count-all').innerText = total;
      document.getElementById('count-ready').innerText = ready;
      document.getElementById('count-blasted').innerText = blasted;
      document.getElementById('count-replied').innerText = replied;
      document.getElementById('count-need_enrichment').innerText = needEnrich;
    }}

    function setFilterTab(tabName) {{
      currentFilterTab = tabName;
      
      const tabLabels = {{
        'all': 'All Importers',
        'ready': 'Ready to Blast',
        'blasted': 'Blasted / Sent',
        'replied': 'Replied / Warm',
        'need_enrichment': 'Need Enrichment'
      }};
      document.getElementById('active-tab-label').innerText = tabLabels[tabName] || 'All Importers';

      ['all', 'ready', 'blasted', 'replied', 'need_enrichment'].forEach(t => {{
        const btn = document.getElementById(`tab-${{t}}`);
        if (t === tabName) {{
          btn.className = 'w-full flex items-center justify-between px-2.5 py-2 text-xs font-semibold rounded text-slate-900 bg-slate-100 transition';
        }} else {{
          btn.className = 'w-full flex items-center justify-between px-2.5 py-2 text-xs font-medium rounded text-slate-600 hover:text-slate-900 hover:bg-slate-50 transition';
        }}
      }});

      renderTable();
    }}

    function getFilteredBuyers() {{
      const query = (document.getElementById('search-input').value || '').toLowerCase().trim();

      return allBuyers.filter(b => {{
        if (currentFilterTab === 'ready' && b.status !== 'Ready to Blast') return false;
        if (currentFilterTab === 'blasted' && b.status !== 'Blasted') return false;
        if (currentFilterTab === 'replied' && b.status !== 'Replied') return false;
        if (currentFilterTab === 'need_enrichment' && b.status !== 'Need Enrichment') return false;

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
      tbody.innerHTML = filtered.map((b, idx) => {{
        const statusBadge = getStatusBadge(b.status);
        const suppliersList = (b.indonesian_suppliers || []).map(s => 
          `<span class="inline-block px-1.5 py-0.5 text-[10px] bg-slate-100 border border-slate-200 rounded text-slate-700 mr-1 font-medium">${{s.replace('PT ', '')}}</span>`
        ).join('');

        const emailCell = b.primary_email ? `
          <div>
            <div class="flex items-center space-x-1.5">
              <span class="font-mono text-slate-900 font-medium text-[11px]">${{b.primary_email}}</span>
              <button onclick="event.stopPropagation(); copyToClipboard('${{b.primary_email}}')" title="Copy Email" class="text-slate-400 hover:text-slate-700">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
              </button>
            </div>
            <div class="text-[10px] text-slate-500 flex items-center space-x-1 mt-0.5">
              <span class="inline-block w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              <span>${{b.confidence_score}}% confidence (${{b.contact_type || 'Verified'}})</span>
            </div>
          </div>
        ` : `
          <div class="text-slate-400 italic text-[11px] flex items-center space-x-1.5">
            <span class="inline-block w-1.5 h-1.5 rounded-full bg-slate-300"></span>
            <span>Needs enrichment</span>
          </div>
        `;

        const websiteDomain = b.website ? 
          `<a href="https://${{b.website}}" target="_blank" onclick="event.stopPropagation();" class="text-[11px] text-slate-500 hover:text-slate-900 hover:underline inline-flex items-center space-x-1">
            <span>${{b.website}}</span>
            <svg class="w-3 h-3 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
          </a>` : '';

        return `
          <tr onclick="openDrawer('${{b.id}}')" class="hover:bg-slate-50/80 cursor-pointer transition">
            <td class="py-3 px-4">
              <div class="flex items-center space-x-2">
                <span class="font-semibold text-slate-900 text-xs">${{b.company_name}}</span>
                <span class="px-1.5 py-0.2 rounded text-[10px] bg-slate-100 text-slate-600 font-mono font-medium">${{b.state}}</span>
              </div>
              <div class="mt-0.5">${{websiteDomain}}</div>
              <div class="text-[11px] text-slate-400 truncate max-w-xs mt-0.5">${{b.address || 'United States'}}</div>
            </td>

            <td class="py-3 px-4">
              ${{emailCell}}
            </td>

            <td class="py-3 px-4 whitespace-nowrap">
              <div class="font-mono text-xs font-semibold text-slate-900 tabular-nums">${{b.shipments_12m || 0}} FCL <span class="font-normal text-slate-400 font-sans text-[11px]">/ yr</span></div>
              <div class="text-[10px] text-slate-500 tabular-nums">Total: ${{b.total_shipments || 0}} containers</div>
            </td>

            <td class="py-3 px-4 max-w-xs">
              <div class="flex flex-wrap gap-1">${{suppliersList || '<span class="text-slate-300 text-[11px]">-</span>'}}</div>
            </td>

            <td class="py-3 px-4 whitespace-nowrap">
              ${{statusBadge}}
              ${{b.blasted_at ? `<div class="text-[10px] text-slate-400 mt-1 font-mono">${{b.blasted_at}}</div>` : ''}}
            </td>

            <td class="py-3 px-4 text-right whitespace-nowrap space-x-2" onclick="event.stopPropagation();">
              <button onclick="openDrawer('${{b.id}}')" class="px-2.5 py-1 text-xs font-medium rounded bg-white text-slate-700 hover:bg-slate-100 border border-slate-200 shadow-xs transition">
                Draft Pitch
              </button>
              <select onchange="updateBuyerStatus('${{b.id}}', this.value)" class="bg-white border border-slate-200 rounded px-2 py-1 text-[11px] text-slate-700 focus:outline-none focus:border-slate-400 font-medium">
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
          return '<span class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200/60">Ready to Blast</span>';
        case 'Blasted':
          return '<span class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-sky-50 text-sky-700 border border-sky-200/60">Blasted / Sent</span>';
        case 'Replied':
          return '<span class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-50 text-amber-800 border border-amber-200/60">Replied / Warm</span>';
        default:
          return '<span class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-slate-100 text-slate-600 border border-slate-200">Need Enrichment</span>';
      }}
    }}

    function openDrawer(buyerId) {{
      const buyer = allBuyers.find(b => b.id === buyerId);
      if (!buyer) return;
      activeDrawerBuyer = buyer;

      document.getElementById('drawer-id').innerText = buyer.id;
      document.getElementById('drawer-company').innerText = buyer.company_name;
      document.getElementById('drawer-state').innerText = buyer.state || 'US';
      document.getElementById('drawer-phone').innerText = buyer.phone || '+1 (US Office)';
      document.getElementById('drawer-address').innerText = buyer.address || 'United States';
      document.getElementById('drawer-12m').innerText = buyer.shipments_12m || 0;
      document.getElementById('drawer-total').innerText = buyer.total_shipments || 0;
      document.getElementById('drawer-sample').innerText = buyer.product_sample || 'Frozen Shrimp / Cephalopods (IQF / Block)';
      document.getElementById('drawer-notes').value = buyer.notes || '';

      document.getElementById('drawer-badge-status').innerHTML = getStatusBadge(buyer.status);

      if (buyer.website) {{
        document.getElementById('drawer-website-container').innerHTML = 
          `<a href="https://${{buyer.website}}" target="_blank" class="text-xs text-sky-600 hover:underline font-medium">${{buyer.website}}</a>`;
      }} else {{
        document.getElementById('drawer-website-container').innerHTML = '<span class="text-slate-400 text-xs">No website</span>';
      }}

      // Suppliers tags
      const sups = buyer.indonesian_suppliers || [];
      if (sups.length > 0) {{
        document.getElementById('drawer-suppliers').innerHTML = sups.map(s => 
          `<span class="px-2 py-1 rounded bg-slate-100 border border-slate-200 font-medium text-slate-800 text-[11px]">${{s}}</span>`
        ).join('');
      }} else {{
        document.getElementById('drawer-suppliers').innerHTML = '<span class="text-slate-400">No Indonesian exporter history recorded</span>';
      }}

      // Pitch generation
      const targetEmail = buyer.primary_email || `procurement@${{buyer.website || 'seafood.com'}}`;
      document.getElementById('drawer-email-target').innerText = targetEmail;
      document.getElementById('drawer-pitch-angle').value = 'auto';
      refreshDrawerPitch();

      // Show drawer
      document.getElementById('drawer-backdrop').classList.remove('hidden');
      document.getElementById('detail-drawer').classList.remove('translate-x-full');
    }}

    function refreshDrawerPitch() {{
      if (!activeDrawerBuyer) return;
      const buyer = activeDrawerBuyer;
      const angleSel = document.getElementById('drawer-pitch-angle').value;
      const commLow = (buyer.commodities || '').toLowerCase();
      const regLow = (buyer.region || buyer.state || '').toLowerCase();

      let mode = angleSel;
      if (mode === 'auto') {{
        if (commLow.includes('tuna') || commLow.includes('tilapia')) mode = 'tuna_tilapia';
        else if (regLow.includes('asia')) mode = 'asia_sashimi';
        else mode = 'shrimp_va';
      }}

      const sups = buyer.indonesian_suppliers || [];
      const hasIndSups = sups.length > 0 && !sups.join(' ').includes('Target Buyer');
      const fcl = buyer.shipments_12m || 0;
      const contextLine = hasIndSups && fcl > 0
        ? `We noticed ${{buyer.company_name}} actively imports Indonesian seafood (${{fcl}} FCL recorded in the past 12 months)`
        : hasIndSups
          ? `We noticed ${{buyer.company_name}} sources seafood from Indonesian/global packers`
          : `We are reaching out to ${{buyer.company_name}} regarding direct export supply from Indonesia`;

      let subject = '';
      let productLines = '';
      let certFocus = 'FDA, EU Number, BRC, HACCP, GMP, MSC CoC, HALAL, OU, SEDEX, Fair Trade, GACC, and Taiwan Registration.';

      if (mode === 'tuna_tilapia') {{
        subject = `Direct Indonesian Supply: Tuna (Canned/Pouch/Loin) & Tilapia for ${{buyer.company_name}}`;
        productLines =
          `- Canned Tuna & Aluminum Retort Pouch (Skipjack & Yellowfin, 100 MT/day capacity)\n` +
          `- Yellowfin Tuna Loin / Steak / Saku / Cube (AAA/AA Sashimi Grade, CO / Non-CO, up to 3,000 MT/yr)\n` +
          `- Marine Tilapia Fillet IQF (Skin-On / Skin-Off / Sashimi-treated, 60-130g)\n` +
          `- Raw & Cooked Vannamei Shrimp IQF & Value-Added Shrimp`;
      }} else if (mode === 'asia_sashimi') {{
        subject = `Direct Indonesian Sashimi Tuna, Sushi/Nobashi Ebi & Wild Banana Shrimp for ${{buyer.company_name}}`;
        productLines =
          `- Premium Cut Vannamei: Sushi Ebi (2L/3L/4L) & Nobashi Ebi (21-25, 26-30)\n` +
          `- Frozen Wild-Caught Banana Shrimp (Fenneropenaeus merguiensis, Grade A/B) & Black Tiger\n` +
          `- Yellowfin Tuna Loin / Saku / Steak (AAA/AA Sashimi Grade) & Sashimi-treated Tilapia Fillet\n` +
          `- Value-Added: Ebi Fry, Shrimp Gyoza, Shrimp Wonton, Tempura Prawn`;
      }} else if (mode === 'followup') {{
        subject = `Follow-Up: Gocean Export Specifications & FOB/CIF Allocation for ${{buyer.company_name}}`;
        productLines =
          `- Tuna Line: Canned Tuna, Retort Pouch (100 MT/day), Yellowfin Loin/Saku (3,000 MT/yr)\n` +
          `- Shrimp Line: Raw/Cooked Vannamei IQF (25 MT/day), Black Tiger, Wild Banana Shrimp\n` +
          `- Value-Added & Tilapia: Tempura, Ebi Fry, Breaded Shrimp, Gyoza, Marine Tilapia Fillet, Octopus`;
      }} else {{
        subject = `Direct Indonesian Frozen Shrimp, Value-Added & Octopus Supply for ${{buyer.company_name}}`;
        productLines =
          `- Frozen Vannamei Shrimp IQF (HOSO, HLSO, PDTO, PND, Cooked CPDTO/CPND, up to 25 MT/day)\n` +
          `- Frozen Black Tiger (Penaeus monodon) & Wild-Caught Banana Shrimp\n` +
          `- Value-Added Shrimp (Tempura Prawn, Ebi Fry, Breaded Butterfly/Coconut, Skewers, Gyoza)\n` +
          `- Frozen Octopus (Whole, Flower, Ball Type, Grade A) & Yellowfin Tuna Loin / Canned Tuna`;
      }}

      const body = mode === 'followup'
        ? `Dear ${{buyer.company_name}} Procurement Team,\n\nFollowing up on our previous note regarding direct Indonesian seafood supply from Gocean Export (PT. Empat Berkah Milionere).\n\nIf you are planning Q1/Q2 container allocations (20ft/40ft FCL & Reefer, FOB/CFR/CIF), we can share updated specs and spot pricing for:\n${{productLines}}\n\nCertifications: ${{certFocus}}\n\nPlease let us know which items and sizes match your current buying schedule.\n\nBest regards,\n\nDimitri Ahmad\nExport Director | Gocean Export (PT. Empat Berkah Milionere)\nBitung & Jakarta Factories | Bandar Lampung Office\nEmail: goceanexport@gmail.com\nWhatsApp: +62 821 2345 1174\nWeb: https://goceanexport.com`
        : `Dear ${{buyer.company_name}} Procurement Team,\n\n${{contextLine}}. We are Gocean Export (PT. Empat Berkah Milionere), an Indonesian seafood processor and exporter operating facilities in Bitung (North Sulawesi) and Jakarta.\n\nOur core export lines (20ft/40ft FCL & Reefer, FOB / CFR / CIF):\n${{productLines}}\n\nCertifications & Compliance:\n${{certFocus}}\n\nWe currently supply retail and foodservice buyers across Canada, the UK, EU, Australia, Japan, and ASEAN. If you are open to reviewing specifications or FOB/CIF pricing for upcoming containers, please reply to this email or reach us on WhatsApp and we will send our full Product Catalog and Company Profile.\n\nBest regards,\n\nDimitri Ahmad\nExport Director | Gocean Export (PT. Empat Berkah Milionere)\nEmail: goceanexport@gmail.com\nWhatsApp: +62 821 2345 1174\nWeb: https://goceanexport.com`;

      document.getElementById('drawer-subject').value = subject;
      document.getElementById('drawer-body').value = body;

      const recipient = buyer.primary_email || '';
      const mailtoUrl = `mailto:${{encodeURIComponent(recipient)}}?subject=${{encodeURIComponent(subject)}}&body=${{encodeURIComponent(body)}}`;
      document.getElementById('drawer-mailto-link').href = mailtoUrl;
    }}

    function closeDrawer() {{
      document.getElementById('drawer-backdrop').classList.add('hidden');
      document.getElementById('detail-drawer').classList.add('translate-x-full');
      activeDrawerBuyer = null;
    }}

    function copyDrawerEmailText() {{
      const subject = document.getElementById('drawer-subject').value;
      const body = document.getElementById('drawer-body').value;
      copyToClipboard(`Subject: ${{subject}}\\n\\n${{body}}`);
      alert('Email pitch copied to clipboard.');
    }}

    async function markDrawerBuyerAsBlasted() {{
      if (!activeDrawerBuyer) return;
      const notes = document.getElementById('drawer-notes').value || 'Pitch dispatched via dashboard.';
      await updateBuyerStatus(activeDrawerBuyer.id, 'Blasted', notes);
      closeDrawer();
    }}

    async function updateBuyerStatus(buyerId, newStatus, customNotes) {{
      const buyer = allBuyers.find(b => b.id === buyerId);
      if (buyer) {{
        buyer.status = newStatus;
        if (newStatus === 'Blasted' && !buyer.blasted_at) {{
          buyer.blasted_at = new Date().toISOString().replace('T', ' ').substring(0, 16) + ' WIB';
        }}
        if (customNotes !== undefined) {{
          buyer.notes = customNotes;
        }}
      }}

      try {{
        await fetch(`/api/buyers/${{encodeURIComponent(buyerId)}}/status`, {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ status: newStatus, notes: customNotes || '' }})
        }});
      }} catch(e) {{
        // Offline file mode
      }}

      updateDashboard();
      if (activeDrawerBuyer && activeDrawerBuyer.id === buyerId) {{
        document.getElementById('drawer-badge-status').innerHTML = getStatusBadge(newStatus);
      }}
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
      link.setAttribute("download", `gocean_seafood_buyers_${{currentFilterTab}}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }}

    // Close drawer on Escape key
    document.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') {{
        closeDrawer();
        closeBlastModal();
      }}
    }});

    function openBlastModal() {{
      document.getElementById('blastModal').classList.remove('hidden');
      document.getElementById('blastOutput').classList.add('hidden');
      document.getElementById('blastOutput').textContent = '';
    }}

    function closeBlastModal() {{
      document.getElementById('blastModal').classList.add('hidden');
    }}

    async function triggerBlast(isDryRun) {{
      const senderName = document.getElementById('blastSenderName').value.trim() || 'Gocean Export Team';
      const senderTitle = document.getElementById('blastSenderTitle').value.trim() || 'Export Sales';
      const appPassword = document.getElementById('blastAppPassword').value.trim();
      const limit = parseInt(document.getElementById('blastLimit').value, 10) || 10;
      const includePattern = document.getElementById('blastIncludePattern').checked;
      const outEl = document.getElementById('blastOutput');
      const sendBtn = document.getElementById('btnSendBlast');

      if (!isDryRun && !appPassword) {{
        outEl.classList.remove('hidden');
        outEl.textContent = 'Error: Masukkan Google App Password (16 digit) untuk goceanexport@gmail.com.';
        return;
      }}

      outEl.classList.remove('hidden');
      outEl.textContent = isDryRun ? 'Generating preview...' : 'Sending emails via Gmail SMTP...';
      sendBtn.disabled = true;

      try {{
        const resp = await fetch('/api/blast', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{
            dry_run: isDryRun,
            sender_name: senderName,
            sender_title: senderTitle,
            app_password: appPassword,
            limit: limit,
            include_pattern: includePattern
          }})
        }});
        const data = await resp.json();
        if (!resp.ok || data.error) {{
          outEl.textContent = 'Error: ' + (data.error || 'Request failed');
        }} else if (data.dry_run) {{
          const lines = (data.previews || []).map((p, idx) => `${{idx+1}}. [${{p.id}}] ${{p.to}} | ${{p.subject}}`);
          outEl.textContent = `Preview Ready (${{data.count}} targets matched, showing ${{lines.length}}):\\n` + lines.join('\\n');
        }} else {{
          outEl.textContent = `Blast Selesai. Terkirim: ${{(data.sent || []).length}} | Gagal: ${{(data.failed || []).length}}`;
          await syncData();
        }}
      }} catch (err) {{
        outEl.textContent = 'Network error: ' + err.message;
      }} finally {{
        sendBtn.disabled = false;
      }}
    }}
  </script>

  <!-- Blast Email Modal -->
  <div id="blastModal" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 backdrop-blur-[1px] p-4">
    <div class="bg-white border border-slate-200 rounded-lg shadow-xl w-full max-w-lg overflow-hidden">
      <div class="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between">
        <div>
          <h3 class="text-sm font-semibold text-slate-900">Blast Email Outreach (Gocean Export)</h3>
          <p class="text-[11px] text-slate-500">Sender: goceanexport@gmail.com (Gmail SMTP SSL)</p>
        </div>
        <button onclick="closeBlastModal()" class="text-slate-400 hover:text-slate-700 text-xs font-medium px-2 py-1">Close</button>
      </div>
      <div class="p-5 space-y-3.5 text-xs">
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-[11px] font-medium text-slate-600 mb-1">Nama PIC</label>
            <input id="blastSenderName" type="text" value="Dimitri Ahmad" class="w-full border border-slate-200 rounded px-2.5 py-1.5 text-slate-900 focus:outline-none focus:border-slate-400">
          </div>
          <div>
            <label class="block text-[11px] font-medium text-slate-600 mb-1">Jabatan</label>
            <input id="blastSenderTitle" type="text" value="Export Director" class="w-full border border-slate-200 rounded px-2.5 py-1.5 text-slate-900 focus:outline-none focus:border-slate-400">
          </div>
        </div>
        <div>
          <label class="block text-[11px] font-medium text-slate-600 mb-1">Google App Password (goceanexport@gmail.com)</label>
          <input id="blastAppPassword" type="password" placeholder="xxxx xxxx xxxx xxxx" class="w-full border border-slate-200 rounded px-2.5 py-1.5 text-slate-900 focus:outline-none focus:border-slate-400">
        </div>
        <div class="grid grid-cols-2 gap-3 items-center">
          <div>
            <label class="block text-[11px] font-medium text-slate-600 mb-1">Batch Limit</label>
            <select id="blastLimit" class="w-full border border-slate-200 rounded px-2.5 py-1.5 text-slate-900 bg-white">
              <option value="5">5 buyers</option>
              <option value="10" selected>10 buyers</option>
              <option value="20">20 buyers (All Ready)</option>
              <option value="54">54 buyers</option>
            </select>
          </div>
          <label class="flex items-center space-x-2 pt-4 cursor-pointer">
            <input id="blastIncludePattern" type="checkbox" class="rounded border-slate-300 text-slate-900">
            <span class="text-slate-700">Ikutkan 65% Pattern</span>
          </label>
        </div>
        <pre id="blastOutput" class="hidden bg-slate-50 border border-slate-200 rounded p-3 text-[11px] text-slate-700 max-h-40 overflow-y-auto whitespace-pre-wrap"></pre>
      </div>
      <div class="px-5 py-3 bg-slate-50 border-t border-slate-200 flex items-center justify-end space-x-2">
        <button onclick="triggerBlast(true)" class="px-3 py-1.5 rounded text-xs font-medium text-slate-700 bg-white border border-slate-200 hover:bg-slate-100">Preview (Dry Run)</button>
        <button id="btnSendBlast" onclick="triggerBlast(false)" class="px-3.5 py-1.5 rounded text-xs font-medium text-white bg-slate-900 hover:bg-slate-800">Send Blast Now</button>
      </div>
    </div>
  </div>
</body>
</html>'''

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"[OK] Generated Light-Theme Anti-Slop Dashboard: {OUTPUT_HTML} ({len(html_content):,} bytes)")


if __name__ == "__main__":
    generate()
