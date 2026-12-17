/*
 * حساب مكافأة نهاية الخدمة حسب نظام العمل السعودي (المواد 84 و85 و87).
 * بدون مكتبات. يعمل في المتصفح (window.SahlaEOS) وفي Node (module.exports) للاختبارات.
 *
 * القواعد المطبقة:
 * - المادة 84: نصف أجر شهر عن كل سنة من السنوات الخمس الأولى، وأجر شهر عن كل سنة بعدها،
 *   على أساس آخر أجر، وأجزاء السنة بنسبتها.
 * - المادة 85 (الاستقالة): أقل من سنتين لا شيء، من سنتين حتى 5 سنوات الثلث،
 *   أكثر من 5 وأقل من 10 الثلثان، 10 سنوات فأكثر كاملة.
 * - المادة 87: المكافأة كاملة رغم ترك العمل إذا كان لقوة قاهرة خارجة عن إرادة العامل،
 *   أو للعاملة التي تنهي عقدها خلال 6 أشهر من الزواج أو 3 أشهر من الوضع.
 *
 * مدة الخدمة: من تاريخ المباشرة إلى آخر يوم عمل (يُحسب آخر يوم)، بالسنوات والأشهر والأيام،
 * ثم سنوات = س + ش/12 + ي/365.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.SahlaEOS = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var DAY = 86400000;

  var REASONS = {
    expiry:   { label: 'انتهاء مدة العقد', article: '84', kind: 'full' },
    employer: { label: 'إنهاء العقد من صاحب العمل', article: '84', kind: 'full' },
    resign:   { label: 'استقالة الموظف', article: '85', kind: 'resign' },
    force:    { label: 'ترك العمل لقوة قاهرة خارجة عن إرادة الموظف', article: '87', kind: 'full' },
    female:   { label: 'إنهاء العاملة عقدها خلال 6 أشهر من الزواج أو 3 أشهر من الوضع', article: '87', kind: 'full' }
  };

  function parseISO(s) {
    if (typeof s !== 'string') return null;
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
    if (!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3];
    var t = Date.UTC(y, mo - 1, d);
    var dt = new Date(t);
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) return null;
    return t;
  }

  // سنوات وأشهر وأيام بين تاريخين، مع احتساب آخر يوم عمل
  function serviceSpan(startISO, endISO) {
    var s = parseISO(startISO), e = parseISO(endISO);
    if (s === null || e === null) return null;
    if (e < s) return null;
    var a = new Date(s), b = new Date(e + DAY);
    var y = b.getUTCFullYear() - a.getUTCFullYear();
    var m = b.getUTCMonth() - a.getUTCMonth();
    var d = b.getUTCDate() - a.getUTCDate();
    if (d < 0) { m--; d += new Date(Date.UTC(b.getUTCFullYear(), b.getUTCMonth(), 0)).getUTCDate(); }
    if (m < 0) { y--; m += 12; }
    var days = Math.round((e - s) / DAY) + 1;
    return { y: y, m: m, d: d, days: days, years: y + m / 12 + d / 365 };
  }

  // نسبة الاستحقاق حسب السبب ومدة الخدمة
  function entitlement(reason, years) {
    var r = REASONS[reason];
    if (!r) return null;
    if (r.kind === 'full') {
      return { ratio: 1, key: 'full', article: r.article };
    }
    if (years < 2) return { ratio: 0, key: 'none', article: '85' };
    if (years <= 5) return { ratio: 1 / 3, key: 'third', article: '85' };
    if (years < 10) return { ratio: 2 / 3, key: 'twoThirds', article: '85' };
    return { ratio: 1, key: 'full', article: '85' };
  }

  function round2(n) { return Math.round(n * 100) / 100; }

  function toNum(v) {
    var n = typeof v === 'number' ? v : parseFloat(v);
    return isFinite(n) && n > 0 ? n : 0;
  }

  /**
   * input: { basic, allowances, start: 'YYYY-MM-DD', end: 'YYYY-MM-DD', reason }
   * يرجع { ok:false, error } أو تفاصيل الحساب.
   */
  function calculate(input) {
    input = input || {};
    var basic = toNum(input.basic);
    var allowances = toNum(input.allowances);
    if (!basic) return { ok: false, error: 'basic' };
    if (parseISO(input.start) === null || parseISO(input.end) === null) return { ok: false, error: 'dates' };
    var span = serviceSpan(input.start, input.end);
    if (!span) return { ok: false, error: 'order' };
    if (!REASONS[input.reason]) return { ok: false, error: 'reason' };

    var wage = basic + allowances;
    var years = span.years;
    var first5 = Math.min(years, 5);
    var after5 = Math.max(0, years - 5);
    var first5Amount = first5 * wage / 2;
    var after5Amount = after5 * wage;
    var full = first5Amount + after5Amount;
    var ent = entitlement(input.reason, years);
    var due = full * ent.ratio;

    return {
      ok: true,
      wage: round2(wage),
      span: span,
      years: years,
      first5: first5,
      after5: after5,
      first5Amount: round2(first5Amount),
      after5Amount: round2(after5Amount),
      full: round2(full),
      ratio: ent.ratio,
      ratioKey: ent.key,
      article: ent.article,
      reason: input.reason,
      due: round2(due)
    };
  }

  return { REASONS: REASONS, parseISO: parseISO, serviceSpan: serviceSpan, entitlement: entitlement, calculate: calculate };
});
