/**
 * Той шақыру — анкета жауаптарын Google Таблицаға жазу.
 * Нұсқаулық: toy/README.md → «Google Таблицаны қосу».
 */
var SHEET_NAME = 'Жауаптар';

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
    if (sh.getLastRow() === 0) {
      sh.appendRow(['Уақыты', 'Той', 'Аты-жөні', 'Жауабы', 'Адам саны', 'Тіл', 'Бет']);
      sh.getRange(1, 1, 1, 7).setFontWeight('bold');
      sh.setFrozenRows(1);
    }
    var p = (e && e.parameter) || {};
    sh.appendRow([new Date(), p.toy || '', String(p.name || '').slice(0, 120), p.answer || '',
                  Number(p.guests || 0), p.lang || '', p.page || '']);
    return ContentService.createTextOutput(JSON.stringify({ ok: true }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return ContentService.createTextOutput('Той шақыру: скрипт жұмыс істеп тұр ✓');
}
