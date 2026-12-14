import axios from './http';
jest.mock('axios', () => jest.requireActual('axios/dist/browser/axios.cjs'));

const response = (config, data) => ({ config, data, status: 200, statusText: 'OK', headers: {} });

test('read requests have a bounded timeout', async () => {
  const adapter = jest.fn(config => Promise.resolve(response(config, [])));
  await axios.get('/api/rules/', { adapter });
  expect(adapter.mock.calls[0][0].timeout).toBe(20000);
});

test('already subscribed checkout returns the selected game destination', async () => {
  const adapter = config => Promise.resolve(response(config, { isSubscribe: true }));
  const result = await axios.post('/wordly/subscription/create/', { portal: 18, service_type: 'Wordly' }, { adapter });
  expect(result.data.redirectURL).toBe('/quiz/?eventId=67');
});

test('malformed checkout reports an error instead of leaving a spinner', async () => {
  const notice = jest.fn();
  window.addEventListener('wordly-request-error', notice);
  const adapter = config => Promise.resolve(response(config, {}));
  await expect(axios.post('/wordly/subscription/create/', {}, { adapter })).rejects.toThrow('redirect URL');
  expect(notice).toHaveBeenCalled();
  window.removeEventListener('wordly-request-error', notice);
});

test('simultaneous checkout clicks share one creation request', async () => {
  let finish;
  const adapter = jest.fn(config => new Promise(resolve => { finish = () => resolve(response(config, { redirectURL: 'https://example.invalid/checkout' })); }));
  const payload = { portal: 18, service_type: 'Wordly' };
  const first = axios.post('/wordly/subscription/create/', payload, { adapter });
  const second = axios.post('/wordly/subscription/create/', payload, { adapter });
  await new Promise(resolve => setTimeout(resolve, 0));
  expect(adapter).toHaveBeenCalledTimes(1);
  finish();
  await Promise.all([first, second]);
});
