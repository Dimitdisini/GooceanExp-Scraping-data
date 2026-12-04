/**
 * 02_ScraperAdapters.gs
 * Adapter modular untuk scraping data buyer yang di-trigger langsung dari tab "Scrape Targets".
 */

const SCRAPE_HEADERS = {
  'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
  'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
  'Accept-Language': 'en-US,en;q=0.9'
};

function dispatchScraperAdapter_(targetRow) {
  const adapter = String(targetRow.adapterType || 'IMPORTYETI').toUpperCase().trim();
  if (adapter === 'IMPORTYETI') {
    return scrapeImportYeti_(targetRow);
  }
  if (adapter === 'DIRECT_URL') {
    return scrapeDirectUrl_(targetRow);
  }
  throw new Error('Adapter tidak dikenal: ' + adapter);
}

/**
 * Adapter 1: ImportYeti (US Customs Sea Manifests)
 * Catatan: Jika IP Google Cloud diblokir Cloudflare (403/429), status ditandai BLOCKED_USE_CLI_FALLBACK.
 */
function scrapeImportYeti_(targetRow) {
  const slug = String(targetRow.targetSlug || '').trim();
  if (!slug) {
    throw new Error('Target Slug kosong pada row ' + targetRow.rowIndex);
  }

  const url = slug.indexOf('http') === 0 ? slug : ('https://www.importyeti.com/company/' + slug);
  const resp = UrlFetchApp.fetch(url, {
    method: 'get',
    headers: SCRAPE_HEADERS,
    muteHttpExceptions: true,
    followRedirects: true
  });

  const code = resp.getResponseCode();
  const html = resp.getContentText() || '';

  if (code === 403 || code === 429 || html.indexOf('cf-browser-verification') !== -1 || html.indexOf('Attention Required! | Cloudflare') !== -1) {
    return {
      status: 'BLOCKED_USE_CLI_FALLBACK',
      buyers: [],
      note: 'HTTP ' + code + ' / Cloudflare block dari IP Google. Jalankan Python CLI fallback untuk target ini.'
    };
  }

  if (code !== 200) {
    return {
      status: 'ERROR',
      buyers: [],
      note: 'HTTP ' + code + ' saat akses ' + url
    };
  }

  const buyers = parseImportYetiHtml_(html, targetRow);
  return {
    status: 'DONE',
    buyers: buyers,
    note: 'Ekstrak ' + buyers.length + ' kandidat buyer via ImportYeti.'
  };
}

function parseImportYetiHtml_(html, targetRow) {
  const results = [];
  const seen = {};

  // Pola 1: JSON embedded (__NEXT_DATA__ atau state JSON)
  const nextDataMatch = html.match(/<script[^>]*id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/i);
  if (nextDataMatch && nextDataMatch[1]) {
    try {
      const parsed = JSON.parse(nextDataMatch[1]);
      const jsonStr = JSON.stringify(parsed);
      const consigneeMatches = jsonStr.match(/"(?:company_name|name|consignee_name)"\s*:\s*"([^"]{3,120})"/g) || [];
      for (let i = 0; i < consigneeMatches.length; i++) {
        const nameMatch = consigneeMatches[i].match(/:\s*"([^"]+)"/);
        if (nameMatch && nameMatch[1]) {
          const name = nameMatch[1].trim();
          const key = normalizeCompanyKey_(name);
          if (key && !seen[key]) {
            seen[key] = true;
            results.push({
              companyName: name,
              website: '',
              region: targetRow.defaultRegion || 'US',
              phone: '',
              email: '',
              shipments12m: '',
              shipmentsTotal: '',
              existingSuppliers: targetRow.targetLabel || targetRow.targetSlug,
              commodities: targetRow.defaultCommodities || '',
              productSample: '',
              sourceAdapter: 'IMPORTYETI'
            });
          }
        }
      }
    } catch (e) {
      logEvent_('WARN', 'ImportYetiParser', 'Gagal parse __NEXT_DATA__', e.message);
    }
  }

  // Pola 2: Fallback link /company/ di HTML
  if (results.length === 0) {
    const linkRegex = /href="\/company\/([^"]+)"[^>]*>([^<]{3,100})<\/a>/gi;
    let m;
    while ((m = linkRegex.exec(html)) !== null) {
      const name = m[2].replace(/&amp;/g, '&').trim();
      const key = normalizeCompanyKey_(name);
      if (key && !seen[key] && m[1] !== targetRow.targetSlug) {
        seen[key] = true;
        results.push({
          companyName: name,
          website: '',
          region: targetRow.defaultRegion || 'US',
          phone: '',
          email: '',
          shipments12m: '',
          shipmentsTotal: '',
          existingSuppliers: targetRow.targetLabel || targetRow.targetSlug,
          commodities: targetRow.defaultCommodities || '',
          productSample: '',
          sourceAdapter: 'IMPORTYETI'
        });
      }
    }
  }

  return results;
}

/**
 * Adapter 2: Direct URL Scraper
 * Mengambil title, email, dan telepon langsung dari halaman website/direktori publik.
 */
function scrapeDirectUrl_(targetRow) {
  let url = String(targetRow.targetSlug || '').trim();
  if (!url) {
    throw new Error('URL kosong pada row ' + targetRow.rowIndex);
  }
  if (url.indexOf('http') !== 0) {
    url = 'https://' + url;
  }

  const resp = UrlFetchApp.fetch(url, {
    method: 'get',
    headers: SCRAPE_HEADERS,
    muteHttpExceptions: true,
    followRedirects: true
  });

  const code = resp.getResponseCode();
  if (code !== 200) {
    return {
      status: 'ERROR',
      buyers: [],
      note: 'HTTP ' + code + ' saat akses ' + url
    };
  }

  const html = resp.getContentText() || '';
  const titleMatch = html.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  const rawTitle = titleMatch ? titleMatch[1].replace(/\s+/g, ' ').trim() : '';
  const companyName = targetRow.targetLabel || rawTitle.split('|')[0].split('-')[0].trim() || url;

  const emails = extractEmailsFromHtml_(html);
  const phones = extractPhonesFromHtml_(html);

  const buyer = {
    companyName: companyName,
    website: extractRootDomainUrl_(url),
    region: targetRow.defaultRegion || 'Global',
    phone: phones.length > 0 ? phones[0] : '',
    email: emails.length > 0 ? emails[0] : '',
    shipments12m: '',
    shipmentsTotal: '',
    existingSuppliers: targetRow.targetLabel || url,
    commodities: targetRow.defaultCommodities || '',
    productSample: '',
    sourceAdapter: 'DIRECT_URL'
  };

  return {
    status: 'DONE',
    buyers: [buyer],
    note: 'Direct URL selesai. Email ditemukan: ' + emails.length
  };
}

function extractRootDomainUrl_(url) {
  const m = String(url).match(/^(https?:\/\/[^\/?#]+)/i);
  return m ? m[1] : url;
}

function extractEmailsFromHtml_(html) {
  const cleaned = String(html || '')
    .replace(/mailto:/gi, ' ')
    .replace(/\[at\]/gi, '@')
    .replace(/\(at\)/gi, '@');
  const matches = cleaned.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g) || [];
  const blacklistExt = ['.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp', '.css', '.js'];
  const blacklistDomain = ['example.com', 'sentry.io', 'wixpress.com', 'w3.org'];
  const unique = [];
  const seen = {};

  for (let i = 0; i < matches.length; i++) {
    const email = matches[i].toLowerCase().trim();
    if (seen[email]) continue;
    let skip = false;
    for (let j = 0; j < blacklistExt.length; j++) {
      if (email.endsWith(blacklistExt[j])) { skip = true; break; }
    }
    for (let j = 0; j < blacklistDomain.length; j++) {
      if (email.indexOf(blacklistDomain[j]) !== -1) { skip = true; break; }
    }
    if (!skip) {
      seen[email] = true;
      unique.push(email);
    }
  }
  return unique;
}

function extractPhonesFromHtml_(html) {
  const text = String(html || '').replace(/<[^>]+>/g, ' ');
  const matches = text.match(/(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}/g) || [];
  const unique = [];
  const seen = {};
  for (let i = 0; i < matches.length; i++) {
    const p = matches[i].replace(/\s+/g, ' ').trim();
    if (p.length >= 9 && p.length <= 20 && !seen[p]) {
      seen[p] = true;
      unique.push(p);
    }
  }
  return unique.slice(0, 3);
}
