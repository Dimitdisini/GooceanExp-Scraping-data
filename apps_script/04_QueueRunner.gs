/**
 * 04_QueueRunner.gs
 * Batch Queue Runner & Auto-Resume Trigger untuk menghindari hard timeout 6 menit Google Apps Script.
 */

function runScrapeQueueManual() {
  runScrapeQueue_(false);
}

function runScrapeQueueAuto_() {
  runScrapeQueue_(true);
}

function runScrapeQueue_(isAutoTrigger) {
  const startTime = Date.now();
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const targetSheet = ss.getSheetByName(SHEETS.TARGETS);
  const buyerSheet = ss.getSheetByName(SHEETS.BUYERS);
  if (!targetSheet || !buyerSheet) return;

  const cfg = getControlConfig_();
  const blacklist = getBlacklistKeywords_();
  const lastRow = targetSheet.getLastRow();
  if (lastRow < 2) {
    if (!isAutoTrigger) SpreadsheetApp.getUi().alert('Tab Scrape Targets masih kosong.');
    return;
  }

  const existingBuyerKeys = loadExistingBuyerKeys_(buyerSheet);
  const rows = targetSheet.getRange(2, 1, lastRow - 1, 10).getValues();

  let processedCount = 0;
  let totalAdded = 0;
  let hasRemainingPending = false;

  for (let i = 0; i < rows.length; i++) {
    const status = String(rows[i][6] || '').toUpperCase().trim();
    if (status !== 'PENDING') continue;

    if (processedCount >= RUNTIME_LIMITS.SCRAPE_BATCH_SIZE || (Date.now() - startTime) > RUNTIME_LIMITS.MAX_EXECUTION_MS) {
      hasRemainingPending = true;
      break;
    }

    const rowIdx = i + 2;
    targetSheet.getRange(rowIdx, 7).setValue('RUNNING');
    SpreadsheetApp.flush();

    const targetObj = {
      rowIndex: rowIdx,
      targetId: String(rows[i][0] || '').trim(),
      adapterType: String(rows[i][1] || 'IMPORTYETI').trim(),
      targetSlug: String(rows[i][2] || '').trim(),
      targetLabel: String(rows[i][3] || '').trim(),
      defaultCommodities: String(rows[i][4] || cfg.targetCommodities).trim(),
      defaultRegion: String(rows[i][5] || cfg.targetRegions).trim()
    };

    try {
      const result = dispatchScraperAdapter_(targetObj);
      const validBuyers = [];

      for (let b = 0; b < result.buyers.length; b++) {
        const candidate = result.buyers[b];
        if (isBlacklistedBuyer_(candidate.companyName, blacklist)) continue;
        const normKey = normalizeCompanyKey_(candidate.companyName);
        if (!normKey || existingBuyerKeys[normKey]) continue;

        existingBuyerKeys[normKey] = true;
        validBuyers.push(candidate);
      }

      if (validBuyers.length > 0) {
        appendBuyersToSheet_(buyerSheet, validBuyers);
        totalAdded += validBuyers.length;
      }

      const nowStr = Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Jakarta', 'yyyy-MM-dd HH:mm:ss');
      targetSheet.getRange(rowIdx, 7, 1, 4).setValues([[result.status, validBuyers.length, nowStr, result.note]]);
      logEvent_('INFO', 'ScrapeQueue', targetObj.targetId + ' -> ' + result.status, result.note);
    } catch (err) {
      const nowStr = Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Jakarta', 'yyyy-MM-dd HH:mm:ss');
      targetSheet.getRange(rowIdx, 7, 1, 4).setValues([['ERROR', 0, nowStr, err.message]]);
      logEvent_('ERROR', 'ScrapeQueue', targetObj.targetId + ' gagal', err.message);
    }

    processedCount++;
    Utilities.sleep(800);
  }

  deleteTriggerByHandler_('runScrapeQueueAuto_');
  if (hasRemainingPending && cfg.autoScrapeResume) {
    ScriptApp.newTrigger('runScrapeQueueAuto_').timeBased().after(60 * 1000).create();
    logEvent_('INFO', 'ScrapeQueue', 'Batch selesai, auto-resume dijadwalkan 1 menit lagi.', 'Processed: ' + processedCount);
  }

  if (!isAutoTrigger) {
    SpreadsheetApp.getUi().alert(
      'Scrape Queue selesai: ' + processedCount + ' target diproses, ' + totalAdded + ' buyer baru ditambahkan.' +
      (hasRemainingPending && cfg.autoScrapeResume ? ' Sisa target PENDING akan otomatis dilanjutkan dalam 1 menit.' : '')
    );
  }
}

function runEnrichQueueManual() {
  runEnrichQueue_(false);
}

function runEnrichQueueAuto_() {
  runEnrichQueue_(true);
}

function runEnrichQueue_(isAutoTrigger) {
  const startTime = Date.now();
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const buyerSheet = ss.getSheetByName(SHEETS.BUYERS);
  if (!buyerSheet) return;

  const cfg = getControlConfig_();
  const lastRow = buyerSheet.getLastRow();
  if (lastRow < 2) {
    if (!isAutoTrigger) SpreadsheetApp.getUi().alert('Tab Buyers masih kosong.');
    return;
  }

  const rows = buyerSheet.getRange(2, 1, lastRow - 1, 20).getValues();
  let processed = 0;
  let hasRemaining = false;

  for (let i = 0; i < rows.length; i++) {
    const enrichStatus = String(rows[i][BUYER_COLS.ENRICH_STATUS - 1] || 'PENDING').toUpperCase().trim();
    if (enrichStatus !== 'PENDING' && enrichStatus !== '') continue;

    if (processed >= RUNTIME_LIMITS.ENRICH_BATCH_SIZE || (Date.now() - startTime) > RUNTIME_LIMITS.MAX_EXECUTION_MS) {
      hasRemaining = true;
      break;
    }

    const rowIdx = i + 2;
    const buyerObj = {
      companyName: rows[i][BUYER_COLS.COMPANY_NAME - 1],
      website: rows[i][BUYER_COLS.WEBSITE - 1],
      phone: rows[i][BUYER_COLS.PHONE - 1],
      email: rows[i][BUYER_COLS.EMAIL - 1],
      picRole: rows[i][BUYER_COLS.PIC_ROLE - 1]
    };

    try {
      const enriched = enrichSingleBuyerRow_(buyerObj, cfg);
      // Update C..K (Outreach Status -> Corporate Phone)
      buyerSheet.getRange(rowIdx, BUYER_COLS.OUTREACH_STATUS, 1, 9).setValues([[
        enriched.outreachStatus,
        enriched.confidenceDecimal,
        enriched.email,
        enriched.picRole,
        enriched.altEmails,
        enriched.mxActive,
        enriched.mxProvider,
        enriched.website,
        enriched.phone
      ]]);
      buyerSheet.getRange(rowIdx, BUYER_COLS.ENRICH_STATUS).setValue(enriched.enrichStatus);
      processed++;
    } catch (err) {
      buyerSheet.getRange(rowIdx, BUYER_COLS.ENRICH_STATUS).setValue('ERROR');
      logEvent_('ERROR', 'EnrichQueue', 'Row ' + rowIdx + ' error', err.message);
    }

    Utilities.sleep(400);
  }

  deleteTriggerByHandler_('runEnrichQueueAuto_');
  if (hasRemaining && cfg.autoScrapeResume) {
    ScriptApp.newTrigger('runEnrichQueueAuto_').timeBased().after(60 * 1000).create();
    logEvent_('INFO', 'EnrichQueue', 'Batch enrich selesai, auto-resume dijadwalkan 1 menit lagi.', 'Processed: ' + processed);
  }

  if (!isAutoTrigger) {
    SpreadsheetApp.getUi().alert(
      'Enrichment selesai: ' + processed + ' buyer diproses (Crawler Decision Maker + MX Check).' +
      (hasRemaining && cfg.autoScrapeResume ? ' Sisa antrian akan dilanjutkan otomatis dalam 1 menit.' : '')
    );
  }
}

function loadExistingBuyerKeys_(buyerSheet) {
  const keys = {};
  const lastRow = buyerSheet.getLastRow();
  if (lastRow < 2) return keys;
  const names = buyerSheet.getRange(2, BUYER_COLS.COMPANY_NAME, lastRow - 1, 1).getValues();
  for (let i = 0; i < names.length; i++) {
    const k = normalizeCompanyKey_(names[i][0]);
    if (k) keys[k] = true;
  }
  return keys;
}

function appendBuyersToSheet_(buyerSheet, buyers) {
  const startRow = buyerSheet.getLastRow() + 1;
  const rows = [];
  for (let i = 0; i < buyers.length; i++) {
    const b = buyers[i];
    const id = 'BUY-' + String(startRow + i - 1).padStart(4, '0');
    rows.push([
      id,                                 // A: Buyer ID
      b.companyName,                      // B: Company Name
      'Review Email',                     // C: Outreach Status
      0,                                  // D: Confidence Score
      b.email || '',                      // E: Primary Contact Email
      '',                                 // F: PIC / Role Detected
      '',                                 // G: Alternate Emails
      '',                                 // H: MX Active
      '',                                 // I: MX Provider
      b.website || '',                    // J: Website
      b.phone || '',                      // K: Corporate Phone
      b.region || '',                     // L: Region
      b.shipments12m || 0,                // M: 12M Shipments (FCL)
      b.shipmentsTotal || 0,              // N: Total Shipments
      b.existingSuppliers || '',          // O: Existing Suppliers
      b.commodities || '',                // P: Target Commodities
      b.productSample || '',              // Q: Product Sample
      b.sourceAdapter || 'IMPORTYETI',    // R: Source Adapter
      'PENDING',                          // S: Enrich Status
      '',                                 // T: Email Subject
      '',                                 // U: Email Body
      '',                                 // V: Last Sent At
      ''                                  // W: Notes
    ]);
  }
  buyerSheet.getRange(startRow, 1, rows.length, rows[0].length).setValues(rows);
}

function deleteTriggerByHandler_(handlerName) {
  const triggers = ScriptApp.getProjectTriggers();
  for (let i = 0; i < triggers.length; i++) {
    if (triggers[i].getHandlerFunction() === handlerName) {
      ScriptApp.deleteTrigger(triggers[i]);
    }
  }
}
