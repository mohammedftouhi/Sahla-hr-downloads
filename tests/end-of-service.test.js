// اختبارات حاسبة مكافأة نهاية الخدمة في صفحة /end-of-service/ — تشغيل: node --test (من جذر المستودع)
// تختبر docs/end-of-service/eos-calc.js، وهو نفس الملف اللي تستخدمه الصفحة.
// بدون مكتبات: node:test و node:assert فقط.
// قيم السبب نفس قائمة الصفحة: full انتهاء العقد، full2 إنهاء من صاحب العمل، resign استقالة،
// full4 قوة قاهرة (م 87)، full5 العاملة بعد الزواج أو الوضع (م 87)، none فصل وفق المادة 80.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const EOS = require(path.join(__dirname, '..', 'docs', 'end-of-service', 'eos-calc.js'));

const close = (actual, expected, msg) =>
  assert.ok(Math.abs(actual - expected) < 0.01, `${msg || ''} expected ${expected}, got ${actual}`);

test('مدة الخدمة تحسب آخر يوم عمل', () => {
  const s = EOS.span(EOS.parse('2020-01-01'), EOS.parse('2022-12-31'));
  assert.deepEqual([s.y, s.m, s.d], [3, 0, 0]);
  close(EOS.calculate({ basic: 1000, start: '2020-01-01', end: '2022-12-31', reason: 'full' }).years, 3);
  const h = EOS.span(EOS.parse('2020-01-01'), EOS.parse('2023-06-30'));
  assert.deepEqual([h.y, h.m, h.d], [3, 6, 0]);
  close(EOS.calculate({ basic: 1000, start: '2020-01-01', end: '2023-06-30', reason: 'full' }).years, 3 + 181 / 365); // 1 يناير إلى 30 يونيو = 181 يوم، مثل البرنامج
  const d = EOS.span(EOS.parse('2024-03-10'), EOS.parse('2024-03-24'));
  assert.deepEqual([d.y, d.m, d.d], [0, 0, 15]);
});

test('المادة 84: إنهاء من صاحب العمل بعد 3 سنوات، أجر 5,000 = 7,500', () => {
  const r = EOS.calculate({ basic: 4000, housing: 1000, start: '2021-01-01', end: '2023-12-31', reason: 'full2' });
  assert.equal(r.ok, true);
  assert.equal(r.wage, 5000);
  close(r.full, 7500);
  close(r.due, 7500);
  assert.equal(r.ratio, 1);
});

test('المادة 84: انتهاء العقد بعد 12 سنة، أجر 10,000 = 95,000', () => {
  const r = EOS.calculate({ basic: 10000, start: '2012-01-01', end: '2023-12-31', reason: 'full' });
  close(r.first5Amount, 25000);
  close(r.after5Amount, 70000);
  close(r.due, 95000);
});

test('المادة 84: أجزاء السنة بنسبتها (3 سنوات و181 يوم، أجر 6,000)', () => {
  const r = EOS.calculate({ basic: 6000, start: '2020-01-01', end: '2023-06-30', reason: 'full' });
  close(r.due, (3 + 181 / 365) * 0.5 * 6000);
});

test('المادة 85: استقالة قبل سنتين = لا شيء', () => {
  const r = EOS.calculate({ basic: 6000, start: '2022-01-01', end: '2023-06-30', reason: 'resign' });
  close(r.full, (1 + 181 / 365) * 0.5 * 6000);
  assert.equal(r.ratio, 0);
  close(r.due, 0);
});

test('المادة 85: استقالة عند سنتين بالضبط = الثلث', () => {
  const r = EOS.calculate({ basic: 4000, start: '2022-01-01', end: '2023-12-31', reason: 'resign' });
  close(r.full, 4000);
  close(r.ratio, 1 / 3);
  close(r.due, 1333.33);
});

test('المادة 85: استقالة عند 5 سنوات بالضبط = الثلث', () => {
  const r = EOS.calculate({ basic: 4000, start: '2019-01-01', end: '2023-12-31', reason: 'resign' });
  close(r.full, 10000);
  close(r.ratio, 1 / 3);
  close(r.due, 3333.33);
});

test('المادة 85: استقالة بعد 7 سنوات، أجر 6,000 = ثلثا 27,000 = 18,000', () => {
  const r = EOS.calculate({ basic: 5000, transport: 1000, start: '2017-01-01', end: '2023-12-31', reason: 'resign' });
  close(r.full, 27000);
  close(r.ratio, 2 / 3);
  close(r.due, 18000);
});

test('المادة 85: استقالة عند 10 سنوات = كاملة', () => {
  const r = EOS.calculate({ basic: 8000, start: '2014-01-01', end: '2023-12-31', reason: 'resign' });
  close(r.full, 60000);
  assert.equal(r.ratio, 1);
  close(r.due, 60000);
});

test('المادة 85: يوم واحد قبل 10 سنوات = الثلثان', () => {
  const r = EOS.calculate({ basic: 8000, start: '2014-01-01', end: '2023-12-30', reason: 'resign' });
  close(r.ratio, 2 / 3);
});

test('المادة 87: العاملة بعد الزواج أو الوضع تستحق كاملة حتى قبل سنتين', () => {
  const r = EOS.calculate({ basic: 6000, start: '2023-01-01', end: '2023-12-31', reason: 'full5' });
  assert.equal(r.ratio, 1);
  close(r.due, 3000);
});

test('المادة 87: ترك العمل لقوة قاهرة = كاملة', () => {
  const r = EOS.calculate({ basic: 5000, start: '2021-01-01', end: '2023-12-31', reason: 'full4' });
  assert.equal(r.ratio, 1);
  close(r.due, 7500);
});

test('أخطاء الإدخال', () => {
  assert.equal(EOS.calculate({ basic: 0, start: '2020-01-01', end: '2021-01-01', reason: 'full' }).error, 'missing');
  assert.equal(EOS.calculate({ basic: 5000, start: '2021-01-01', end: '2020-01-01', reason: 'full' }).error, 'order');
  assert.equal(EOS.calculate({ basic: 5000, start: '2021-02-30', end: '2022-01-01', reason: 'full' }).error, 'missing');
  assert.equal(EOS.calculate({ basic: 5000, start: '', end: '2022-01-01', reason: 'full' }).error, 'missing');
});
