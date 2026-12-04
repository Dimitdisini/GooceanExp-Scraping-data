/**
 * 03_EnricherAndMx.gs
 * Enrichment website perusahaan (/contact, /team, /leadership, /about, /sales),
 * deteksi email Decision Maker (Manager, Marketing, Procurement, Director),
 * DNS MX Check via dns.google, dan penentuan status Ready to Blast vs Review Email.
 */

function enrichSingleBuyerRow_(buyerRow, cfg) {
  let website = String(buyerRow.website || '').trim();
  let email = String(buyerRow.email || '').trim();
  let phone = String(buyerRow.phone || '').trim();
  let picRole = String(buyerRow.picRole || '').trim();
  let altEmails = [];

  if (!website) {
    website = resolveCandidateWebsite_(buyerRow.companyName);
  }

  if (!website) {
    return {
      website: '',
      phone: phone,
      email: email,
      picRole: picRole || 'Unresolved',
      altEmails: '',
      confidenceDecimal: email ? 0.60 : 0,
      mxActive: 'No',
      mxProvider: 'N/A',
      enrichStatus: 'NO_DOMAIN',
      outreachStatus: email ? 'Review Email' : 'No MX'
    };
  }

  const domain = extractDomainHost_(website);
  const priorityRoles = (cfg && cfg.priorityRoles) ? cfg.priorityRoles : DEFAULT_PRIORITY_ROLES;

  // Crawl multi-page termasuk /team, /leadership, /management, /sales untuk tangkap email Manager/Marketing/Procurement
  const crawled = crawlCompanyPages_(website, priorityRoles);
  if (!phone && crawled.phones.length > 0) {
    phone = crawled.phones[0];
  }

  if (!email && crawled.candidates.length > 0) {
    const picked = pickBestDecisionMakerEmail_(crawled.candidates, priorityRoles);
    email = picked.email;
    picRole = picked.roleLabel;
    altEmails = crawled.candidates
      .map(function (c) { return c.email; })
      .filter(function (e) { return e !== email; })
      .slice(0, 4);
  } else if (email) {
    const scored = scoreEmailCandidate_(email, '', priorityRoles);
    if (!picRole) picRole = scored.roleLabel;
    altEmails = crawled.candidates
      .map(function (c) { return c.email; })
      .filter(function (e) { return e !== email; })
      .slice(0, 4);
  }

  const mxResult = checkDnsMxGoogle_(domain);

  if (!email && mxResult.hasMx) {
    email = 'purchasing@' + domain;
    picRole = 'Synthesized Trade Pattern';
  }

  const confPct = computeConfidenceScore_(email, picRole, mxResult.hasMx);
  const confDecimal = confPct / 100;

  let enrichStatus = 'ENRICHED';
  let outreachStatus = 'Review Email';
  const minConf = (cfg && cfg.minConfidence) ? cfg.minConfidence : 80;

  if (!mxResult.hasMx) {
    enrichStatus = 'NO_MX';
    outreachStatus = 'No MX';
  } else if (confPct >= minConf) {
    outreachStatus = 'Ready to Blast';
  } else {
    outreachStatus = 'Review Email';
  }

  return {
    website: website,
    phone: phone,
    email: email,
    picRole: picRole || 'General Corporate',
    altEmails: altEmails.join(', '),
    confidenceDecimal: confDecimal,
    mxActive: mxResult.hasMx ? 'Yes' : 'No',
    mxProvider: mxResult.provider,
    enrichStatus: enrichStatus,
    outreachStatus: outreachStatus
  };
}

function resolveCandidateWebsite_(companyName) {
  const clean = String(companyName || '')
    .toLowerCase()
    .replace(/\b(inc|llc|ltd|corp|corporation|co|company|gmbh|sa|sl|spa|pte|pt|cv|tbk|group|international|intl|trading)\b\.?/g, '')
    .replace(/[^a-z0-9\s]/g, '')
    .trim();

  if (!clean) return '';
  const words = clean.split(/\s+/).filter(Boolean);
  if (words.length === 0) return '';

  const candidates = [];
  candidates.push(words.join('') + '.com');
  if (words.length >= 2) {
    candidates.push(words.slice(0, 2).join('') + '.com');
    candidates.push(words.join('-') + '.com');
  }

  for (let i = 0; i < candidates.length; i++) {
    const domain = candidates[i];
    const mx = checkDnsMxGoogle_(domain);
    if (mx.hasMx) {
      return 'https://' + domain;
    }
  }
  return '';
}

function crawlCompanyPages_(baseUrl, priorityRoles) {
  const root = extractRootDomainUrl_(baseUrl);
  const paths = [
    '',
    '/contact',
    '/contact-us',
    '/team',
    '/our-team',
    '/leadership',
    '/management',
    '/about',
    '/about-us',
    '/sales'
  ];

  const candidateMap = {};
  const allPhones = [];

  for (let i = 0; i < paths.length; i++) {
    try {
      const resp = UrlFetchApp.fetch(root + paths[i], {
        method: 'get',
        headers: SCRAPE_HEADERS,
        muteHttpExceptions: true,
        followRedirects: true
      });
      if (resp.getResponseCode() !== 200) continue;

      const html = resp.getContentText() || '';
      const emailsWithCtx = extractEmailsWithContext_(html);
      const phones = extractPhonesFromHtml_(html);

      for (let e = 0; e < emailsWithCtx.length; e++) {
        const item = emailsWithCtx[e];
        const scored = scoreEmailCandidate_(item.email, item.context, priorityRoles);
        if (!candidateMap[item.email] || scored.score > candidateMap[item.email].score) {
          candidateMap[item.email] = {
            email: item.email,
            roleLabel: scored.roleLabel,
            score: scored.score
          };
        }
      }

      for (let p = 0; p < phones.length; p++) {
        if (allPhones.indexOf(phones[p]) === -1) allPhones.push(phones[p]);
      }

      // Stop lebih awal jika sudah ketemu email Decision Maker / Manager skor tinggi
      const currentList = Object.keys(candidateMap).map(function (k) { return candidateMap[k]; });
      const hasHighPriority = currentList.some(function (c) { return c.score >= 90; });
      if (hasHighPriority && i >= 4) break;
    } catch (err) {
      // Lanjut ke path berikutnya
    }
  }

  const candidates = Object.keys(candidateMap).map(function (k) { return candidateMap[k]; });
  candidates.sort(function (a, b) { return b.score - a.score; });

  return { candidates: candidates, phones: allPhones };
}

function extractEmailsWithContext_(html) {
  const cleanHtml = String(html || '')
    .replace(/<script[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style[\s\S]*?<\/style>/gi, ' ')
    .replace(/mailto:/gi, ' ')
    .replace(/\[at\]/gi, '@')
    .replace(/\(at\)/gi, '@');

  const plainText = cleanHtml.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  const regex = /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g;
  const blacklistExt = ['.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp', '.css', '.js'];
  const blacklistDomain = ['example.com', 'sentry.io', 'wixpress.com', 'w3.org', 'schema.org'];

  const results = [];
  const seen = {};
  let m;

  while ((m = regex.exec(plainText)) !== null) {
    const email = m[0].toLowerCase().trim();
    if (seen[email]) continue;

    let skip = false;
    for (let j = 0; j < blacklistExt.length; j++) {
      if (email.endsWith(blacklistExt[j])) { skip = true; break; }
    }
    for (let j = 0; j < blacklistDomain.length; j++) {
      if (email.indexOf(blacklistDomain[j]) !== -1) { skip = true; break; }
    }
    if (skip) continue;

    seen[email] = true;
    const start = Math.max(0, m.index - 120);
    const end = Math.min(plainText.length, m.index + email.length + 120);
    const context = plainText.slice(start, end).toLowerCase();

    results.push({ email: email, context: context });
  }
  return results;
}

function scoreEmailCandidate_(email, context, priorityRoles) {
  const localPart = String(email).split('@')[0].toLowerCase();
  const ctx = String(context || '').toLowerCase();

  // 1. Cek apakah ada keyword jabatan spesifik di sekitar email (Named Manager/Director/Marketing/Procurement)
  const seniorRoles = ['purchasing manager', 'procurement manager', 'import manager', 'sourcing manager', 'marketing manager', 'sales manager', 'commercial director', 'supply chain', 'category manager', 'director', 'vp ', 'head of'];
  for (let i = 0; i < seniorRoles.length; i++) {
    if (ctx.indexOf(seniorRoles[i]) !== -1) {
      return {
        score: 95,
        roleLabel: capitalizeWords_(seniorRoles[i])
      };
    }
  }

  // 2. Cek apakah local-part email mengandung role prioritas (purchasing@, marketing@, manager@, sales@)
  for (let i = 0; i < priorityRoles.length; i++) {
    const role = priorityRoles[i];
    if (localPart.indexOf(role) !== -1) {
      return {
        score: i < 6 ? 90 : 85,
        roleLabel: 'Dept: ' + capitalizeWords_(role)
      };
    }
  }

  // 3. Pola email personal (firstname.lastname@ atau f.lastname@) di halaman team/contact
  const isPersonalName = /^[a-z]{2,15}[._-][a-z]{2,15}$/.test(localPart);
  if (isPersonalName) {
    for (let i = 0; i < priorityRoles.length; i++) {
      if (ctx.indexOf(priorityRoles[i]) !== -1) {
        return {
          score: 92,
          roleLabel: 'PIC (' + capitalizeWords_(priorityRoles[i]) + ')'
        };
      }
    }
    return { score: 82, roleLabel: 'Named Contact' };
  }

  // 4. Generic inbox (info@, contact@, hello@, office@)
  if (/^(info|contact|hello|office|admin|support|inquiry)/.test(localPart)) {
    return { score: 75, roleLabel: 'General Corporate' };
  }

  return { score: 78, roleLabel: 'Corporate Email' };
}

function pickBestDecisionMakerEmail_(candidates, priorityRoles) {
  if (!candidates || candidates.length === 0) {
    return { email: '', roleLabel: 'Unresolved' };
  }
  candidates.sort(function (a, b) { return b.score - a.score; });
  return candidates[0];
}

function capitalizeWords_(str) {
  return String(str || '').replace(/\b\w/g, function (c) { return c.toUpperCase(); }).trim();
}

function checkDnsMxGoogle_(domain) {
  if (!domain) return { hasMx: false, provider: 'None' };
  const cleanDomain = domain.replace(/^www\./i, '').toLowerCase().trim();
  const url = 'https://dns.google/resolve?name=' + encodeURIComponent(cleanDomain) + '&type=MX';

  try {
    const resp = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
    if (resp.getResponseCode() !== 200) {
      return { hasMx: false, provider: 'DNS_ERROR' };
    }
    const json = JSON.parse(resp.getContentText() || '{}');
    if (json.Status !== 0 || !json.Answer || json.Answer.length === 0) {
      return { hasMx: false, provider: 'None' };
    }

    const mxRecords = json.Answer.map(function (a) { return String(a.data || '').toLowerCase(); }).join(' ');
    let provider = 'Custom / Private MX';
    if (mxRecords.indexOf('google') !== -1 || mxRecords.indexOf('aspmx') !== -1) {
      provider = 'Google Workspace';
    } else if (mxRecords.indexOf('outlook') !== -1 || mxRecords.indexOf('protection.outlook') !== -1) {
      provider = 'Microsoft 365';
    } else if (mxRecords.indexOf('mimecast') !== -1) {
      provider = 'Mimecast';
    } else if (mxRecords.indexOf('pphosted') !== -1 || mxRecords.indexOf('proofpoint') !== -1) {
      provider = 'Proofpoint';
    } else if (mxRecords.indexOf('barracuda') !== -1) {
      provider = 'Barracuda';
    } else if (mxRecords.indexOf('zoho') !== -1) {
      provider = 'Zoho Mail';
    }

    return { hasMx: true, provider: provider };
  } catch (e) {
    return { hasMx: false, provider: 'DNS_EXCEPTION' };
  }
}

function extractDomainHost_(website) {
  const m = String(website || '').match(/^(?:https?:\/\/)?([^\/:?#]+)/i);
  return m ? m[1].replace(/^www\./i, '').toLowerCase() : '';
}

function computeConfidenceScore_(email, picRole, hasMx) {
  if (!email) return 0;
  const roleLow = String(picRole || '').toLowerCase();
  let score = 50;
  if (hasMx) score += 20;

  if (roleLow.indexOf('manager') !== -1 || roleLow.indexOf('director') !== -1 || roleLow.indexOf('pic (') !== -1) {
    score += 25; // 95%
  } else if (roleLow.indexOf('dept:') !== -1 || roleLow.indexOf('named') !== -1) {
    score += 18; // 88%
  } else if (roleLow.indexOf('corporate') !== -1) {
    score += 8;  // 78%
  } else if (roleLow.indexOf('synthesized') !== -1) {
    score -= 5;  // 65%
  }
  return Math.max(0, Math.min(95, score));
}
