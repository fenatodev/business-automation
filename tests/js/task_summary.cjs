const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const source = fs.readFileSync('app/operator_ui/app.js', 'utf8');
const stateStart = source.indexOf('  let taskSummaryRefreshVersion = 0;');
const refreshStart = source.indexOf('  async function refreshTaskSummary()', stateStart);
const refreshEnd = source.indexOf('  async function refreshTasks()', refreshStart);
assert(stateStart >= 0 && refreshStart > stateStart && refreshEnd > refreshStart,
  'task summary refresh function must exist before task list refresh');

const ids = [
  'task-summary', 'task-summary-status', 'task-summary-retry',
  'task-summary-updated',
  'task-summary-queued', 'task-summary-running', 'task-summary-succeeded',
  'task-summary-failed', 'task-summary-overdue', 'task-summary-expired',
];
const elements = new Map(ids.map(id => [id, {
  hidden: false,
  textContent: '',
  attributes: {},
  setAttribute(name, value) { this.attributes[name] = value; },
}]));
const requests = [];
let response = {
  queued: 4,
  running: 2,
  succeeded: 8,
  failed: 1,
  overdue_queued: 3,
  expired_running: 1,
  payload: 'must not be rendered',
};
let shouldFail = false;
const fixedNow = '2026-12-10T12:34:56.000Z';
let clockTick = 0;
const FixedDate = class extends Date {
  constructor(...args) {
    super(...(args.length ? args : [Date.parse(fixedNow) + clockTick++ * 1000]));
  }
};
const context = vm.createContext({
  bearer: 'synthetic-token',
  Date: FixedDate,
  $: id => {
    assert(elements.has(id), `Missing summary element: ${id}`);
    return elements.get(id);
  },
  taskApi: async path => {
    requests.push(path);
    assert.equal(path, '/internal-tasks/summary');
    if (shouldFail) throw new Error('private backend detail');
    return response;
  },
});

vm.runInContext(source.slice(stateStart, refreshEnd) +
  '\nglobalThis.testRefreshTaskSummary = refreshTaskSummary; globalThis.testResetTaskSummary = resetTaskSummary;', context);

(async () => {
  assert.equal(await context.testRefreshTaskSummary(), true);
  assert.deepEqual(requests, ['/internal-tasks/summary']);
  assert.equal(elements.get('task-summary-queued').textContent, '4');
  assert.equal(elements.get('task-summary-running').textContent, '2');
  assert.equal(elements.get('task-summary-succeeded').textContent, '8');
  assert.equal(elements.get('task-summary-failed').textContent, '1');
  assert.equal(elements.get('task-summary-overdue').textContent, '3');
  assert.equal(elements.get('task-summary-expired').textContent, '1');
  assert.equal(elements.get('task-summary-updated').dateTime, fixedNow);
  assert.notEqual(elements.get('task-summary-updated').textContent, 'ainda não disponível');
  assert.equal(elements.get('task-summary-status').textContent, '');
  assert.equal(elements.get('task-summary-retry').hidden, true);
  assert.equal(elements.get('task-summary').attributes['aria-busy'], 'false');

  shouldFail = true;
  assert.equal(await context.testRefreshTaskSummary(), false);
  assert.match(elements.get('task-summary-status').textContent, /Não foi possível/);
  assert.equal(elements.get('task-summary-retry').hidden, false);
  assert(!elements.get('task-summary-status').textContent.includes('private'));
  assert.equal(elements.get('task-summary-updated').dateTime, fixedNow);
  assert.equal(elements.get('task-summary-queued').textContent, '4');

  shouldFail = false;
  response = {...response, overdue_queued: -1};
  assert.equal(await context.testRefreshTaskSummary(), false);
  assert.match(elements.get('task-summary-status').textContent, /Não foi possível/);
  assert.equal(elements.get('task-summary-retry').hidden, false);
  assert.equal(elements.get('task-summary-overdue').textContent, '3');
  assert.equal(elements.get('task-summary-updated').dateTime, fixedNow);

  context.testResetTaskSummary();
  for (const id of ids.slice(4)) assert.equal(elements.get(id).textContent, '—');
  assert.equal(elements.get('task-summary-updated').dateTime, '');
  assert.equal(elements.get('task-summary-updated').textContent, 'ainda não disponível');
  assert.equal(elements.get('task-summary-status').textContent, 'Resumo indisponível.');
  assert.equal(elements.get('task-summary-retry').hidden, true);
  assert.equal(elements.get('task-summary').attributes['aria-busy'], 'false');

  const pending = [];
  context.taskApi = path => new Promise(resolve => pending.push(resolve));
  const previousSessionRequest = context.testRefreshTaskSummary();
  context.bearer = null;
  context.testResetTaskSummary();
  context.bearer = 'next-synthetic-token';
  const currentSessionRequest = context.testRefreshTaskSummary();
  const currentSummary = {...response, queued: 7, overdue_queued: 3};
  pending[1](currentSummary);
  assert.equal(await currentSessionRequest, true);
  const currentUpdatedAt = elements.get('task-summary-updated').dateTime;
  assert.notEqual(currentUpdatedAt, fixedNow);
  pending[0]({...response, queued: 99});
  assert.equal(await previousSessionRequest, false);
  assert.equal(elements.get('task-summary-queued').textContent, '7');
  assert.equal(elements.get('task-summary-updated').dateTime, currentUpdatedAt);
  assert.equal(elements.get('task-summary-status').textContent, '');

  console.log('PASS internal task summary: freshness, failure retention, stale response, and reset');
})().catch(error => {console.error(error); process.exitCode = 1;});