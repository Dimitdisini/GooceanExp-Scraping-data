/**
 * 99_Menu.gs
 * Custom menu di Google Sheets untuk kontrol penuh scraping, enrichment, dan outreach.
 */

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('B2B Outreach Engine')
    .addItem('1. Setup Template Sheets (5 Tabs)', 'setupTemplateSheets')
    .addSeparator()
    .addItem('2. Run Scrape Queue (Pending Targets)', 'runScrapeQueueManual')
    .addItem('3. Run Enrich & MX Check Queue', 'runEnrichQueueManual')
    .addSeparator()
    .addItem('4. Generate Email Drafts', 'generateDraftColumns')
    .addItem('5. Send Test Email (To Myself)', 'sendTestEmail')
    .addItem('6. Preview Blast (Dry Run)', 'previewBlast')
    .addItem('7. Send Blast Now', 'sendBlastNow')
    .addSeparator()
    .addItem('Check Remaining Gmail Quota', 'checkQuota')
    .addItem('Enable Daily Auto-Blast (09:00)', 'setupDailyBlastTrigger')
    .addToUi();
}
