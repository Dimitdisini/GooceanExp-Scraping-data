/**
 * 00_Config.gs
 * Konfigurasi global, pembacaan Control Panel, Blacklist Rules, dan Audit Logger.
 */

const SHEETS = {
  CONTROL: 'Control Panel',
  TARGETS: 'Scrape Targets',
  BUYERS: 'Buyers',
  BLACKLIST: 'Blacklist Rules',
  LOGS: 'Logs'
};

const RUNTIME_LIMITS = {
  MAX_EXECUTION_MS: 270000, // 4.5 menit (aman di bawah hard limit 6 menit Apps Script)
  SCRAPE_BATCH_SIZE: 8,
  ENRICH_BATCH_SIZE: 12
};

const BUYER_COLS = {
  ID: 1,                  // A
  COMPANY_NAME: 2,        // B
  OUTREACH_STATUS: 3,     // C
  CONFIDENCE: 4,          // D
  EMAIL: 5,               // E
  PIC_ROLE: 6,            // F
  ALT_EMAILS: 7,          // G
  MX_ACTIVE: 8,           // H
  MX_PROVIDER: 9,         // I
  WEBSITE: 10,            // J
  PHONE: 11,              // K
  REGION: 12,             // L
  SHIPMENTS_12M: 13,      // M
  SHIPMENTS_TOTAL: 14,    // N
  EXISTING_SUPPLIERS: 15, // O
  COMMODITIES: 16,        // P
  PRODUCT_SAMPLE: 17,     // Q
  SOURCE_ADAPTER: 18,     // R
  ENRICH_STATUS: 19,      // S
  EMAIL_SUBJECT: 20,      // T
  EMAIL_BODY: 21,         // U
  LAST_SENT_AT: 22,       // V
  NOTES: 23               // W
};

const DEFAULT_PRIORITY_ROLES = [
  'purchasing', 'procurement', 'sourcing', 'buyer', 'import',
  'supply', 'marketing', 'manager', 'director', 'commercial',
  'sales', 'trade', 'export', 'operations', 'category'
];

function getControlConfig_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ctrl = ss.getSheetByName(SHEETS.CONTROL);
  if (!ctrl) {
    throw new Error('Tab "Control Panel" belum tersedia. Jalankan menu Setup Template Sheets terlebih dahulu.');
  }

  const values = ctrl.getRange('A1:B30').getValues();
  const map = {};
  for (let i = 0; i < values.length; i++) {
    const key = String(values[i][0] || '').trim();
    if (key) {
      map[key] = values[i][1];
    }
  }

  const rawRoles = String(map['Priority Email Roles'] || '').trim();
  const priorityRoles = rawRoles
    ? rawRoles.split(',').map(function (r) { return r.trim().toLowerCase(); }).filter(Boolean)
    : DEFAULT_PRIORITY_ROLES;

  // Support input persentase (0.8 atau 80)
  let minConf = Number(map['Min Confidence Score (%)']);
  if (!minConf) minConf = Number(map['Min Confidence Score']) || 80;
  if (minConf > 0 && minConf <= 1) minConf = Math.round(minConf * 100);

  return {
    companyName: String(map['Company Name'] || 'PT Contoh Perusahaan').trim(),
    companyTagline: String(map['Company Tagline / Value Prop'] || 'Indonesian Supplier & Exporter').trim(),
    targetCommodities: String(map['Target Commodities / Products'] || '[ISI PRODUK/KOMODITAS]').trim(),
    targetRegions: String(map['Target Regions'] || 'Global').trim(),
    senderName: String(map['Sender Name'] || '').trim(),
    senderTitle: String(map['Sender Title'] || 'Director').trim(),
    replyToEmail: String(map['Reply-To Email'] || Session.getActiveUser().getEmail() || '').trim(),
    comproUrl: String(map['Company Profile PDF (Drive URL)'] || '').trim(),
    catalogUrl: String(map['Product Catalog PDF (Drive URL)'] || '').trim(),
    dailyBlastLimit: Number(map['Daily Blast Limit']) || 30,
    minConfidence: minConf,
    priorityRoles: priorityRoles,
    autoBlastEnabled: String(map['Auto Blast Enabled']).toUpperCase() === 'TRUE',
    autoScrapeResume: String(map['Auto Scrape/Enrich Resume']).toUpperCase() === 'TRUE',
    subjectTemplate: String(map['Email Subject Template'] || 'Supply Inquiry: {{commodities}} from {{sender_company}}').trim(),
    bodyTemplate: String(map['Email Body Template'] || getDefaultEmailBodyTemplate_()).trim(),
    claudeApiKey: String(map['Claude API Key (Optional)'] || '').trim(),
    claudeModel: String(map['Claude Model'] || 'claude-3-5-haiku-latest').trim()
  };
}

function getDefaultEmailBodyTemplate_() {
  return [
    'Dear Purchasing Team at {{company_name}},',
    '',
    'We noticed your active procurement in {{region}} for {{commodities}} (including shipments from {{existing_suppliers}}).',
    '',
    'We are {{sender_company}} ({{company_tagline}}), supplying {{target_commodities}} with export-grade quality control and competitive FOB/CIF terms.',
    '',
    '{{attachment_note}}',
    '',
    'Would you be open to reviewing our latest specification sheet and price indication for your upcoming orders?',
    '',
    'Best regards,',
    '{{sender_name}}',
    '{{sender_title}}',
    '{{sender_company}}'
  ].join('\n');
}

function getBlacklistKeywords_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEETS.BLACKLIST);
  if (!sheet || sheet.getLastRow() < 2) return [];

  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, 2).getValues();
  const keywords = [];
  for (let i = 0; i < rows.length; i++) {
    const kw = String(rows[i][0] || '').trim().toLowerCase();
    const active = String(rows[i][1] || 'TRUE').toUpperCase() !== 'FALSE';
    if (kw && active) {
      keywords.push(kw);
    }
  }
  return keywords;
}

function isBlacklistedBuyer_(companyName, blacklist) {
  if (!companyName || String(companyName).trim().length < 3) return true;
  const clean = String(companyName).toLowerCase().trim();
  for (let i = 0; i < blacklist.length; i++) {
    if (clean.indexOf(blacklist[i]) !== -1) {
      return true;
    }
  }
  return false;
}

function normalizeCompanyKey_(name) {
  return String(name || '')
    .toLowerCase()
    .replace(/\b(inc|llc|ltd|corp|co|gmbh|sa|sl|spa|pte|pt|cv|tbk)\b\.?/g, '')
    .replace(/[^a-z0-9]/g, '')
    .trim();
}

function logEvent_(level, moduleName, message, detail) {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const logSheet = ss.getSheetByName(SHEETS.LOGS);
    if (!logSheet) return;
    const ts = Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Jakarta', 'yyyy-MM-dd HH:mm:ss');
    logSheet.appendRow([ts, level, moduleName, message, detail ? String(detail).slice(0, 500) : '']);
  } catch (e) {
    Logger.log('[LOG ERROR] ' + e.message);
  }
}

function extractDriveFileId_(url) {
  if (!url) return '';
  const match = String(url).match(/[-\w]{25,}/);
  return match ? match[0] : '';
}
