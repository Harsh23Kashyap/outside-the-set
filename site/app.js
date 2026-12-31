'use strict';
const $ = id => document.getElementById(id);
const arms = ['unsafe', 'verify_all', 'all_negative', 'candidate_negative'];
const names = ['Trust static output', 'Verify positives', 'Cache all negatives', 'Cache false positives'];
const format = number => number.toLocaleString('en-US');
let data, ratio = 4, seed = 3, position = 0, timer = null;
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const narrow = matchMedia('(max-width: 650px)');

function selected() {
  return data.records.find(record => record.ratio === ratio && record.seed === seed && record.unseen === Number($('unseen').value) && record.hot === Number($('hot').value));
}
function stop() {
  clearInterval(timer);
  timer = null;
  $('play').textContent = 'Play prefix';
}
function noteKey() {
  const record = selected();
  return `outside-the-set:${record.configuration}:${record.stream}`;
}
function readNote() {
  try {
    $('note').value = localStorage.getItem(noteKey()) || '';
    $('note-status').textContent = 'Notes stay on this browser. Export includes the selected saved case.';
  } catch {
    $('note').value = '';
    $('note-status').textContent = 'Browser storage is unavailable. You can still export a note.';
  }
}
function choose(field, value) {
  stop();
  if (field === 'ratio') ratio = value;
  else seed = value;
  position = 0;
  render();
}
function segments(id, values, field) {
  for (const value of values) {
    const button = document.createElement('button');
    button.textContent = value;
    button.dataset.value = value;
    button.addEventListener('click', () => choose(field, value));
    $(id).append(button);
  }
}
function render() {
  for (const [id, value] of [['ratios', ratio], ['seeds', seed]]) {
    for (const button of $(id).children) button.setAttribute('aria-pressed', String(Number(button.dataset.value) === value));
  }
  const record = selected();
  $('comparison').replaceChildren();
  arms.forEach((arm, index) => {
    const metrics = record.metrics[arm];
    const block = document.createElement('div');
    block.className = 'policy';
    const title = document.createElement('h3');
    title.textContent = names[index];
    const count = document.createElement('strong');
    count.textContent = format(metrics.probes);
    const description = document.createElement('p');
    description.textContent = `backend probes · ${format(metrics.errors)} errors`;
    const hits = document.createElement('p');
    hits.textContent = `${format(metrics.hits)} cache hits / 20,000 queries`;
    block.append(title, count, description, hits);
    $('comparison').append(block);
  });
  readNote();
  renderEvent();
}
function announceQuery(prefix = '') {
  const count = selected().events.length;
  $('replay-announcement').textContent = `${prefix}Query ${position + 1} of ${count}. ${$('event-description').textContent}`;
}
function renderEvent(announce = true) {
  const record = selected();
  const event = record.events[position];
  const policyIndex = Number($('arm').value);
  const [answer, cached, probe, cacheSize, cumulative] = event[4 + policyIndex];
  $('step').value = position;
  $('step').setAttribute('aria-valuetext', `Query ${position + 1} of ${record.events.length}`);
  $('step-label').textContent = `${position + 1} / ${record.events.length}`;
  $('previous').disabled = position === 0;
  $('next').disabled = position === record.events.length - 1;
  $('query-key').textContent = event[0];
  $('cache-label').textContent = policyIndex < 2 ? 'not used' : cached ? 'HIT' : 'miss';
  $('filter-label').textContent = cached ? 'skipped' : event[2] ? 'YES' : 'NO';
  $('oracle-label').textContent = probe ? event[3] ? 'PRESENT' : 'ABSENT' : 'not queried';
  $('answer-label').textContent = answer ? 'YES' : 'NO';
  for (const id of ['query', 'cache', 'filter', 'oracle', 'answer']) $('node-' + id).removeAttribute('class');
  $('node-query').setAttribute('class', 'active');
  $('node-cache').setAttribute('class', policyIndex < 2 ? 'inactive' : cached ? 'active' : '');
  $('node-filter').setAttribute('class', cached ? 'inactive' : 'active');
  $('node-oracle').setAttribute('class', probe ? 'active' : 'inactive');
  $('node-answer').setAttribute('class', answer === event[3] ? 'active' : 'wrong');
  const origin = {positive: 'A positive key', known: 'A known negative key', unseen: 'A negative key outside the construction universe'}[event[1]];
  const action = cached ? 'The negative cache answers without a filter or backend lookup.' : probe ? `The filter says yes; verification finds the key ${event[3] ? 'present' : 'absent'}.` : `The static filter says ${event[2] ? 'yes' : 'no'}; no backend lookup is made.`;
  $('event-description').textContent = `${origin}. ${action} ${answer === event[3] ? 'Correct answer.' : 'Wrong answer.'}`;
  if (announce) announceQuery();
  $('prefix-note').textContent = `Prefix only: query ${position + 1} of 160 saved events. This policy has made ${cumulative} backend probes so far; cache occupancy ${cacheSize} / 256. Totals above cover all 20,000 queries.`;
}
function routeLayout() {
  const mobile = narrow.matches;
  $('route').setAttribute('viewBox', mobile ? '0 0 250 520' : '0 0 900 150');
  const x = [5, 190, 375, 560, 745];
  ['query', 'cache', 'filter', 'oracle', 'answer'].forEach((id, index) => {
    const node = $('node-' + id);
    if (mobile) node.setAttribute('transform', `translate(${50 - x[index]},${index * 100 - 15})`);
    else node.removeAttribute('transform');
  });
  document.querySelector('.wire').setAttribute('d', mobile ? 'M125 60 V460' : 'M140 72 H760');
}
function renderWorkloads() {
  $('workloads').replaceChildren();
  for (const unseen of [.25, .75]) for (const hot of [0, .9]) {
    const records = data.records.filter(record => record.unseen === unseen && record.hot === hot);
    const totals = ['verify_all', 'all_negative', 'candidate_negative'].map(arm => records.reduce((sum, record) => sum + record.metrics[arm].probes, 0));
    const row = document.createElement('tr');
    for (const text of [`${unseen * 100}%`, `${hot * 100}%`, ...totals.map(format), format(totals[1] - totals[2])]) {
      const cell = document.createElement('td');
      cell.textContent = text;
      row.append(cell);
    }
    $('workloads').append(row);
  }
}
async function load() {
  $('retry').hidden = true;
  $('loading').textContent = 'Loading saved results…';
  try {
    const response = await fetch('data.json');
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    data = await response.json();
    if (data.records.length !== 48 || data.records.some(record => record.events.length !== 160)) throw new Error('Incomplete saved projection');
    render();
    renderWorkloads();
    $('loaded').hidden = false;
    $('loading').textContent = '48 executed streams loaded. Choose a workload to inspect.';
  } catch (error) {
    $('loading').textContent = `Saved data could not load (${error.message}). Retry or open the evidence on GitHub.`;
    $('retry').hidden = false;
  }
}
segments('ratios', [2, 4, 8, 16], 'ratio');
segments('seeds', [3, 13, 53], 'seed');
for (const id of ['unseen', 'hot']) $(id).addEventListener('change', () => { stop(); position = 0; if (data) render(); });
$('arm').addEventListener('change', () => { stop(); if (data) renderEvent(); });
$('step').addEventListener('input', () => { stop(); position = Number($('step').value); renderEvent(); });
$('previous').addEventListener('click', () => { stop(); position = Math.max(0, position - 1); renderEvent(); });
$('next').addEventListener('click', () => { stop(); position = Math.min(159, position + 1); renderEvent(); });
$('play').addEventListener('click', () => {
  if (timer) {
    stop();
    announceQuery('Playback paused. ');
    return;
  }
  if (motion.matches) return;
  if (position === 159) position = 0;
  $('play').textContent = 'Pause';
  timer = setInterval(() => {
    position = Math.min(159, position + 1);
    renderEvent(false);
    if (position === 159) {
      stop();
      announceQuery('Playback finished. ');
    }
  }, 130);
});
$('save').addEventListener('click', () => {
  try {
    localStorage.setItem(noteKey(), $('note').value);
    $('note-status').textContent = 'Saved on this browser for this workload.';
  } catch { $('note-status').textContent = 'Storage unavailable. Export the review to keep your note.'; }
});
$('clear').addEventListener('click', () => {
  $('note').value = '';
  try { localStorage.removeItem(noteKey()); $('note-status').textContent = 'Note cleared for this workload.'; }
  catch { $('note-status').textContent = 'Note cleared here; browser storage is unavailable.'; }
});
$('export').addEventListener('click', () => {
  const body = {project: 'Outside the Set', scope: 'Saved authored immutable-positive-set study; prefix events, full-stream metrics', case: selected(), selectedPolicy: arms[Number($('arm').value)], selectedPrefixEvent: position + 1, note: $('note').value};
  const url = URL.createObjectURL(new Blob([JSON.stringify(body, null, 2)], {type: 'application/json'}));
  const link = document.createElement('a');
  link.href = url; link.download = `membership-review-${selected().configuration}-${selected().stream}.json`;
  link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  $('note-status').textContent = 'Review download requested. Check your browser’s downloads.';
});
$('retry').addEventListener('click', load);
document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
window.addEventListener('blur', stop);
new IntersectionObserver(entries => { if (!entries[0].isIntersecting) stop(); }).observe(document.querySelector('.replay'));
function motionPreference() { if (motion.matches) stop(); $('play').disabled = motion.matches; }
motion.addEventListener('change', motionPreference);
narrow.addEventListener('change', routeLayout);
motionPreference(); routeLayout(); load();
