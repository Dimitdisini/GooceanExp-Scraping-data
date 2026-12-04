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

  const useClaude = Boolean(cfg.claudeApiKey);
  const startTime = Date.now();
  const data = sheet.getRange(2, 1, lastRow - 1, 20).getValues();
  const drafts = [];
  let aiCount = 0;

  for (let i = 0; i < data.length; i++) {
    const company = String(data[i][BUYER_COLS.COMPANY_NAME - 1] || '').trim();
    const existingSubj = String(data[i][BUYER_COLS.EMAIL_SUBJECT - 1] || '').trim();
    const existingBody = String(data[i][BUYER_COLS.EMAIL_BODY - 1] || '').trim();

    if (!company) {
      drafts.push(['', '']);
      continue;
    }

    // Jika draft sudah ada dan pakai mode AI, pertahankan agar hemat kuota & waktu
    if (useClaude && existingSubj && existingBody) {
      drafts.push([existingSubj, existingBody]);
      continue;
    }

    const buyerCtx = {
      companyName: company,
      picRole: String(data[i][BUYER_COLS.PIC_ROLE - 1] || '').trim(),
      region: String(data[i][BUYER_COLS.REGION - 1] || cfg.targetRegions).trim(),
      commodities: String(data[i][BUYER_COLS.COMMODITIES - 1] || cfg.targetCommodities).trim(),
      existingSuppliers: String(data[i][BUYER_COLS.EXISTING_SUPPLIERS - 1] || 'regional exporters').trim(),
      productSample: String(data[i][BUYER_COLS.PRODUCT_SAMPLE - 1] || '').trim()
    };

    let mail = null;
    if (useClaude && (Date.now() - startTime) < RUNTIME_LIMITS.MAX_EXECUTION_MS) {
      mail = generateClaudePersonalizedEmail_(buyerCtx, cfg, hasAtt);
      if (mail) {
        aiCount++;
        Utilities.sleep(300);
      }
    }

    if (!mail) {
      mail = buildTemplateEmail_(buyerCtx, cfg, hasAtt);
    }
    drafts.push([mail.subject, mail.body]);
  }

  sheet.getRange(2, BUYER_COLS.EMAIL_SUBJECT, drafts.length, 2).setValues(drafts);
  const modeNote = useClaude ? (' (Claude AI personalized: ' + aiCount + ')') : ' (Template mode)';
  logEvent_('INFO', 'Outreach', 'Draft email di-generate untuk ' + drafts.length + ' buyer' + modeNote, '');
  SpreadsheetApp.getUi().alert('Draft Email Subject & Body selesai untuk ' + drafts.length + ' baris' + modeNote + '.');
}

function generateClaudePersonalizedEmail_(buyer, cfg, hasAttachment) {
  const attText = hasAttachment
    ? 'Mention that our Company Profile and Product Catalog PDFs are attached.'
    : 'Offer to send our specification sheet and price indication upon reply.';

  const prompt = [
    'Write a concise, direct B2B cold outreach email in English.',
    'Sender Company: ' + cfg.companyName + ' (' + cfg.companyTagline + ')',
    'Sender Name & Title: ' + (cfg.senderName || cfg.companyName) + ', ' + cfg.senderTitle,
    'Products Offered: ' + cfg.targetCommodities,
    'Target Buyer: ' + buyer.companyName + ' (Region: ' + buyer.region + ', Role/PIC: ' + (buyer.picRole || 'Purchasing Team') + ')',
    'Buyer Known Commodities: ' + buyer.commodities,
    'Buyer Known Suppliers: ' + buyer.existingSuppliers,
    buyer.productSample ? ('Customs Product Sample: ' + buyer.productSample) : '',
    'Attachment instruction: ' + attText,
    'Rules: Under 140 words. No buzzwords, no exclamation marks, no em-dash characters, no fluff. Return ONLY valid JSON with keys "subject" and "body".'
  ].filter(Boolean).join('\n');

  try {
    const resp = UrlFetchApp.fetch('https://api.anthropic.com/v1/messages', {
      method: 'post',
      headers: {
        'x-api-key': cfg.claudeApiKey,
        'anthropic-version': '2023-06-01',
        'content-type': 'application/json'
      },
      payload: JSON.stringify({
        model: cfg.claudeModel || 'claude-3-5-haiku-latest',
        max_tokens: 450,
        messages: [{ role: 'user', content: prompt }]
      }),
      muteHttpExceptions: true
    });

    if (resp.getResponseCode() !== 200) {
      logEvent_('WARN', 'ClaudeAPI', 'HTTP ' + resp.getResponseCode() + ', fallback ke template.', resp.getContentText().slice(0, 200));
      return null;
    }

    const data = JSON.parse(resp.getContentText() || '{}');
    const text = data.content && data.content[0] ? String(data.content[0].text || '') : '';
    const jsonMatch = text.match(/\{[\s\S]*\}/);
    if (!jsonMatch) return null;

    const parsed = JSON.parse(jsonMatch[0]);
    if (parsed.subject && parsed.body) {
      return {
        subject: String(parsed.subject).replace(/\u2014/g, '-').trim(),
        body: String(parsed.body).replace(/\u2014/g, '-').trim()
      };
    }
    return null;
  } catch (err) {
    logEvent_('WARN', 'ClaudeAPI', 'Exception, fallback ke template', err.message);
    return null;
  }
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
