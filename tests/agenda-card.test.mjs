import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';

// Regeln der Karte „Termine & To-dos“ – gleiche Fälle wie AgendaCardTest.kt in der App
globalThis.window = {};
globalThis.customElements = { get: () => false, define: () => {} };
globalThis.HTMLElement = class {};
new Function(readFileSync(new URL('../custom_components/hapanel/frontend/hapanel-agenda-card.js', import.meta.url), 'utf8'))();
const A = window.__hapanelAgenda;
const now = Date.parse('2026-12-24T10:00:00Z');
const H = 3600000;
function ev(s, e, d = '') {
  return { kind: 'event', start: now + s * H, end: now + e * H, description: d, entity: 'calendar.a' };
}
function todo(due, status = 'needs_action') {
  return { kind: 'todo', start: due === null ? null : now + due * H, end: due === null ? null : now + due * H, status, description: '' };
}

test('duration', () => {
  assert.equal(A.parseDuration('1d 2h'), 1560);
  assert.equal(A.parseDuration('01:30'), 90);
  assert.equal(A.parseDuration({ hours: 1 }), 60);
  assert.equal(A.parseDuration('2std'), 120);
  assert.equal(A.parseDuration('1t'), 1440);
  assert.equal(A.parseDuration(45), 45);
});

test('tag', () => {
  const t = A.parseTag('Bring Müll\n[anzeige -12h +1h]');
  assert.equal(t.before, 720);
  assert.equal(t.after, 60);
  assert.equal(t.rest, 'Bring Müll');
  assert.equal(A.parseTag('[show always]').always, true);
});

test('events', () => {
  const cfg = A.normalizeConfig({ calendars: ['calendar.a'], show_before: { hours: 1 } });
  const v = A.visibleItems([ev(0.5, 1), ev(2, 3), ev(-2, -0.5), ev(13, 14, '[anzeige -1d]')], [], cfg, now);
  assert.deepEqual(v.map((x) => x.start), [now + 0.5 * H, now + 13 * H]);
  assert.equal(A.nextChange([ev(2, 3)], [], cfg, now), now + H);
});

test('until start', () => {
  const cfg = A.normalizeConfig({ until: 'start', show_after: '30m' });
  assert.equal(A.visibleItems([ev(-0.25, 2)], [], cfg, now).length, 1);
  assert.equal(A.visibleItems([ev(-1, 2)], [], cfg, now).length, 0);
});

test('todos', () => {
  const list = [todo(null), todo(-5), todo(5), todo(0.5, 'completed')];
  let v = A.visibleItems([], list, A.normalizeConfig({}), now);
  assert.equal(v.length, 1);
  assert.ok(v[0].overdue);
  v = A.visibleItems([], list, A.normalizeConfig({ todo_without_due: 'show', keep_overdue: false }), now);
  assert.equal(v.length, 1);
  assert.equal(v[0].start, null);
});
