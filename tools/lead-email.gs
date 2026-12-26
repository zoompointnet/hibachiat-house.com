/**
 * Hibachi at House — quote lead emailer (Google Apps Script web app).
 *
 * The site's Cloudflare Worker (/api/lead in worker.js) POSTs every /book/ quote
 * here as JSON; this script emails it to the business owner.
 *
 * Deploy: Deploy → New deployment → Web app → Execute as: Me, Who has access: Anyone.
 * Put the /exec URL into the Worker as the secret LEAD_WEBHOOK
 * (Cloudflare → Workers → hibachiat-house-com → Settings → Variables and Secrets).
 * The URL is the only key: keep it out of the (public) repo.
 */
var TO = 'Hibachiathouse@gmail.com';
var FROM_NAME = 'Hibachi at House Website';

function doPost(e) {
  var lead = {};
  try { lead = JSON.parse(e.postData.contents); } catch (err) { return out('bad json'); }
  if (!lead.phone && !lead.email) return out('no contact');
  var test = String(lead.test || '') === '1';
  var to = test ? Session.getEffectiveUser().getEmail() : TO;   // test leads go to the script owner only
  var updated = /^UPDATED /.test(lead.quote || '');
  var name = [lead.firstName, lead.lastName].filter(String).join(' ') || 'New guest';
  var subject = (test ? '[TEST] ' : '') + (updated ? 'Updated quote: ' : 'New quote: ') + name +
                ' · ' + money(lead.total) + ' · ' + (Number(lead.adults || 0) + Number(lead.kids || 0) + Number(lead.under3 || 0)) + ' guests';
  var rows = [
    ['Name', name], ['Phone', lead.phone], ['Email', lead.email], ['Party address', lead.address],
    ['Occasion', lead.event], ['Food allergies', lead.allergies],
    ['Adults', lead.adults], ['Kids (3–12)', lead.kids], ['Under 3', lead.under3],
    ['Upgrades & extras', lead.extras], ['Estimated total', money(lead.total)],
    ['Quote', lead.quote], ['Received', lead.receivedAt], ['Country', lead.country],
    ['Page', lead.page], ['Google Ads click ID', lead.gclid]
  ].filter(function (r) { return r[1] !== undefined && r[1] !== null && String(r[1]) !== ''; });
  var html = '<div style="font-family:Arial,sans-serif;font-size:15px;color:#222">' +
    '<h2 style="margin:0 0 6px;color:#d9420f">' + esc(updated ? 'Updated quote' : 'New quote request') + '</h2>' +
    '<p style="margin:0 0 14px">This guest got a quote on the website and moved on to the booking calendar. ' +
    'If no booking arrives from Acuity, call or text them.</p>' +
    '<table cellpadding="6" style="border-collapse:collapse">' +
    rows.map(function (r) {
      return '<tr><td style="border-bottom:1px solid #eee;color:#666;white-space:nowrap">' + esc(r[0]) +
             '</td><td style="border-bottom:1px solid #eee"><b>' + esc(r[1]) + '</b></td></tr>';
    }).join('') + '</table>' +
    (lead.phone ? '<p style="margin:16px 0 0"><a href="tel:' + esc(lead.phone) + '">Call</a> · <a href="sms:' + esc(lead.phone) + '">Text</a>' +
      (lead.email ? ' · <a href="mailto:' + esc(lead.email) + '">Email</a>' : '') + '</p>' : '') +
    '</div>';
  var text = rows.map(function (r) { return r[0] + ': ' + r[1]; }).join('\n');
  var opts = { htmlBody: html, name: FROM_NAME };
  if (lead.email && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(lead.email)) opts.replyTo = lead.email;
  MailApp.sendEmail(to, subject, text, opts);
  return out('ok');
}

function money(n) { n = Number(n || 0); return '$' + n.toLocaleString('en-US'); }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function out(s) { return ContentService.createTextOutput(s); }

// Run once from the editor if "send email" was left unticked when authorizing: asks again for every permission.
function authorize() { ScriptApp.requireAllScopes(ScriptApp.AuthMode.FULL); }
