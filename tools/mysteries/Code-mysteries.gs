/**
 * Family mysteries: the receiving end. Add to the site's existing Apps Script (Code.gs), which already has
 * clean_, pick_, safe_, reply_ and underDailyLimit_. Added 4 Dec 2026 by the Harris storytelling chat.
 *
 * Two edits in Code.gs:
 *  1. In doPost, under the line   if (d.kind === 'date') return saveDate_(d, name);
 *     add                          if (d.kind === 'mystery') return saveMystery_(d, name);
 *  2. Paste everything below at the end of the file.
 * Then Deploy > Manage deployments > the pencil on the current deployment > Version: New version > Deploy.
 * The web address stays the same, so no page needs changing.
 *
 * Answers land in a "Mysteries" tab of the same review sheet, marked New. Nothing goes on the site by itself.
 */
var MYSTERY_HEADERS = ['Received', 'Status', 'My notes', 'Sent by', 'Email or phone', 'Mystery', 'Kind', 'Person',
  'Question', 'Answer', 'How they know', 'A guess?'];
var MYSTERY_HOW = ['I remember it', 'A family story', 'I have a paper or photo', 'A gravestone or record', 'It is a guess'];

function saveMystery_(d, name) {
  var id = clean_(d.id, 80), answer = clean_(d.answer, 2500), how = pick_(d.how, MYSTERY_HOW);
  if (!id || !answer || !how) return reply_({ ok: false, error: 'answer' });
  var props = PropertiesService.getScriptProperties();
  var now = new Date();
  if (!underDailyLimit_(props, now, Session.getScriptTimeZone())) return reply_({ ok: false, error: 'busy' });

  var ss = SpreadsheetApp.openById(props.getProperty('SHEET_ID'));
  var sh = ss.getSheetByName('Mysteries');
  if (!sh) {
    sh = ss.insertSheet('Mysteries');
    sh.getRange(1, 1, 1, MYSTERY_HEADERS.length).setValues([MYSTERY_HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange('B2:B').setDataValidation(SpreadsheetApp.newDataValidation()
      .requireValueInList(['New', 'Accepted', 'Declined', 'Question asked'], true).build());
  }
  var row = [now, 'New', '', name, clean_(d.contact, 200), id, clean_(d.mysteryKind, 60), clean_(d.person, 200),
    clean_(d.question, 300), answer, how, d.guess === true ? 'Yes' : ''];
  sh.appendRow(row.map(safe_));
  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
      'Family site: ' + name + ' answered a family mystery',
      'Sent by: ' + name + '\nPerson: ' + row[7] + '\nQuestion: ' + row[8] + '\nAnswer: ' + answer +
      '\nHow they know: ' + how + '\nEmail or phone: ' + row[4] +
      '\n\nNothing has been published. Mark it in the Mysteries tab of the review sheet.');
  } catch (mailErr) {}
  return reply_({ ok: true });
}
