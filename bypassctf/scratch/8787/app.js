'use strict';

const elements = {
  stateBadge: document.getElementById('state-badge'),
  stateLabel: document.getElementById('state-label'),
  placeholder: document.getElementById('map-placeholder'),
  placeholderTitle: document.getElementById('map-placeholder-title'),
  image: document.getElementById('challenge-image'),
  mapFrame: document.getElementById('map-frame'),
  seed: document.getElementById('world-seed'),
  version: document.getElementById('game-version'),
  copySeed: document.getElementById('copy-seed'),
  start: document.getElementById('start-button'),
  startLabel: document.getElementById('start-label'),
  form: document.getElementById('answer-form'),
  coordinates: ['x', 'z'].map(axis => document.getElementById(`coord-${axis}`)),
  submit: document.getElementById('submit-button'),
  attempts: document.getElementById('attempt-count'),
  feedback: document.getElementById('feedback'),
  flagPanel: document.getElementById('flag-panel'),
  flag: document.getElementById('flag-value'),
  copyFlag: document.getElementById('copy-flag'),
};

let challenge = { status: 'idle' };
let busy = true;
let displayedId = null;
let pollTimer;

async function api(url, body) {
  const options = body === undefined ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  };
  const response = await fetch(url, { ...options, cache: 'no-store' });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed. Please try again.');
  return data;
}

function feedback(message, tone = 'error') {
  elements.feedback.textContent = message || '';
  elements.feedback.dataset.tone = tone;
  elements.feedback.hidden = !message;
}

const states = {
  idle: ['Awaiting generation', 'Awaiting map fragment'],
  generating: ['Generating map', 'Searching the Overworld…'],
  ready: ['Challenge active', ''],
  solved: ['Challenge solved', ''],
  error: ['Generation failed', 'The map could not be generated'],
};

function render() {
  const status = challenge.status;
  const hasMap = status === 'ready' || status === 'solved';
  const [label, title] = states[status] || states.idle;
  elements.stateBadge.dataset.state = status;
  elements.stateLabel.textContent = label;
  elements.placeholder.hidden = hasMap;
  elements.placeholder.classList.toggle('is-loading', status === 'generating');
  elements.placeholderTitle.textContent = title;
  elements.image.hidden = !hasMap;
  if (hasMap && displayedId !== challenge.id) {
    elements.image.src = `${challenge.imageUrl}?id=${encodeURIComponent(challenge.id)}`;
    displayedId = challenge.id;
  } else if (!hasMap) {
    elements.image.removeAttribute('src');
    elements.mapFrame.classList.remove('is-portrait');
    displayedId = null;
  }

  elements.seed.value = challenge.seed || '';
  elements.copySeed.disabled = !hasMap;
  elements.version.textContent = challenge.version || 'Java 26.4';

  elements.start.disabled = busy || status === 'generating';
  elements.startLabel.textContent = status === 'generating' ? 'Generating challenge…' : hasMap ? 'New challenge' : status === 'error' ? 'Retry generation' : 'Start challenge';
  for (const input of elements.coordinates) input.disabled = status !== 'ready' || busy;
  elements.submit.disabled = status !== 'ready' || busy;
  elements.form.hidden = status === 'solved';
  const attempts = challenge.attempts || 0;
  elements.attempts.textContent = `${attempts} ${attempts === 1 ? 'attempt' : 'attempts'}`;
  elements.flagPanel.hidden = status !== 'solved';
  elements.flag.textContent = status === 'solved' ? challenge.flag : '';
  if (status === 'error') feedback('A usable map could not be generated. Please retry generation.');
}

function schedulePoll() {
  clearTimeout(pollTimer);
  if (challenge.status !== 'generating') return;
  pollTimer = setTimeout(async () => {
    try {
      challenge = await api('/api/challenge');
      feedback('');
      render();
    } catch (error) {
      feedback('Waiting for the server to reconnect.', 'info');
    }
    schedulePoll();
  }, 1200);
}

elements.start.addEventListener('click', async () => {
  if (busy) return;
  busy = true;
  feedback('');
  render();
  try {
    challenge = await api('/api/challenge/start', {});
    elements.form.reset();
  } catch (error) {
    feedback(error.message);
  } finally {
    busy = false;
    render();
    schedulePoll();
  }
});

elements.form.addEventListener('submit', async event => {
  event.preventDefault();
  if (busy || challenge.status !== 'ready') return;
  const values = elements.coordinates.map(input => input.value.trim());
  if (!values.every(value => /^[+-]?\d+$/.test(value) && Number.isSafeInteger(Number(value)))) {
    feedback('Enter whole numbers for X and Z.');
    return;
  }
  const [x, z] = values.map(Number);
  busy = true;
  feedback('');
  render();
  try {
    const result = await api('/api/challenge/submit', { id: challenge.id, x, z });
    challenge = result.challenge;
    if (!result.correct) feedback('Incorrect coordinates. Check the dungeon and try again.');
  } catch (error) {
    feedback(error.message);
  } finally {
    busy = false;
    render();
  }
});

async function copy(value, button) {
  try {
    await navigator.clipboard.writeText(value);
    const label = button.textContent;
    button.textContent = 'Copied!';
    setTimeout(() => { button.textContent = label; }, 1700);
  } catch {
    feedback('Clipboard unavailable. You can select and copy the text manually.', 'info');
  }
}

elements.copySeed.addEventListener('click', () => copy(challenge.seed, elements.copySeed));
elements.copyFlag.addEventListener('click', () => copy(challenge.flag, elements.copyFlag));
elements.image.addEventListener('load', () => {
  elements.mapFrame.classList.toggle('is-portrait', elements.image.naturalHeight > elements.image.naturalWidth);
});

async function initialize() {
  render();
  try {
    challenge = await api('/api/challenge');
  } catch (error) {
    feedback(error.message);
  } finally {
    busy = false;
    render();
    schedulePoll();
  }
}

initialize();
