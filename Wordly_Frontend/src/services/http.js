import { checkoutDestination } from './checkoutDestination';
import axios from 'axios';
import { loginWithCode } from './otpGate';

// Keep all existing Axios callers on the same bounded request policy.
axios.defaults.timeout = 20000;
const pendingCheckouts = new Map();
const criticalPaths = /\/api\/(login\/|clients\/participant_profile_only\/|participantProfile\/playing_history\/|questions\/|leaderboard\/)|\/wordly\/subscription\/create\//;

export function requestErrorMessage(error) {
  if (error?.code === 'ECONNABORTED' || error?.response?.status === 504) {
    return error.config?.url?.includes('/wordly/subscription/create/')
      ? 'সার্ভার থেকে উত্তর পেতে সময় লাগছে। পেমেন্টের অবস্থা যাচাই করে আবার চেষ্টা করুন।'
      : 'সার্ভার থেকে উত্তর পেতে সময় লাগছে। আপনার সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।';
  }
  return 'অনুরোধটি সম্পন্ন হয়নি। আপনার সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।';
}

axios.interceptors.request.use(config => {
  // Login needs the code sent by SMS: the OTP screen answers this request (services/otpGate.js).
  if (config.method === 'post' && /\/api\/login\/(\?|$)/.test(config.url || '')) {
    config.adapter = () => loginWithCode(config);
    return config;
  }
  if (config.url?.includes('/wordly/subscription/create/')) {
    config.timeout = 40000;
    const data = typeof config.data === 'string' ? JSON.parse(config.data) : config.data;
    const key = JSON.stringify([config.headers.Authorization, data?.portal, data?.service_type]);
    const adapter = axios.getAdapter(config.adapter);
    config.adapter = request => {
      if (!pendingCheckouts.has(key)) {
        const pending = adapter(request).finally(() => pendingCheckouts.delete(key));
        pendingCheckouts.set(key, pending);
      }
      return pendingCheckouts.get(key);
    };
  }
  return config;
});

function notifyError(error) {
  if (axios.isCancel(error)) return Promise.reject(error);
  if (error.config?.url?.includes('/wordly/subscription/create/')) {
    window.dispatchEvent(new CustomEvent('wordly-checkout-error'));
  }
  if (criticalPaths.test(error.config?.url || '')) {
    window.dispatchEvent(new CustomEvent('wordly-request-error', {
      detail: requestErrorMessage(error),
    }));
  }
  return Promise.reject(error);
}

axios.interceptors.response.use(response => {
  if (response.config.url?.includes('/wordly/subscription/create/')) {
    if (response.data?.isSubscribe) {
      const payload = typeof response.config.data === 'string' ? JSON.parse(response.config.data) : response.config.data;
      response.data = { ...response.data, redirectURL: checkoutDestination(payload?.service_type, payload?.event_id) };
    } else if (!response.data?.redirectURL) {
      const error = new Error('Checkout did not return a redirect URL');
      error.config = response.config;
      return notifyError(error);
    }
  }
  return response;
}, notifyError);

export default axios;
