// Sends the contact form to the email Worker, and shows what happened.
// Without JavaScript the form stays hidden and <noscript> explains why.

import * as params from '@params';

const TURNSTILE_SRC =
  'https://challenges.cloudflare.com/turnstile/v0/api.js?onload=onloadTurnstile&render=explicit';
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const root = document.querySelector('[data-contact]');
const form = root.querySelector('form');
const status = root.querySelector('[data-status]');
const done = root.querySelector('[data-done]');
const button = form.querySelector('button');

const BLOCKED = 'The spam check could not load, so this form cannot send. Please reload the page or turn off your content blocker.';

let token = '';
let widget;
let blocked = false;
// Send was pressed before the spam check finished.
let waiting = false;

const say = (text) => { status.textContent = text; };

function setError(field, message) {
  const note = document.getElementById(`${field.id}-error`);
  note.textContent = message;
  field.setAttribute('aria-invalid', String(Boolean(message)));
}

function check(field) {
  const value = field.value.trim();
  let message = '';
  if (field.required && !value) message = field.dataset.missing;
  else if (field.type === 'email' && !EMAIL.test(value)) message = field.dataset.missing;
  setError(field, message);
  return !message;
}

const fields = [...form.querySelectorAll('[aria-describedby]')];
// Once a field is marked wrong, clear the mark as soon as it is right.
for (const field of fields) {
  field.addEventListener('input', () => {
    if (field.getAttribute('aria-invalid') === 'true') check(field);
  });
}

function loadTurnstile() {
  window.onloadTurnstile = () => {
    widget = window.turnstile.render(form.querySelector('[data-turnstile]'), {
      sitekey: params.siteKey,
      appearance: 'interaction-only',
      callback: (value) => {
        token = value;
        if (waiting) form.requestSubmit();
      },
      'error-callback': () => { token = ''; },
      'expired-callback': () => { token = ''; },
      'timeout-callback': () => { token = ''; },
    });
  };
  const script = document.createElement('script');
  script.src = TURNSTILE_SRC;
  script.async = true;
  script.onerror = () => {
    blocked = true;
    say(BLOCKED);
  };
  document.head.append(script);
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (button.disabled) return;
  waiting = false;

  const wrong = fields.filter((field) => !check(field));
  if (wrong.length) {
    wrong[0].focus();
    return;
  }
  if (!token) {
    waiting = !blocked;
    say(blocked ? BLOCKED : 'Checking that you are human…');
    return;
  }

  button.disabled = true;
  say('Sending…');
  const data = Object.fromEntries(new FormData(form));
  let ok = false;
  try {
    const response = await fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: data.name,
        email: data.email,
        subject: data.subject,
        message: data.message,
        honeypot: data.website,
        turnstileToken: token,
      }),
    });
    ok = (await response.json()).ok === true;
  } catch {
    // Offline, or an answer that is not JSON: both count as not sent.
  }

  if (ok) {
    form.hidden = true;
    done.hidden = false;
    done.focus();
    return;
  }
  // Each token works once, so another try needs a new one.
  token = '';
  window.turnstile.reset(widget);
  button.disabled = false;
  say('Your message was not sent. Please try again in a moment.');
});

form.hidden = false;
loadTurnstile();
