// Login by SMS code.
//
// Every login form in Wordly posts to `${baseUrl}/api/login/`. The backend now refuses a login without a
// code, so http.js hands those requests to this gate instead: it asks the backend to text a code, shows the
// "PLAYER 1 / ENTER CODE" screen (components/OtpGate), and answers the original request with the reply of
// api/otp/verify/, which has the same shape as the old login reply. The login forms need no change.
import axios from 'axios';

let listener = null;
let current = null; // { msisdn, body, query, resolve, reject, config }

const notify = () => listener && listener(current ? { msisdn: current.msisdn } : null);

export function subscribeOtpGate(fn) {
  listener = fn;
  notify();
  return () => { if (listener === fn) listener = null; };
}

function baseOf(url) {
  return url.slice(0, url.indexOf('/api/login/'));
}

function makeResponse(config, res) {
  return { data: res.data, status: res.status, statusText: res.statusText, headers: res.headers, config, request: res.request };
}

function cancelled(config) {
  const error = new axios.CanceledError('Login cancelled');
  error.config = config;
  return error;
}

// Called by the axios adapter for POST .../api/login/
export function loginWithCode(config) {
  const body = typeof config.data === 'string' ? JSON.parse(config.data || '{}') : (config.data || {});
  const msisdn = String(body.msisdn || '').replace(/\D/g, '').slice(-10);
  const query = config.url.includes('?') ? config.url.slice(config.url.indexOf('?')) : '';
  if (current) current.reject(cancelled(current.config));
  return new Promise((resolve, reject) => {
    current = { msisdn, body, query, resolve, reject, config, base: baseOf(config.url) };
    notify();
  });
}

export async function sendCode() {
  if (!current) throw new Error('No login in progress');
  const res = await axios.post(`${current.base}/api/otp/send/`, { msisdn: current.msisdn });
  return res.data; // { resendIn, verifyUrl, ... }
}

export async function verifyCode(code) {
  if (!current) throw new Error('No login in progress');
  const pending = current;
  const res = await axios.post(`${pending.base}/api/otp/verify/${pending.query}`, { ...pending.body, msisdn: pending.msisdn, code });
  current = null;
  notify();
  pending.resolve(makeResponse(pending.config, res));
  return res.data;
}

export function cancelLogin() {
  if (!current) return;
  const pending = current;
  current = null;
  notify();
  pending.reject(cancelled(pending.config));
}
