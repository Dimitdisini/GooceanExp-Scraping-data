# CLAUDE.md

Panduan teknis untuk AI coding agent (Claude Code / Antigravity) saat memodifikasi atau memperluas repo ini.

## 1. Tujuan Repo
Template **Spreadsheet-Only B2B Buyer Scraping & Outreach Engine**.
- **Engine Utama:** Google Apps Script modular di `apps_script/` (berjalan langsung dari Google Sheets, tanpa HTML dashboard).
- **Offline Fallback:** Python CLI di `main.py` dan `engine/` (dipakai jika target scraping seperti ImportYeti memblokir IP `UrlFetchApp` Google).

## 2. Aturan Arsitektur Wajib
1. **Tanpa HTML Dashboard:** Jangan membuat atau menambahkan ulang file HTML dashboard (`dashboard.html`, `dashboard_server.py`, dll). Seluruh kontrol dan UI berada di Google Sheets.
2. **Zero Hardcode Perusahaan:** Identitas perusahaan, komoditas, signature, template email, dan API key harus dibaca dari tab `Control Panel` (Apps Script) atau `company_config.json` / `config.py` (Python).
3. **Sinkronisasi Skema 23 Kolom Tab `Buyers`:**
   Urutan kolom `A` sampai `W` di `00_Config.gs` (`BUYER_COLS`), `01_SetupSheets.gs`, `04_QueueRunner.gs`, `05_OutreachBlaster.gs`, dan `engine/exporter.py` harus selalu identik 1:1.
4. **Batas Eksekusi Apps Script:**
   Hard limit Google Apps Script adalah 6 menit (360 detik). Semua batch runner di `04_QueueRunner.gs` wajib menjaga batas `MAX_EXECUTION_MS` (270 detik) dan menggunakan `ScriptApp.newTrigger(...).timeBased().after(...)` untuk auto-resume.
5. **Anti-Slop Copywriting:**
   - Dilarang menggunakan em dash pada output teks maupun email.
   - Dilarang menggunakan emoji fungsional pada UI Sheet maupun template email.
   - Hindari buzzword klise pada prompt AI dan draft email.

## 3. Struktur 5 Tab Spreadsheet
1. `Control Panel`: Parameter perusahaan, limit blast, minimal confidence score (`%`), priority email roles, template email, dan opsional `Claude API Key`.
2. `Scrape Targets`: Antrian target (`IMPORTYETI` / `DIRECT_URL`) dengan status `PENDING`, `RUNNING`, `DONE`, `PAUSED`, `ERROR`, `BLOCKED_USE_CLI_FALLBACK`.
3. `Buyers`: 23 kolom database buyer, status outreach (`Ready to Blast`, `Review Email`, `Sent`, `Replied`, `Bounced`, `Do Not Contact`, `No MX`), confidence score (`0%`), PIC/role, alternate emails, dan status MX.
4. `Blacklist Rules`: Keyword filter non-buyer (bank, shipping line, forwarder).
5. `Logs`: Audit trail eksekusi dan error.

## 4. Perintah Verifikasi Lokal
```bash
.venv/bin/python main.py --help
.venv/bin/python -m py_compile config.py main.py engine/exporter.py
```
