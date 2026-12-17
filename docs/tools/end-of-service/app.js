/* واجهة حاسبة مكافأة نهاية الخدمة — تعتمد على eos.js (window.SahlaEOS). بدون مكتبات. */
(function () {
  'use strict';
  var EOS = window.SahlaEOS;
  var $ = function (id) { return document.getElementById(id); };
  var fmt = function (n) { return n.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 2 }); };
  var money = function (n) { return '<span class="num">' + fmt(Math.round(n * 100) / 100) + '</span>'; };
  var pad = function (n) { return String(n).padStart(2, '0'); };
  var toText = function (iso) { if (!iso) return ''; var p = iso.split('-'); return p[2] + '/' + p[1] + '/' + p[0]; };

  // حقول تاريخ نصية بصيغة DD/MM/YYYY متزامنة مع منتقي التاريخ المخفي
  document.querySelectorAll('.dtext').forEach(function (t) {
    var pick = $(t.id.slice(0, -1));
    t.addEventListener('input', function () {
      var v = t.value
        .replace(/[\u0660-\u0669]/g, function (c) { return c.charCodeAt(0) - 0x660; })
        .replace(/[\u06F0-\u06F9]/g, function (c) { return c.charCodeAt(0) - 0x6F0; })
        .replace(/[^0-9]/g, '').slice(0, 8);
      if (v.length > 4) v = v.slice(0, 2) + '/' + v.slice(2, 4) + '/' + v.slice(4);
      else if (v.length > 2) v = v.slice(0, 2) + '/' + v.slice(2);
      t.value = v;
      var m = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(v), iso = '';
      if (m) { var cand = m[3] + '-' + m[2] + '-' + m[1]; if (+m[3] > 1900 && EOS.parseISO(cand) !== null) iso = cand; }
      pick.value = iso;
    });
    pick.addEventListener('change', function () { t.value = toText(pick.value); calc(); });
  });
  document.querySelectorAll('.dcal').forEach(function (b) {
    b.addEventListener('click', function () { var p = $(b.dataset.for); try { p.showPicker(); } catch (e) { p.focus(); p.click(); } });
  });
  // اليوم كقيمة افتراضية لآخر يوم عمل
  try { var now = new Date(); $('end').value = now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate()); $('endT').value = toText($('end').value); } catch (e) {}

  var HINTS = {
    employer: 'إنهاء العقد من صاحب العمل (لغير الحالات الواردة في المادة 80) = المكافأة كاملة.',
    expiry: 'انتهاء مدة العقد المحدد ليس استقالة = المكافأة كاملة.',
    resign: 'الاستقالة: نسبة من المكافأة حسب مدة الخدمة (المادة 85).',
    force: 'ترك العمل لقوة قاهرة خارجة عن إرادة الموظف = المكافأة كاملة (المادة 87).',
    female: 'خلال 6 أشهر من عقد الزواج أو 3 أشهر من الوضع = المكافأة كاملة (المادة 87).'
  };

  function plural(n, one, two, few, many) {
    if (n === 1) return one;
    if (n === 2) return two;
    return n + (n <= 10 ? ' ' + few : ' ' + many);
  }
  function spanText(s) {
    var parts = [];
    if (s.y) parts.push(plural(s.y, 'سنة', 'سنتان', 'سنوات', 'سنة'));
    if (s.m) parts.push(plural(s.m, 'شهر', 'شهران', 'أشهر', 'شهراً'));
    if (s.d) parts.push(plural(s.d, 'يوم', 'يومان', 'أيام', 'يوماً'));
    return parts.join(' و') || '0';
  }
  var yrs = function (n) { return '<span class="num">' + fmt(Math.round(n * 10000) / 10000) + '</span>'; };

  function ratioStep(r) {
    if (r.reason === 'resign') {
      if (r.ratioKey === 'none') return 'استقالة قبل إكمال سنتين: لا يستحق مكافأة (المادة 85).';
      if (r.ratioKey === 'third') return 'استقالة بعد سنتين وحتى 5 سنوات: ثلث المكافأة (المادة 85).';
      if (r.ratioKey === 'twoThirds') return 'استقالة بعد أكثر من 5 سنوات وقبل 10: ثلثا المكافأة (المادة 85).';
      return 'استقالة بعد 10 سنوات أو أكثر: المكافأة كاملة (المادة 85).';
    }
    if (r.article === '87') return 'حالة من المادة 87: المكافأة كاملة بدون تخفيض.';
    return 'انتهاء العلاقة بغير استقالة: المكافأة كاملة (المادة 84).';
  }
  var RATIO_TXT = { full: 'كاملة', none: 'لا شيء', third: 'الثلث', twoThirds: 'الثلثان' };

  function calc() {
    var reason = $('reason').value;
    $('reasonHint').textContent = HINTS[reason] || '';
    $('err').textContent = '';
    var res = $('res');
    var r = EOS.calculate({ basic: $('basic').value, allowances: $('allow').value, start: $('start').value, end: $('end').value, reason: reason });
    if (!r.ok) {
      if (r.error === 'order') { $('err').textContent = 'آخر يوم عمل لازم يكون بعد تاريخ المباشرة.'; res.innerHTML = '<p class="empty">صحّح التواريخ لعرض النتيجة.</p>'; return; }
      res.innerHTML = '<p class="empty">أدخل الراتب الأساسي وتاريخ المباشرة وآخر يوم عمل، والنتيجة مع طريقة الحساب تظهر هنا مباشرة.</p>';
      return;
    }
    var half = r.wage / 2;
    var steps = [
      '<li><span><b>مدة الخدمة:</b> ' + spanText(r.span) + '<span class="calcline">بالسنوات: ' + yrs(r.years) + ' (كل شهر ÷ 12، وكل يوم ÷ 365)</span></span></li>',
      '<li><span><b>الأجر المعتمد:</b> الأساسي + البدلات<span class="calcline">= ' + money(r.wage) + ' ريال</span></span></li>',
      '<li><span><b>أول 5 سنوات (نصف شهر لكل سنة):</b><span class="calcline">' + yrs(r.first5) + ' × ' + money(half) + ' = ' + money(r.first5Amount) + ' ريال</span></span></li>'
    ];
    if (r.after5 > 0) {
      steps.push('<li><span><b>ما بعد 5 سنوات (شهر لكل سنة):</b><span class="calcline">' + yrs(r.after5) + ' × ' + money(r.wage) + ' = ' + money(r.after5Amount) + ' ريال</span></span></li>');
    }
    steps.push('<li><span><b>المكافأة الكاملة (المادة 84):</b><span class="calcline">= ' + money(r.full) + ' ريال</span></span></li>');
    var ratioLine = r.ratio === 1 ? money(r.full) + ' × 1' : r.ratio === 0 ? money(r.full) + ' × 0' : money(r.full) + ' × ' + (r.ratioKey === 'third' ? '⅓' : '⅔');
    steps.push('<li><span><b>سبب الانتهاء:</b> ' + ratioStep(r) + '<span class="calcline">' + ratioLine + ' = ' + money(r.due) + ' ريال</span></span></li>');

    res.innerHTML =
      '<div class="big"><span>المكافأة المستحقة</span><b>' + money(r.due) + ' <small>ريال</small></b></div>' +
      '<div class="rows">' +
        '<div><span>المكافأة الكاملة</span><b>' + money(r.full) + ' ريال</b></div>' +
        '<div><span>نسبة الاستحقاق</span><b>' + RATIO_TXT[r.ratioKey] + '</b></div>' +
      '</div>' +
      '<h3 style="font-size:18px">طريقة الحساب خطوة بخطوة</h3>' +
      '<ol class="steps-out">' + steps.join('') + '</ol>' +
      '<p class="hint">النتيجة تقديرية للاسترشاد حسب نظام العمل للقطاع الخاص.</p>';
  }
  $('f').addEventListener('input', calc);
  $('f').addEventListener('change', calc);
  $('f').addEventListener('submit', function (ev) { ev.preventDefault(); calc(); });
  calc();
})();
