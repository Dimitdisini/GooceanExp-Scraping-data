# B2B Buyer Scraping & Outreach Engine (Google Sheets Template)

Template sistem intelijen buyer B2B yang berjalan langsung dari Google Sheets (Pure Google Apps Script, tanpa HTML dashboard), dilengkapi Python CLI sebagai offline fallback jika target sumber memblokir IP Google Cloud.

---

## 1. Arsitektur Template

1. **Google Sheets + Pure Apps Script (`apps_script/`)**:
   - `00_Config.gs`: Pembaca parameter dari tab `Control Panel`, aturan blacklist dari tab `Blacklist Rules`, dan audit logger.
   - `01_SetupSheets.gs`: Generator otomatis 5 tab (`Control Panel`, `Scrape Targets`, `Buyers`, `Blacklist Rules`, `Logs`) lengkap dengan dropdown validasi.
   - `02_ScraperAdapters.gs`: Adapter modular (`IMPORTYETI` dan `DIRECT_URL`) yang di-trigger langsung dari baris `PENDING` di tab `Scrape Targets`.
   - `03_EnricherAndMx.gs`: Resolusi domain website, crawler halaman `/contact` & `/about`, serta verifikasi DNS MX Record via `dns.google` API.
   - `04_QueueRunner.gs`: Batch Queue + Auto-Resume Trigger (maksimal 8 target scrape / 12 baris enrich per eksekusi) untuk menghindari batas timeout 6 menit Apps Script.
   - `05_OutreachBlaster.gs`: Generator draft email berbasis placeholder dinamis dari `Control Panel`, Test Email, Dry Run, Daily Auto-Blast, dan lampiran PDF dari Google Drive.
   - `99_Menu.gs`: Custom menu `B2B Outreach Engine` di toolbar Google Sheets.

2. **Python CLI Fallback (`main.py` & `engine/`)**:
   - Digunakan apabila `IMPORTYETI` mengembalikan status `BLOCKED_USE_CLI_FALLBACK` (HTTP 403 / Cloudflare block pada IP `UrlFetchApp`).
   - Output CSV dari `python main.py export` memiliki 22 kolom yang identik 1:1 dengan struktur tab `Buyers` di Google Sheets.

---

## 2. Cara Setup untuk Perusahaan Baru

### A. Setup Google Sheets (Utama)
1. Buat Google Spreadsheet baru.
2. Buka **Extensions -> Apps Script**.
3. Salin seluruh file `.gs` dan `appsscript.json` dari folder `apps_script/` ke project Apps Script (atau push menggunakan `clasp`).
4. Simpan, lalu refresh Google Spreadsheet. Menu **B2B Outreach Engine** akan muncul di toolbar atas.
5. Klik **B2B Outreach Engine -> 1. Setup Template Sheets (5 Tabs)**.
6. Lengkapi tab **Control Panel**:
   - `Company Name`, `Company Tagline / Value Prop`, `Target Commodities / Products`, `Target Regions`.
   - `Sender Name`, `Sender Title`, `Reply-To Email`.
   - Opsional: URL file PDF Google Drive untuk `Company Profile PDF` dan `Product Catalog PDF`.
   - Sesuaikan `Email Subject Template` dan `Email Body Template` menggunakan placeholder: `{{company_name}}`, `{{region}}`, `{{commodities}}`, `{{existing_suppliers}}`, `{{sender_company}}`, `{{company_tagline}}`, `{{target_commodities}}`, `{{sender_name}}`, `{{sender_title}}`, `{{attachment_note}}`.
7. Isi tab **Scrape Targets**:
   - Pilih `Adapter Type` (`IMPORTYETI` atau `DIRECT_URL`), isi `Target Slug / URL`, lalu pastikan kolom `Status` bernilai `PENDING`.
8. Sesuaikan tab **Blacklist Rules** jika ada keyword non-buyer spesifik industri Anda.
9. Jalankan dari menu:
   - **2. Run Scrape Queue (Pending Targets)**
   - **3. Run Enrich & MX Check Queue**
   - **4. Generate Email Drafts**
   - **5. Send Test Email (To Myself)**
   - **6. Preview Blast (Dry Run)**
   - **7. Send Blast Now**

### B. Setup Python CLI Fallback (Opsional)
1. Salin `company_config.example.json` menjadi `company_config.json` dan sesuaikan isinya.
2. Aktifkan virtual environment dan jalankan pipeline:

```bash
source .venv/bin/activate
python main.py run-all --limit 25
```

3. Import file hasil `exports/<company_slug>_buyers.csv` ke tab `Buyers` di Google Sheets.

---

## 3. Struktur Direktori

```text
.
├── apps_script/
│   ├── appsscript.json
│   ├── 00_Config.gs
│   ├── 01_SetupSheets.gs
│   ├── 02_ScraperAdapters.gs
│   ├── 03_EnricherAndMx.gs
│   ├── 04_QueueRunner.gs
│   ├── 05_OutreachBlaster.gs
│   └── 99_Menu.gs
├── engine/
│   ├── company_enricher.py
│   ├── email_blaster.py
│   ├── email_engine.py
│   ├── exporter.py
│   └── manifest_harvester.py
├── company_config.example.json
├── config.py
├── main.py
└── requirements.txt
```
