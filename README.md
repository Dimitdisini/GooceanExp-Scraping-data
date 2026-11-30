# Gocean Export Intelligence Engine

> Automated US Customs Manifest Harvester & Seafood Buyer Discovery Pipeline for Gocean (Indonesian Seafood Exporter & Trader).

Engine otomasi intelijen perdagangan internasional untuk mengekstrak, memperkaya, dan memvalidasi kontak importir seafood aktif di Amerika Serikat yang secara rutin mengimpor udang beku (Vannamei/Black Tiger) dan gurita/cumi (Cephalopods) dari Indonesia.

---

## 1. Arsitektur Pipeline

```mermaid
flowchart LR
    A["US Customs Manifests<br/>(Bill of Lading Sea Cargo)"] --> B["engine/manifest_harvester.py<br/>(Track Eksportir Top RI: BMI, BMS, dll)"]
    B --> C["data/harvested_buyers.json<br/>(109 Importir Aktif + Volume FCL)"]
    C --> D["engine/company_enricher.py<br/>(Domain Resolver & Web Crawler)"]
    D --> E["engine/email_engine.py<br/>(DNS MX Check & Deliverability Scoring)"]
    E --> F["exports/gocean_us_seafood_buyers.csv<br/>(Google Sheets & Cold Outreach Ready)"]
```

1. **Manifest Harvester (`engine/manifest_harvester.py`)**:
   Mengekstrak data transaksi impor nyata (Consignee) dari manifest pabean laut AS (US Customs ACE Bill of Lading) berdasarkan riwayat pengiriman eksportir seafood raksasa Indonesia (PT Bumi Menara Internusa, PT Bahari Makmur Sejati, PT Sekar Bumi, PT CP Prima, dll). Menghasilkan data transaksi nyata, bukan direktori pasif.

2. **Company Enricher (`engine/company_enricher.py`)**:
   Menemukan domain website resmi perusahaan importir via DNS candidate permutation (`.com`, `seafood.com`, `fish.com`), mengekstrak alamat kantor/cold storage di AS, nomor telepon, dan melakukan crawling ke halaman `/contact`, `/about`, `/team` untuk menemukan email langsung.

3. **Email Engine (`engine/email_engine.py`)**:
   Memvalidasi server email tujuan via query DNS MX record (Google Workspace, Microsoft 365, Mimecast, Proofpoint, Barracuda). Memberikan skor kepercayaan (Confidence Score: 65% - 95%) dan mengklasifikasikan tipe kontak (Scraped Procurement, General Corporate, Synthesized Trade Pattern).

4. **Exporter (`engine/exporter.py`)**:
   Menghasilkan file CSV (`exports/gocean_us_seafood_buyers.csv`) dan JSON siap pakai untuk diimpor ke Google Sheets, CRM, atau platform cold email (Lemlist, Instantly, Smartlead).

---

## 2. Struktur Direktori

```text
GooceanExp/
├── config.py                 # Parameter target (HS Code, list eksportir RI, blacklist non-buyer)
├── main.py                   # CLI runner utama
├── requirements.txt          # Dependensi Python
├── engine/
│   ├── manifest_harvester.py # Harvester data manifest pabean laut AS
│   ├── company_enricher.py   # Domain resolver & crawler kontak website
│   ├── email_engine.py       # DNS MX record verifier & scoring engine
│   └── exporter.py           # Generator CSV & JSON
├── data/
│   ├── harvested_buyers.json # Database mentah importir AS (109 perusahaan)
│   └── enriched_buyers.json  # Database importir ter-enrich
└── exports/
    ├── gocean_us_seafood_buyers.csv  # Output final Google Sheets ready
    └── gocean_us_seafood_buyers.json # Output format JSON
```

---

## 3. Cara Penggunaan (CLI)

### Setup Lingkungan

```bash
# Menggunakan virtualenv yang sudah disiapkan
source .venv/bin/activate

# Atau install dependensi via pip/uv
uv pip install -r requirements.txt
```

### Perintah Operasional

* **Jalankan Web Console & Dashboard Blasting Interaktif:**
  ```bash
  python main.py dashboard
  # Otomatis membuka http://localhost:8765 di browser
  ```

* **Eksekusi Full Pipeline (End-to-End):**
  ```bash
  python main.py run-all --limit 25
  ```

* **Harvest Data Pabean Saja:**
  ```bash
  python main.py harvest
  ```

* **Enrichment Domain & Email (Batch):**
  ```bash
  # Enrich 15 buyer teratas
  python main.py enrich --limit 15

  # Enrich seluruh database
  python main.py enrich
  ```

* **Generate File Export CSV & JSON:**
  ```bash
  python main.py export
  ```

* **Lihat Ringkasan Statistik Database:**
  ```bash
  python main.py summary
  ```

---

## 4. Struktur Kolom Export CSV

File `exports/gocean_us_seafood_buyers.csv` memuat kolom terstandarisasi:

| Nama Kolom | Keterangan |
| :--- | :--- |
| `Company Name` | Nama resmi importir / wholesaler seafood di AS |
| `State` | Negara bagian lokasi kantor / cold storage (WA, CA, NJ, FL, dll) |
| `Website` | Domain website korporat resmi yang terverifikasi |
| `Corporate Phone` | Nomor telepon kantor pusat |
| `Primary Contact Email` | Email kontak terverifikasi (procurement / inquiry) |
| `Confidence Score` | Skor keyakinan deliverability (65% hingga 95%) |
| `Contact Type` | Tipe kontak (Scraped Procurement, General, Trade Pattern) |
| `MX Server Active` | Status server email aktif (Yes/No via DNS lookup) |
| `12M Shipments (FCL)` | Jumlah kontainer FCL yang diimpor dalam 12 bulan terakhir |
| `Total Historical Shipments` | Akumulasi kontainer FCL impor historis |
| `Existing Indonesian Suppliers` | Eksportir Indonesia yang saat ini rutin mensuplai buyer tersebut |
| `Target Commodities` | Komoditas seafood yang relevan (Udang Vannamei, Gurita, Cumi) |
| `Product Sample in Customs` | Contoh deskripsi produk riil yang tercatat di manifest pabean AS |
| `Outreach Status` | Status tindak lanjut (default: `Ready to Contact`) |

---

## 5. Kepatuhan & Keamanan Data

- **Sumber Data Legal:** Data bersumber dari data manifest kapal pabean publik US Customs and Border Protection (CBP) sesuai Freedom of Information Act (FOIA).
- **Anti-Bounce & Deliverability:** Seluruh domain diverifikasi memiliki MX Record aktif sebelum email di-generate untuk mencegah resiko spam dan menjaga reputasi akun pengirim Gocean.
- **Filtering Presisi:** Entitas perbankan (Bank of America, Wells Fargo), perusahaan logistik (Maersk, MSC, Kuehne + Nagel), dan forwarder otomatis difilter keluar dari database buyer.
