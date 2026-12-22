/*
 * حسبة مكافأة نهاية الخدمة لصفحة /end-of-service/ (المواد 84 و85 و87 من نظام العمل).
 * نفس معادلات الصفحة بدون تغيير، منقولة لملف مستقل عشان تنختبر (tests/end-of-service.test.js).
 * بدون مكتبات. في المتصفح: window.SahlaEOS، وفي Node: module.exports.
 *
 * - مدة الخدمة: من تاريخ المباشرة إلى آخر يوم عمل (يُحسب آخر يوم) ناقص أيام الغياب بدون أجر.
 *   السنوات = السنوات الكاملة + أيام السنة الجارية ÷ عدد أيامها (365 أو 366)، مثل برنامج سهلة HR بالضبط.
 * - المادة 84: نصف أجر شهر عن كل سنة من أول 5 سنوات، وأجر شهر عن كل سنة بعدها، على آخر أجر.
 * - المادة 85 (استقالة): أقل من سنتين لا شيء، سنتين حتى 5 الثلث، أكثر من 5 وأقل من 10 الثلثان، 10 فأكثر كاملة.
 * - المادة 87 وباقي الحالات غير الاستقالة: كاملة. الفصل وفق المادة 80: لا شيء.
 * - تعويض الإجازات (المادة 111): الأيام × الأجر الشهري ÷ 30.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.SahlaEOS = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  var DAY = 86400000;

  // 'YYYY-MM-DD' → وقت UTC، أو null إذا التاريخ فاضي أو غير صحيح
  function parse(s) {
    if (!s) return null;
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
    if (!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3], t = Date.UTC(y, mo - 1, d), dt = new Date(t);
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) return null;
    return t;
  }

  // سنوات وأشهر وأيام الخدمة (آخر يوم محسوب)
  function span(start, end) {
    var a = new Date(start), b = new Date(end + DAY);
    var y = b.getUTCFullYear() - a.getUTCFullYear(), m = b.getUTCMonth() - a.getUTCMonth(), d = b.getUTCDate() - a.getUTCDate();
    if (d < 0) { m--; d += new Date(Date.UTC(b.getUTCFullYear(), b.getUTCMonth(), 0)).getUTCDate(); }
    if (m < 0) { y--; m += 12; }
    return { y: y, m: m, d: d };
  }

  // نفس اليوم بعد n سنة (29 فبراير يصير 1 مارس في السنة العادية)
  function addYears(t, n) {
    var d = new Date(t);
    return Date.UTC(d.getUTCFullYear() + n, d.getUTCMonth(), d.getUTCDate());
  }
  function serviceYears(start, end, excl) {
    var x = end + DAY - excl * DAY, n = 0;
    if (x <= start) return 0;
    while (addYears(start, n + 1) <= x) n++;
    var a = addYears(start, n), b = addYears(start, n + 1);
    return n + (x - a) / (b - a);
  }

  function pos(v) { var n = typeof v === 'number' ? v : parseFloat(v); return isFinite(n) && n > 0 ? n : 0; }

  // نسبة الاستحقاق حسب سبب الانتهاء ومدة الخدمة
  function ratioFor(reason, years) {
    if (reason === 'none') return 0;
    if (reason === 'resign') {
      if (years < 2) return 0;
      if (years <= 5) return 1 / 3;
      if (years < 10) return 2 / 3;
      return 1;
    }
    return 1;
  }

  /**
   * input: { start, end ('YYYY-MM-DD'), basic, housing, transport, other, excl, leave, reason }
   * reason: full | full2 | resign | full3 | full4 | full5 | full6 | none (نفس قيم قائمة الصفحة)
   */
  function calculate(input) {
    input = input || {};
    var s = parse(input.start), e = parse(input.end), basic = pos(input.basic);
    if (s === null || e === null || !basic) return { ok: false, error: 'missing' };
    if (e < s) return { ok: false, error: 'order' };
    var wage = basic + pos(input.housing) + pos(input.transport) + pos(input.other);
    var sp = span(s, e);
    var excl = Math.floor(pos(input.excl));
    var years = serviceYears(s, e, excl);
    var y5 = Math.min(years, 5), yRest = Math.max(0, years - 5);
    var full = (y5 * 0.5 + yRest) * wage;
    var ratio = ratioFor(input.reason, years);
    var due = full * ratio;
    var leaveDays = pos(input.leave);
    var leaveAmt = leaveDays * wage / 30;
    return {
      ok: true, start: s, end: e, span: sp, excl: excl, years: years, wage: wage,
      y5: y5, yRest: yRest, first5Amount: y5 * 0.5 * wage, after5Amount: yRest * wage,
      full: full, ratio: ratio, due: due, leaveDays: leaveDays, leaveAmt: leaveAmt, total: due + leaveAmt
    };
  }

  return { parse: parse, span: span, serviceYears: serviceYears, ratioFor: ratioFor, calculate: calculate };
});
