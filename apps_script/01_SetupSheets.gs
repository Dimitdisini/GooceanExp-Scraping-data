/**
 * 01_SetupSheets.gs
 * Generator & formatter rapi 5 tab template Spreadsheet (header, dropdown, conditional formatting, clip layout).
 */

function setupTemplateSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ui = SpreadsheetApp.getUi();

  setupControlPanelSheet_(ss);
  setupScrapeTargetsSheet_(ss);
  setupBuyersSheet_(ss);
  setupBlacklistSheet_(ss);
  setupLogsSheet_(ss);

  logEvent_('INFO', 'Setup', 'Template 5 tab berhasil diinisialisasi dan dirapikan.', '');
  ui.alert('Setup selesai. 5 tab siap digunakan dengan layout rapi, format persentase, dan status color-coding.');
}

function getOrCreateSheet_(ss, name) {
  let sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
  }
  return sheet;
}

function styleHeaderRow_(sheet, numCols) {
  const range = sheet.getRange(1, 1, 1, numCols);
  range.setBackground('#0F172A')
    .setFontColor('#F8FAFC')
    .setFontWeight('bold')
    .setFontSize(10)
    .setHorizontalAlignment('left')
    .setVerticalAlignment('middle');
  sheet.setRowHeight(1, 34);
  sheet.setFrozenRows(1);
  sheet.setHiddenGridlines(false);
}

function setupControlPanelSheet_(ss) {
  const sheet = getOrCreateSheet_(ss, SHEETS.CONTROL);
  if (sheet.getLastRow() > 0) return;

  const rows = [
    ['Parameter', 'Value'],
    ['Company Name', '[ISI NAMA PERUSAHAAN]'],
    ['Company Tagline / Value Prop', '[ISI DESKRIPSI SINGKAT PERUSAHAAN]'],
    ['Target Commodities / Products', '[ISI PRODUK / HS CODE]'],
    ['Target Regions', 'US, Europe, Asia'],
    ['Sender Name', '[ISI NAMA PENGIRIM]'],
    ['Sender Title', 'Director'],
    ['Reply-To Email', Session.getActiveUser().getEmail() || ''],
    ['Company Profile PDF (Drive URL)', ''],
    ['Product Catalog PDF (Drive URL)', ''],
    ['Daily Blast Limit', 30],
    ['Min Confidence Score (%)', 80],
    ['Priority Email Roles', DEFAULT_PRIORITY_ROLES.join(', ')],
    ['Auto Blast Enabled', false],
    ['Auto Scrape/Enrich Resume', true],
    ['Remaining Gmail Quota (Auto)', ''],
    ['Email Subject Template', 'Supply Inquiry: {{commodities}} from {{sender_company}}'],
    ['Email Body Template', getDefaultEmailBodyTemplate_()],
    ['Claude API Key (Optional)', ''],
    ['Claude Model', 'claude-3-5-haiku-latest']
  ];

  sheet.getRange(1, 1, rows.length, 2).setValues(rows);
  styleHeaderRow_(sheet, 2);

  sheet.getRange('A2:A20').setBackground('#F8FAFC').setFontWeight('bold').setVerticalAlignment('middle');
  sheet.getRange('B2:B20').setVerticalAlignment('middle').setWrapStrategy(SpreadsheetApp.WrapStrategy.WRAP);
  sheet.getRange('A1:B20').setBorder(true, true, true, true, true, true, '#CBD5E1', SpreadsheetApp.BorderStyle.SOLID);

  sheet.getRange('B14:B15').insertCheckboxes();
  sheet.setColumnWidth(1, 260);
  sheet.setColumnWidth(2, 540);
  sheet.setRowHeight(18, 190);
}

function setupScrapeTargetsSheet_(ss) {
  const sheet = getOrCreateSheet_(ss, SHEETS.TARGETS);
  if (sheet.getLastRow() > 0) return;

  const headers = [
    'Target ID',
    'Adapter Type',
    'Target Slug / URL',
    'Target Label (Supplier / Source)',
    'Default Commodities',
    'Default Region',
    'Status',
    'Buyers Found',
    'Last Run At',
    'Notes / Error'
  ];

  const sampleRows = [
    ['TGT-001', 'IMPORTYETI', 'contoh-slug-eksportir', 'PT Contoh Eksportir Kompetitor', '[ISI KOMODITAS]', 'US', 'PENDING', 0, '', 'Ganti slug ImportYeti lalu jalankan Run Scrape Queue'],
    ['TGT-002', 'DIRECT_URL', 'https://example.com', 'Contoh Website / Direktori Buyer', '[ISI KOMODITAS]', 'Global', 'PAUSED', 0, '', 'Ubah Status ke PENDING untuk menjalankan adapter DIRECT_URL']
  ];

  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  sheet.getRange(2, 1, sampleRows.length, headers.length).setValues(sampleRows);
  styleHeaderRow_(sheet, headers.length);

  const adapterRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['IMPORTYETI', 'DIRECT_URL'], true)
    .build();
  sheet.getRange('B2:B500').setDataValidation(adapterRule);

  const statusRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['PENDING', 'RUNNING', 'DONE', 'PAUSED', 'ERROR', 'BLOCKED_USE_CLI_FALLBACK'], true)
    .build();
  sheet.getRange('G2:G500').setDataValidation(statusRule);

  const statusRange = sheet.getRange('G2:G500');
  sheet.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('DONE').setBackground('#DCFCE7').setFontColor('#166534').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('PENDING').setBackground('#FEF3C7').setFontColor('#92400E').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('RUNNING').setBackground('#DBEAFE').setFontColor('#1E40AF').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('ERROR').setBackground('#FEE2E2').setFontColor('#991B1B').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('BLOCKED_USE_CLI_FALLBACK').setBackground('#FEE2E2').setFontColor('#991B1B').setRanges([statusRange]).build()
  ]);

  sheet.getRange('A2:J500').setWrapStrategy(SpreadsheetApp.WrapStrategy.CLIP).setVerticalAlignment('middle');
  sheet.getRange('A2:A500').setHorizontalAlignment('center');
  sheet.getRange('B2:B500').setHorizontalAlignment('center');
  sheet.getRange('G2:H500').setHorizontalAlignment('center');

  const widths = [90, 120, 230, 230, 180, 110, 175, 100, 150, 280];
  for (let i = 0; i < widths.length; i++) sheet.setColumnWidth(i + 1, widths[i]);
}

function setupBuyersSheet_(ss) {
  const sheet = getOrCreateSheet_(ss, SHEETS.BUYERS);
  if (sheet.getLastRow() > 0) return;

  const headers = [
    'Buyer ID',
    'Company Name',
    'Outreach Status',
    'Confidence Score',
    'Primary Contact Email',
    'PIC / Role Detected',
    'Alternate Emails',
    'MX Active',
    'MX Provider',
    'Website',
    'Corporate Phone',
    'Region',
    '12M Shipments (FCL)',
    'Total Shipments',
    'Existing Suppliers',
    'Target Commodities',
    'Product Sample',
    'Source Adapter',
    'Enrich Status',
    'Email Subject',
    'Email Body',
    'Last Sent At',
    'Notes'
  ];

  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  styleHeaderRow_(sheet, headers.length);
  sheet.setFrozenColumns(2);

  const outreachRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['Ready to Blast', 'Review Email', 'Sent', 'Replied', 'Bounced', 'Do Not Contact', 'No MX'], true)
    .build();
  sheet.getRange('C2:C2000').setDataValidation(outreachRule);

  const enrichRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['PENDING', 'ENRICHED', 'NO_DOMAIN', 'NO_MX', 'ERROR'], true)
    .build();
  sheet.getRange('S2:S2000').setDataValidation(enrichRule);

  // Format angka & clip agar tabel tetap rapi
  sheet.getRange('A2:W2000').setWrapStrategy(SpreadsheetApp.WrapStrategy.CLIP).setVerticalAlignment('middle');
  sheet.getRange('D2:D2000').setNumberFormat('0%').setHorizontalAlignment('center');
  sheet.getRange('A2:A2000').setHorizontalAlignment('center');
  sheet.getRange('C2:C2000').setHorizontalAlignment('center');
  sheet.getRange('H2:H2000').setHorizontalAlignment('center');
  sheet.getRange('L2:L2000').setHorizontalAlignment('center');
  sheet.getRange('M2:N2000').setNumberFormat('#,##0').setHorizontalAlignment('right');
  sheet.getRange('R2:S2000').setHorizontalAlignment('center');

  // Conditional Formatting untuk Outreach Status & Confidence Score
  const statusRange = sheet.getRange('C2:C2000');
  const confRange = sheet.getRange('D2:D2000');
  sheet.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Ready to Blast').setBackground('#DCFCE7').setFontColor('#166534').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Review Email').setBackground('#FEF3C7').setFontColor('#92400E').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Sent').setBackground('#DBEAFE').setFontColor('#1E40AF').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Replied').setBackground('#CCFBF1').setFontColor('#115E59').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Bounced').setBackground('#FEE2E2').setFontColor('#991B1B').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('No MX').setBackground('#FEE2E2').setFontColor('#991B1B').setRanges([statusRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(0.85).setBackground('#DCFCE7').setFontColor('#166534').setRanges([confRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberBetween(0.70, 0.849).setBackground('#E0F2FE').setFontColor('#075985').setRanges([confRange]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(0.70).setBackground('#FEF3C7').setFontColor('#92400E').setRanges([confRange]).build()
  ]);

  const widths = [
    90,  // A: Buyer ID
    210, // B: Company Name
    140, // C: Outreach Status
    115, // D: Confidence Score
    220, // E: Primary Contact Email
    175, // F: PIC / Role Detected
    220, // G: Alternate Emails
    85,  // H: MX Active
    135, // I: MX Provider
    185, // J: Website
    135, // K: Corporate Phone
    100, // L: Region
    120, // M: 12M Shipments
    110, // N: Total Shipments
    200, // O: Existing Suppliers
    200, // P: Target Commodities
    200, // Q: Product Sample
    115, // R: Source Adapter
    115, // S: Enrich Status
    240, // T: Email Subject
    280, // U: Email Body
    145, // V: Last Sent At
    200  // W: Notes
  ];
  for (let i = 0; i < widths.length; i++) sheet.setColumnWidth(i + 1, widths[i]);
}

function setupBlacklistSheet_(ss) {
  const sheet = getOrCreateSheet_(ss, SHEETS.BLACKLIST);
  if (sheet.getLastRow() > 0) return;

  const headers = ['Keyword (Case-Insensitive)', 'Active', 'Category'];
  const defaults = [
    ['bank of america', true, 'Bank'],
    ['wells fargo', true, 'Bank'],
    ['jpmorgan', true, 'Bank'],
    ['citibank', true, 'Bank'],
    ['hsbc', true, 'Bank'],
    ['maersk', true, 'Shipping Line'],
    ['msc', true, 'Shipping Line'],
    ['hapag-lloyd', true, 'Shipping Line'],
    ['cma cgm', true, 'Shipping Line'],
    ['cosco', true, 'Shipping Line'],
    ['evergreen', true, 'Shipping Line'],
    ['kuehne + nagel', true, 'Forwarder'],
    ['dhl', true, 'Forwarder'],
    ['expeditors', true, 'Forwarder'],
    ['ch robinson', true, 'Forwarder'],
    ['schenker', true, 'Forwarder'],
    ['freight', true, 'Logistics'],
    ['logistics', true, 'Logistics'],
    ['forwarding', true, 'Logistics'],
    ['customs broker', true, 'Logistics'],
    ['to order', true, 'Non-Buyer'],
    ['missing in source', true, 'Non-Buyer']
  ];

  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  sheet.getRange(2, 1, defaults.length, headers.length).setValues(defaults);
  styleHeaderRow_(sheet, headers.length);
  sheet.getRange(2, 2, defaults.length, 1).insertCheckboxes();
  sheet.getRange('A2:C500').setVerticalAlignment('middle');
  sheet.setColumnWidth(1, 240);
  sheet.setColumnWidth(2, 80);
  sheet.setColumnWidth(3, 140);
}

function setupLogsSheet_(ss) {
  const sheet = getOrCreateSheet_(ss, SHEETS.LOGS);
  if (sheet.getLastRow() > 0) return;

  const headers = ['Timestamp', 'Level', 'Module', 'Message', 'Detail'];
  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  styleHeaderRow_(sheet, headers.length);
  sheet.getRange('A2:E1000').setWrapStrategy(SpreadsheetApp.WrapStrategy.CLIP).setVerticalAlignment('middle');
  sheet.setColumnWidth(1, 150);
  sheet.setColumnWidth(2, 80);
  sheet.setColumnWidth(3, 130);
  sheet.setColumnWidth(4, 340);
  sheet.setColumnWidth(5, 340);
}
