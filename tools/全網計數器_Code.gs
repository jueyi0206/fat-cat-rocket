/** @OnlyCurrentDoc */   // 只要求存取「這一個」試算表，不碰你其他的試算表
// 胖毛飛彈：全網總發射次數（Google Apps Script 網頁應用程式）
// 數字存在這個試算表第一個工作表的 A1 格。
//   GET 網址（不帶參數）     → {"count": 目前總次數}
//   GET 網址?action=add      → A1 +1，回傳 {"count": 加完的總次數}
// 多人同時 +1 時用 LockService 排隊，數字不會互相覆蓋；排太久（10 秒）就回 {"error":"busy"}，遊戲那邊當作沒加到。
// 改了這份程式要重新部署：部署 → 管理部署作業 → 鉛筆 → 版本選「新版本」→ 部署（網址不變）。

function doGet(e) {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  var cell = sheet.getRange('A1');
  var add = e && e.parameter && e.parameter.action === 'add';
  if (!add) return json_({ count: Number(cell.getValue()) || 0 });

  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    var count = (Number(cell.getValue()) || 0) + 1;
    cell.setValue(count);
    SpreadsheetApp.flush();
    return json_({ count: count });
  } catch (err) {
    return json_({ error: 'busy' });
  } finally {
    lock.releaseLock();
  }
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
