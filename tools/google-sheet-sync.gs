/**
 * Showband — Google Cədvəl ⇄ sayt bazası (oyun.showbandgroup.az)
 * 1) Bu kodu Apps Script-ə yapışdırın → Save.
 * 2) Cədvəli yeniləyin (F5) → yuxarıda «Showband» menyusu → «Bazaya qoş» → admin PIN-i yazın → icazə verin.
 * Sonra cədvəl hər dəqiqə özü sinxron olur. Sütunların yerini dəyişməyin.
 */
const API = 'https://oyun.showbandgroup.az/sheet';
const H = ['Ad', 'Telefon', 'Növ', 'Tarix', 'Qeyd', 'Mənbə', 'Əlavə olunub'];

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Showband').addItem('Bazaya qoş', 'connect').addItem('İndi sinxron et', 'sync').addToUi();
}

function connect() {
  const ui = SpreadsheetApp.getUi();
  const r = ui.prompt('Showband bazası', 'Admin PIN-i yazın (yalnız ilk qoşulma üçün):', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  const sh = sheet_();
  sh.getRange('B:B').setNumberFormat('@');               // telefon mətn kimi qalsın
  sh.getRange(1, 1, 1, H.length).setValues([H]).setFontWeight('bold').setBackground('#f3e6c4');
  sh.setFrozenRows(1);
  const res = call_(r.getResponseText().trim());
  if (res.code !== 200) { ui.alert('Qoşulmadı: ' + (res.code === 403 ? 'PIN səhvdir və ya baza başqa cədvələ qoşulub' : res.code)); return; }
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('sync').timeBased().everyMinutes(1).create();
  apply_(res.data);
  ui.alert('Hazırdır ✅ Cədvəl hər dəqiqə bazaya sinxron olunacaq.');
}

function sheet_() { return SpreadsheetApp.getActive().getSheets()[0]; }

function token_() {
  const p = PropertiesService.getScriptProperties();
  let t = p.getProperty('tok');
  if (!t) { t = Utilities.getUuid() + Utilities.getUuid(); p.setProperty('tok', t); }
  return t;
}

function rows_() {
  const sh = sheet_(), n = sh.getLastRow();
  const v = n > 1 ? sh.getRange(2, 1, n - 1, H.length).getDisplayValues() : [];
  return v.filter(r => String(r[1]).trim()).map(r => ({ name: r[0], phone: r[1], type: r[2], date: r[3], note: r[4], src: r[5] }));
}

function call_(pin) {
  const body = { token: token_(), rows: rows_() };
  if (pin) body.pin = pin;
  const res = UrlFetchApp.fetch(API, { method: 'post', contentType: 'application/json', payload: JSON.stringify(body), muteHttpExceptions: true });
  let data = {}; try { data = JSON.parse(res.getContentText()); } catch (e) {}
  return { code: res.getResponseCode(), data: data };
}

function apply_(d) {
  if (!d || !d.add || !d.add.length) return;
  const sh = sheet_(), start = sh.getLastRow() + 1;
  sh.getRange(start, 2, d.add.length, 1).setNumberFormat('@');
  sh.getRange(start, 1, d.add.length, H.length).setValues(d.add.map(a => [a.name, a.phone, a.type, a.date, a.note, a.src, a.at]));
}

function sync() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  try {
    const res = call_();
    if (res.code !== 200) { console.log('Xəta: ' + res.code + ' ' + JSON.stringify(res.data)); return; }
    apply_(res.data);
  } finally { lock.releaseLock(); }
}
