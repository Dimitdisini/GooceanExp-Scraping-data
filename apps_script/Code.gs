/**
 * Gocean Export (PT. Empat Berkah Milionere)
 * Google Sheets Apps Script: Control Panel + Automated Cold Outreach Blaster
 *
 * Cara pasang:
 * 1. Buka Spreadsheet -> Extensions -> Apps Script
 * 2. Paste seluruh kode ini ke Code.gs lalu Save
 * 3. Refresh Spreadsheet -> muncul menu "Gocean Outreach" di toolbar atas
 * 4. Pastikan script dijalankan dari akun goceanexport@gmail.com
 */

const SHEET_BUYERS = 'US Seafood Buyers';
const SHEET_CONTROL = 'Control Panel';

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Gocean Outreach')
    .addItem('Generate / Refresh Email Drafts (Col T & U)', 'generateDraftColumns')
    .addItem('Send Test Email (To Myself)', 'sendTestEmail')
    .addItem('Preview Blast (Dry Run)', 'previewBlast')
    .addItem('Send Blast Now', 'sendBlastNow')
    .addSeparator()
    .addItem('Check Remaining Gmail Quota', 'checkQuota')
    .addItem('Enable Daily Auto-Trigger (09:00)', 'setupDailyTrigger')
    .addToUi();
}

function generateDraftColumns() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEET_BUYERS);
  const ctrl = ss.getSheetByName(SHEET_CONTROL);
  if (!sheet || !ctrl) return;

  const cfg = getConfig_(ctrl);
  const hasAtt = Boolean(extractDriveFileId_(cfg.comproUrl) || extractDriveFileId_(cfg.catalogUrl));
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return;

  sheet.getRange(1, 20).setValue('Email Subject');
  sheet.getRange(1, 21).setValue('Email Body');

  const data = sheet.getRange(2, 1, lastRow - 1, 17).getValues();
  const drafts = [];
  for (let i = 0; i < data.length; i++) {
    const company = String(data[i][1] || '').trim();
    const region = String(data[i][3] || '').trim();
    const suppliers = String(data[i][13] || '').trim();
    const commodities = String(data[i][14] || '').trim();
    if (!company) {
      drafts.push(['', '']);
      continue;
    }
    const mail = buildGoceanEmail_(company, region, commodities, suppliers, cfg, hasAtt);
    drafts.push([mail.subject, mail.body]);
  }
  sheet.getRange(2, 20, drafts.length, 2).setValues(drafts);
  SpreadsheetApp.getUi().alert('Draft Email Subject & Body berhasil di-generate untuk ' + drafts.length + ' buyer di kolom T & U.');
}

function sendTestEmail() {
  const ui = SpreadsheetApp.getUi();
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ctrl = ss.getSheetByName(SHEET_CONTROL);
  if (!ctrl) return;

  const defaultEmail = Session.getActiveUser().getEmail() || 'dimitriahmad000@gmail.com';
  const prompt = ui.prompt(
    'Send Test Email',
    'Masukkan alamat email tujuan tes (default: ' + defaultEmail + '):',
    ui.ButtonSet.OK_CANCEL
  );
  if (prompt.getSelectedButton() !== ui.Button.OK) return;

  const targetEmail = (prompt.getResponseText() || defaultEmail).trim();
  if (!targetEmail) return;

  const cfg = getConfig_(ctrl);
  let attachments = [];
  try {
    attachments = getComproAttachments_(cfg);
  } catch (attErr) {
    ui.alert('Gagal mengambil lampiran PDF dari Drive: ' + attErr.message);
    return;
  }

  const mail = buildGoceanEmail_(
    'Sample Seafood Buyer Co.',
    'Europe / US',
    'Canned Tuna, Yellowfin Tuna Loin, Marine Tilapia & Vannamei Shrimp',
    'PT Bumi Menara Internusa (BMI)',
    cfg,
    attachments.length > 0
  );

  const mailOpts = {
    name: cfg.senderName + ' - Gocean Export',
    replyTo: 'goceanexport@gmail.com'
  };
  if (attachments.length > 0) {
    mailOpts.attachments = attachments;
  }

  GmailApp.sendEmail(targetEmail, '[TEST] ' + mail.subject, mail.body, mailOpts);
  ui.alert('Test email terkirim ke ' + targetEmail + ' (Lampiran PDF: ' + attachments.length + ' file).');
}

function previewBlast() {
  runBlast(true);
}

function sendBlastNow() {
  const ui = SpreadsheetApp.getUi();
  const resp = ui.alert(
    'Konfirmasi Blast Email',
    'Kirim email penawaran Gocean sesuai setting di tab Control Panel sekarang?',
    ui.ButtonSet.YES_NO
  );
  if (resp === ui.Button.YES) {
    runBlast(false);
  }
}

function autoBlastTrigger() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ctrl = ss.getSheetByName(SHEET_CONTROL);
  if (!ctrl) return;
  const enabled = String(ctrl.getRange('B2').getValue()).toUpperCase() === 'TRUE';
  if (!enabled) return;
  runBlast(false);
}

function checkQuota() {
  const quota = MailApp.getRemainingDailyQuota();
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ctrl = ss.getSheetByName(SHEET_CONTROL);
  if (ctrl) {
    ctrl.getRange('B10').setValue(quota);
  }
  SpreadsheetApp.getUi().alert('Sisa Kuota Gmail Hari Ini: ' + quota + ' email');
}

function setupDailyTrigger() {
  const triggers = ScriptApp.getProjectTriggers();
  for (let i = 0; i < triggers.length; i++) {
    if (triggers[i].getHandlerFunction() === 'autoBlastTrigger') {
      ScriptApp.deleteTrigger(triggers[i]);
    }
  }
  ScriptApp.newTrigger('autoBlastTrigger')
    .timeBased()
    .everyDays(1)
    .atHour(9)
    .create();
  SpreadsheetApp.getUi().alert('Trigger harian jam 09:00 aktif. Pastikan "Blast Enabled (Auto Trigger)" = TRUE di Control Panel.');
}

function getConfig_(ctrlSheet) {
  const vals = ctrlSheet.getRange('B2:B15').getValues();
  return {
    autoEnabled: String(vals[0][0]).toUpperCase() === 'TRUE',
    batchLimit: Math.min(Number(vals[1][0]) || 20, 95),
    emailTier: String(vals[2][0] || 'Ready to Blast Only').trim(),
    regionFilter: String(vals[3][0] || 'ALL').trim(),
    delayMs: Number(vals[4][0]) || 5000,
    senderName: String(vals[5][0] || 'Ahmad Sulthon Fadh Hottob').trim(),
    senderTitle: String(vals[6][0] || 'Director').trim(),
    whatsapp: String(vals[7][0] || '+62 821 2345 1174').trim(),
    comproUrl: String(vals[10][0] || '').trim(),
    catalogUrl: String(vals[11][0] || '').trim(),
    testMode: String(vals[12][0]).toUpperCase() === 'TRUE',
    testRecipient: String(vals[13][0] || 'dimitriahmad000@gmail.com').trim()
  };
}

function extractDriveFileId_(urlOrId) {
  const s = String(urlOrId || '').trim();
  if (!s || s === '-') return '';
  const m = s.match(/(?:\/d\/|id=)([a-zA-Z0-9_-]{20,})/);
  if (m) return m[1];
  if (/^[a-zA-Z0-9_-]{20,}$/.test(s)) return s;
  return '';
}

function getComproAttachments_(cfg) {
  const blobs = [];
  const ids = [extractDriveFileId_(cfg.comproUrl), extractDriveFileId_(cfg.catalogUrl)];
  for (let i = 0; i < ids.length; i++) {
    if (ids[i]) {
      blobs.push(DriveApp.getFileById(ids[i]).getBlob());
    }
  }
  return blobs;
}

function buildGoceanEmail_(company, region, commodities, suppliers, cfg, hasAttachments) {
  const commLow = String(commodities || '').toLowerCase();
  const isTunaTilapia = commLow.indexOf('tuna') !== -1 || commLow.indexOf('tilapia') !== -1;

  const subject = isTunaTilapia
    ? 'Direct Indonesian Supply: Tuna (Canned/Pouch/Loin) & Tilapia for ' + company
    : 'Direct Indonesian Frozen Shrimp, Value-Added & Octopus Supply for ' + company;

  const productFocus = isTunaTilapia
    ? '- Canned Tuna & Aluminum Retort Pouch (Skipjack & Yellowfin, up to 100 MT/day)\n' +
      '- Yellowfin Tuna Loin / Steak / Saku / Cube (AAA/AA Sashimi Grade, up to 3,000 MT/year)\n' +
      '- Marine Tilapia Fillet IQF (Skin-On / Skin-Off / Sashimi-treated, 60-130g)\n' +
      '- Raw & Cooked Vannamei Shrimp IQF (HLSO, PDTO, PND, Sushi/Nobashi Ebi) & Value-Added Shrimp'
    : '- Frozen Vannamei Shrimp IQF (HOSO, HLSO, PDTO, PND, Sushi/Nobashi Ebi, up to 25 MT/day)\n' +
      '- Frozen Black Tiger & Wild-Caught Banana Shrimp (whole round & block/IQF)\n' +
      '- Value-Added Shrimp (Tempura Prawn, Ebi Fry, Breaded Butterfly/Coconut, Gyoza, Skewers)\n' +
      '- Frozen Octopus (Whole, Flower, Ball Type, Grade A) & Yellowfin Tuna Loin / Canned Tuna';

  const hasIndSuppliers = suppliers && suppliers.indexOf('Target Buyer') === -1;
  const contextLine = hasIndSuppliers
    ? 'We noticed ' + company + ' actively sources seafood from Indonesian/global packers'
    : 'We are reaching out to ' + company + ' regarding direct export supply from Indonesia';

  const closingLine = hasAttachments
    ? 'Please find attached our Company Profile and Product Catalog. If you are open to reviewing specifications or FOB/CIF pricing for upcoming containers, please reply to this email or reach us on WhatsApp.\n\n'
    : 'We currently supply retail and foodservice buyers across Canada, the UK, EU, Australia, Japan, and ASEAN. If you are open to reviewing specifications or FOB/CIF pricing for upcoming containers, please reply to this email or reach us on WhatsApp and we will send our full Product Catalog and Company Profile.\n\n';

  const body =
    'Dear ' + company + ' Procurement Team,\n\n' +
    contextLine + '. We are Gocean Export (PT. Empat Berkah Milionere), an Indonesian seafood processor ' +
    'and exporter operating facilities in Bitung (North Sulawesi) and Jakarta.\n\n' +
    'Our core export lines (20ft/40ft FCL & Reefer, FOB / CFR / CIF):\n' +
    productFocus + '\n\n' +
    'Certifications & Compliance:\n' +
    'FDA, EU Number, BRC, HACCP, GMP, MSC CoC, HALAL, OU, SEDEX, Fair Trade, GACC, and Taiwan Registration.\n\n' +
    closingLine +
    'Best regards,\n' +
    cfg.senderName + '\n' +
    cfg.senderTitle + ' | PT Empat Berkah Milionere - Gocean Export\n' +
    'Email: goceanexport@gmail.com\n' +
    'WhatsApp: ' + cfg.whatsapp + '\n' +
    'Web: https://goceanexport.com\n';

  return { subject: subject, body: body };
}

function runBlast(isDryRun) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEET_BUYERS);
  const ctrl = ss.getSheetByName(SHEET_CONTROL);
  if (!sheet || !ctrl) {
    throw new Error('Sheet "US Seafood Buyers" atau "Control Panel" tidak ditemukan.');
  }

  const cfg = getConfig_(ctrl);
  const quota = MailApp.getRemainingDailyQuota();
  ctrl.getRange('B10').setValue(quota);

  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return;

  const data = sheet.getRange(2, 1, lastRow - 1, 21).getValues();
  const includePattern = cfg.emailTier.toLowerCase().indexOf('pattern') !== -1;

  let queued = [];
  for (let i = 0; i < data.length; i++) {
    const row = data[i];
    const rowNum = i + 2;
    const company = String(row[1] || '').trim();
    const status = String(row[2] || '').trim();
    const region = String(row[3] || '').trim();
    const email = String(row[7] || '').trim();
    const mxActive = String(row[10] || '').trim().toLowerCase() === 'yes';
    const suppliers = String(row[13] || '').trim();
    const commodities = String(row[14] || '').trim();
    const customSubject = String(row[19] || '').trim();
    const customBody = String(row[20] || '').trim();

    if (!company || !email || !mxActive) continue;
    const isAllowedStatus =
      status === 'Ready to Blast' ||
      (includePattern && status === 'Verify Email (Pattern)');
    if (!isAllowedStatus) continue;

    if (cfg.regionFilter !== 'ALL' && region.toLowerCase().indexOf(cfg.regionFilter.toLowerCase()) === -1) {
      continue;
    }

    queued.push({
      rowNum: rowNum,
      company: company,
      region: region,
      email: email,
      suppliers: suppliers,
      commodities: commodities,
      customSubject: customSubject,
      customBody: customBody
    });
  }

  const maxToSend = isDryRun
    ? queued.length
    : cfg.testMode
      ? Math.min(queued.length, 3, quota)
      : Math.min(queued.length, cfg.batchLimit, quota);
  const targets = queued.slice(0, maxToSend);

  if (isDryRun) {
    const previewLines = targets.slice(0, 10).map(function (t, idx) {
      return (idx + 1) + '. ' + t.company + ' <' + t.email + '> [' + t.region + ']';
    });
    const modeLabel = cfg.testMode ? 'TEST MODE -> ' + cfg.testRecipient : 'LIVE PRODUCTION';
    const msg = 'Mode: ' + modeLabel + '\nTarget cocok: ' + queued.length + ' buyer (Batch Limit: ' + cfg.batchLimit + ', Sisa Kuota: ' + quota + ').\n\n' +
      previewLines.join('\n');
    ctrl.getRange('B11').setValue('Dry Run (' + modeLabel + '): ' + queued.length + ' targets');
    SpreadsheetApp.getUi().alert('Preview Blast (Dry Run)', msg, SpreadsheetApp.getUi().ButtonSet.OK);
    return;
  }

  let attachments = [];
  try {
    attachments = getComproAttachments_(cfg);
  } catch (attErr) {
    SpreadsheetApp.getUi().alert('Gagal mengambil lampiran PDF dari Drive: ' + attErr.message);
    return;
  }

  let sentCount = 0;
  let failCount = 0;
  const tz = ss.getSpreadsheetTimeZone();

  for (let j = 0; j < targets.length; j++) {
    const t = targets[j];
    const generated = buildGoceanEmail_(t.company, t.region, t.commodities, t.suppliers, cfg, attachments.length > 0);
    const mail = {
      subject: t.customSubject || generated.subject,
      body: t.customBody || generated.body
    };
    const actualTo = cfg.testMode ? cfg.testRecipient : t.email;
    const actualSubject = cfg.testMode
      ? '[TEST MODE -> ' + t.email + '] ' + mail.subject
      : mail.subject;

    try {
      const mailOpts = {
        name: cfg.senderName + ' - Gocean Export',
        replyTo: 'goceanexport@gmail.com'
      };
      if (attachments.length > 0) {
        mailOpts.attachments = attachments;
      }
      GmailApp.sendEmail(actualTo, actualSubject, mail.body, mailOpts);
      if (!cfg.testMode) {
        const ts = Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd HH:mm');
        sheet.getRange(t.rowNum, 3).setValue('Blasted');
        sheet.getRange(t.rowNum, 18).setValue(ts);
      }
      sentCount++;
    } catch (err) {
      if (!cfg.testMode) {
        sheet.getRange(t.rowNum, 19).setValue('Error: ' + err.message);
      }
      failCount++;
    }
    if (j < targets.length - 1 && cfg.delayMs > 0) {
      Utilities.sleep(cfg.delayMs);
    }
  }

  const remainingAfter = MailApp.getRemainingDailyQuota();
  ctrl.getRange('B10').setValue(remainingAfter);
  const logPrefix = cfg.testMode ? '[TEST MODE to ' + cfg.testRecipient + '] ' : '';
  ctrl.getRange('B11').setValue(
    logPrefix + 'Sent: ' + sentCount + ', Failed: ' + failCount + ' at ' + Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd HH:mm')
  );
  SpreadsheetApp.getUi().alert(
    (cfg.testMode ? '[TEST MODE] ' : '') + 'Blast Selesai. Terkirim: ' + sentCount + ' | Gagal: ' + failCount + ' | Sisa Kuota: ' + remainingAfter
  );
}
