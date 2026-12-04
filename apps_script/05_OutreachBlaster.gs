/**
 * 05_OutreachBlaster.gs
 * Generator draft email dinamis dari Control Panel & Cold Outreach Blaster via GmailApp.
 */

function generateDraftColumns() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEETS.BUYERS);
  if (!sheet) return;

  const cfg = getControlConfig_();
  const hasAtt = Boolean(extractDriveFileId_(cfg.comproUrl) || extractDriveFileId_(cfg.catalogUrl));
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) {
    SpreadsheetApp.getUi().alert('Tab Buyers masih kosong.');
    return;
  }

  const data = sheet.getRange(2, 1, lastRow - 1, 18).getValues();
  const drafts = [];

  for (let i = 0; i < data.length; i++) {
    const company = String(data[i][BUYER_COLS.COMPANY_NAME - 1] || '').trim();
    if (!company) {
      drafts.push(['', '']);
      continue;
    }
    const mail = buildTemplateEmail_({
      companyName: company,
      region: String(data[i][BUYER_COLS.REGION - 1] || cfg.targetRegions).trim(),
      commodities: String(data[i][BUYER_COLS.COMMODITIES - 1] || cfg.targetCommodities).trim(),
      existingSuppliers: String(data[i][BUYER_COLS.EXISTING_SUPPLIERS - 1] || 'Indonesian exporters').trim()
    }, cfg, hasAtt);
    drafts.push([mail.subject, mail.body]);
  }

  sheet.getRange(2, BUYER_COLS.EMAIL_SUBJECT, drafts.length, 2).setValues(drafts);
  logEvent_('INFO', 'Outreach', 'Draft email di-generate untuk ' + drafts.length + ' buyer.', '');
  SpreadsheetApp.getUi().alert('Draft Email Subject & Body berhasil di-generate untuk ' + drafts.length + ' baris.');
}

function sendTestEmail() {
  const ui = SpreadsheetApp.getUi();
  const cfg = getControlConfig_();

  const defaultEmail = cfg.replyToEmail || Session.getActiveUser().getEmail();
  const prompt = ui.prompt(
    'Send Test Email',
    'Masukkan alamat email tujuan tes (default: ' + defaultEmail + '):',
    ui.ButtonSet.OK_CANCEL
  );
  if (prompt.getSelectedButton() !== ui.Button.OK) return;

  const targetEmail = (prompt.getResponseText() || defaultEmail).trim();
  if (!targetEmail) return;

  let attachments = [];
  try {
    attachments = getDriveAttachments_(cfg);
  } catch (err) {
    ui.alert('Gagal mengambil lampiran PDF dari Drive: ' + err.message);
    return;
  }

  const mail = buildTemplateEmail_({
    companyName: 'Sample Buyer Corp.',
    region: cfg.targetRegions,
    commodities: cfg.targetCommodities,
    existingSuppliers: 'Leading Regional Exporters'
  }, cfg, attachments.length > 0);

  const mailOpts = {
    name: (cfg.senderName ? cfg.senderName + ' - ' : '') + cfg.companyName,
    replyTo: cfg.replyToEmail || undefined
  };
  if (attachments.length > 0) {
    mailOpts.attachments = attachments;
  }

  GmailApp.sendEmail(targetEmail, '[TEST] ' + mail.subject, mail.body, mailOpts);
  logEvent_('INFO', 'Outreach', 'Test email terkirim ke ' + targetEmail, 'Attachments: ' + attachments.length);
  ui.alert('Test email terkirim ke ' + targetEmail + ' (Lampiran PDF: ' + attachments.length + ' file).');
}

function previewBlast() {
  runBlast_(true);
}

function sendBlastNow() {
  const ui = SpreadsheetApp.getUi();
  const resp = ui.alert(
    'Konfirmasi Blast Email',
    'Kirim email penawaran ke semua baris berstatus "Ready to Blast" sekarang?',
    ui.ButtonSet.YES_NO
  );
  if (resp === ui.Button.YES) {
    runBlast_(false);
  }
}

function autoBlastTrigger() {
  const cfg = getControlConfig_();
  if (!cfg.autoBlastEnabled) return;
  runBlast_(false);
}

function checkQuota() {
  const quota = MailApp.getRemainingDailyQuota();
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ctrl = ss.getSheetByName(SHEETS.CONTROL);
  if (ctrl) {
    ctrl.getRange('B16').setValue(quota);
  }
  SpreadsheetApp.getUi().alert('Sisa Kuota Gmail Hari Ini: ' + quota + ' email');
}

function setupDailyBlastTrigger() {
  deleteTriggerByHandler_('autoBlastTrigger');
  ScriptApp.newTrigger('autoBlastTrigger')
    .timeBased()
    .everyDays(1)
    .atHour(9)
    .create();
  logEvent_('INFO', 'Outreach', 'Daily auto-blast trigger diaktifkan (09:00 WIB).', '');
  SpreadsheetApp.getUi().alert('Daily Auto-Blast aktif setiap hari pukul 09:00.');
}

function runBlast_(dryRun) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEETS.BUYERS);
  if (!sheet) return;

  const cfg = getControlConfig_();
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return;

  const quota = MailApp.getRemainingDailyQuota();
  const maxSend = Math.min(cfg.dailyBlastLimit, quota);

  let attachments = [];
  if (!dryRun) {
    attachments = getDriveAttachments_(cfg);
  }
  const hasAtt = attachments.length > 0 || Boolean(extractDriveFileId_(cfg.comproUrl) || extractDriveFileId_(cfg.catalogUrl));

  const data = sheet.getRange(2, 1, lastRow - 1, 22).getValues();
  let sentCount = 0;
  let eligibleCount = 0;

  for (let i = 0; i < data.length; i++) {
    const email = String(data[i][BUYER_COLS.EMAIL - 1] || '').trim();
    let confVal = Number(data[i][BUYER_COLS.CONFIDENCE - 1]) || 0;
    if (confVal > 0 && confVal <= 1) confVal = Math.round(confVal * 100);

    const mxActive = String(data[i][BUYER_COLS.MX_ACTIVE - 1] || '').trim().toLowerCase();
    const status = String(data[i][BUYER_COLS.OUTREACH_STATUS - 1] || '').trim();

    if (!email || confVal < cfg.minConfidence || mxActive !== 'yes' || status !== 'Ready to Blast') {
      continue;
    }

    eligibleCount++;
    if (sentCount >= maxSend) break;

    const existingSubj = String(data[i][BUYER_COLS.EMAIL_SUBJECT - 1] || '').trim();
    const existingBody = String(data[i][BUYER_COLS.EMAIL_BODY - 1] || '').trim();
    const generated = buildTemplateEmail_({
      companyName: String(data[i][BUYER_COLS.COMPANY_NAME - 1] || '').trim(),
      region: String(data[i][BUYER_COLS.REGION - 1] || cfg.targetRegions).trim(),
      commodities: String(data[i][BUYER_COLS.COMMODITIES - 1] || cfg.targetCommodities).trim(),
      existingSuppliers: String(data[i][BUYER_COLS.EXISTING_SUPPLIERS - 1] || '').trim()
    }, cfg, hasAtt);

    const subject = existingSubj || generated.subject;
    const body = existingBody || generated.body;

    if (!dryRun) {
      try {
        const opts = {
          name: (cfg.senderName ? cfg.senderName + ' - ' : '') + cfg.companyName,
          replyTo: cfg.replyToEmail || undefined
        };
        if (attachments.length > 0) opts.attachments = attachments;

        GmailApp.sendEmail(email, subject, body, opts);
        const nowStr = Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Jakarta', 'yyyy-MM-dd HH:mm:ss');
        sheet.getRange(i + 2, BUYER_COLS.OUTREACH_STATUS).setValue('Sent');
        sheet.getRange(i + 2, BUYER_COLS.EMAIL_SUBJECT, 1, 3).setValues([[subject, body, nowStr]]);
        sentCount++;
        Utilities.sleep(1500);
      } catch (err) {
        sheet.getRange(i + 2, BUYER_COLS.NOTES).setValue('Send error: ' + err.message);
        logEvent_('ERROR', 'Outreach', 'Gagal kirim ke ' + email, err.message);
      }
    } else {
      sentCount++;
    }
  }

  const msg = dryRun
    ? ('[DRY RUN] Buyer Ready to Blast: ' + eligibleCount + ', siap dikirim sesuai limit: ' + sentCount + ' (Sisa kuota: ' + quota + ').')
    : ('Blast selesai: ' + sentCount + ' email terkirim.');
  logEvent_('INFO', 'Outreach', msg, '');

  try {
    SpreadsheetApp.getUi().alert(msg);
  } catch (e) {
    // Abaikan jika dipanggil dari time-based trigger
  }
}

function buildTemplateEmail_(buyer, cfg, hasAttachment) {
  const attNote = hasAttachment
    ? 'We have attached our Company Profile and Product Catalog for your reference.'
    : 'Upon your interest, we will gladly share our Company Profile and Product Catalog.';

  const vars = {
    '{{company_name}}': buyer.companyName || 'Purchasing Team',
    '{{region}}': buyer.region || cfg.targetRegions,
    '{{commodities}}': buyer.commodities || cfg.targetCommodities,
    '{{existing_suppliers}}': buyer.existingSuppliers || 'regional suppliers',
    '{{sender_company}}': cfg.companyName,
    '{{company_tagline}}': cfg.companyTagline,
    '{{target_commodities}}': cfg.targetCommodities,
    '{{sender_name}}': cfg.senderName || cfg.companyName,
    '{{sender_title}}': cfg.senderTitle,
    '{{attachment_note}}': attNote
  };

  let subject = cfg.subjectTemplate;
  let body = cfg.bodyTemplate;
  const keys = Object.keys(vars);
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i];
    subject = subject.split(k).join(vars[k]);
    body = body.split(k).join(vars[k]);
  }

  return { subject: subject, body: body };
}

function getDriveAttachments_(cfg) {
  const files = [];
  const ids = [extractDriveFileId_(cfg.comproUrl), extractDriveFileId_(cfg.catalogUrl)];
  for (let i = 0; i < ids.length; i++) {
    if (!ids[i]) continue;
    const file = DriveApp.getFileById(ids[i]);
    files.push(file.getAs(MimeType.PDF));
  }
  return files;
}
