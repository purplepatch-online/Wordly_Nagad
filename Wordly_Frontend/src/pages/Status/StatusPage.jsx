import axios from 'axios';
import { useCallback, useEffect, useRef, useState } from 'react';
import '../../styles/wordlyPopup.css';
import { baseUrl, portal } from '../../App';
import { checkoutDestination } from '../../services/checkoutDestination';
import { CodeScreen } from '../../components/OtpGate/OtpGate';
import loginIcon from '../../components/LoginModal/assets/login_icon.png';
import BrainMark from '../../components/BrainMark/BrainMark';

const SUCCESS_MS = 3000;

const SERVICE_BY_EVENT = {
  67: 'Wordly', 79: 'Wordly', 134: 'SpellingBee', 151: 'MemoryMatch',
  152: 'SudokuEasy', 153: 'SudokuMedium', 154: 'SudokuHard', 155: 'SudokuExpert',
};

function query() {
  return new URLSearchParams(window.location.search);
}

function authConfig() {
  const token = localStorage.getItem('AuthToken');
  return token ? { headers: { Authorization: `Token ${token}` } } : null;
}

// Start Nagad again for the same game ("Try again").
export async function startNagadAgain(eventId, serviceType) {
  const config = authConfig();
  if (!config) { window.location.replace('/'); return; }
  const service = serviceType || SERVICE_BY_EVENT[Number(eventId)] || 'Wordly';
  sessionStorage.setItem('checkout_game_path', checkoutDestination(service, eventId));
  const res = await axios.post(`${baseUrl}/wordly/subscription/create/`, {
    portal, qcid: sessionStorage.getItem('cid'), service_type: service, event_id: Number(eventId),
  }, config);
  if (res.data?.redirectURL) window.location.replace(res.data.redirectURL);
}

function Buttons({ eventId, serviceType, home = true, tone = '' }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  return (
    <>
      <button type="button" className={`arc-btn${tone ? ' arc-' + tone : ''}`} disabled={busy} onClick={async () => {
        setBusy(true); setError('');
        try { await startNagadAgain(eventId, serviceType); } catch (e) {
          setError(e?.response?.data?.detail || 'নগদ-এ পৌঁছানো যায়নি। আবার চেষ্টা করুন।');
        } finally { setBusy(false); }
      }}>{busy ? 'অপেক্ষা করুন…' : 'আবার চেষ্টা করুন'}</button>
      {home && (
        <button type="button" className={`arc-btn ${tone ? 'arc-ghost-' + tone : 'arc-ghost'}`} onClick={() => window.location.replace('/')}>হোম</button>
      )}
      <p className="arc-error" role="alert">{error}</p>
    </>
  );
}

// /Home/PaymentFailed
export function PaymentFailedPage() {
  const q = query();
  const eventId = q.get('eventId');
  const message = q.get('message');
  return (
    <div className="arc-screen">
      <div className="arc-card">
        <div className="arc-icon-badge arc-bad" aria-hidden="true">!</div>
        <h1 className="arc-title arc-danger">পেমেন্ট হয়নি</h1>
        <p className="arc-text">{message || 'নগদ পেমেন্টটি সম্পন্ন করা যায়নি। কোনো টাকা কাটা হয়নি।'}</p>
        {eventId ? <Buttons eventId={eventId} /> : (
          <button type="button" className="arc-btn" onClick={() => window.location.replace('/')}>হোম</button>
        )}
      </div>
    </div>
  );
}

function SuccessPopup({ destination, game }) {
  const go = useCallback(() => window.location.replace(destination), [destination]);
  // The redirect does not depend on the popup: it runs even if the popup cannot draw.
  useEffect(() => {
    const t = setTimeout(go, SUCCESS_MS);
    return () => clearTimeout(t);
  }, [go]);
  return (
    <div className="arc-screen" role="dialog" aria-modal="true" aria-labelledby="arc-ok">
      <div className="arc-card">
        <div className="arc-icon-badge" aria-hidden="true">✓</div>
        <h1 className="arc-title" id="arc-ok">পেমেন্ট সফল হয়েছে</h1>
        <p className="arc-text">{game ? `${game} খেলার জন্য প্রস্তুত।` : 'আপনার খেলা প্রস্তুত।'} শুভকামনা!</p>
        <button type="button" className="arc-btn arc-go" onClick={go}>এখনই খেলুন</button>
        <div className="arc-progress" style={{ '--arc-ms': `${SUCCESS_MS}ms` }}><span /></div>
      </div>
    </div>
  );
}

// /Status?status=..&eventId=.. : Nagad sends the player here. The link only says what to look up;
// the real state is read again from the server.
export default function StatusPage() {
  const q = query();
  const eventId = q.get('eventId');
  const [state, setState] = useState({ status: 'LOADING' });
  const tries = useRef(0);

  const check = useCallback(async () => {
    const config = authConfig();
    if (!config || !eventId) { setState({ status: 'NO_LOGIN' }); return; }
    setState(s => ({ ...s, checking: true }));
    try {
      const res = await axios.get(`${baseUrl}/nagad/status/?eventId=${encodeURIComponent(eventId)}`, config);
      tries.current += 1;
      setState({ ...res.data, checking: false });
    } catch (e) {
      setState({ status: 'PENDING', checking: false, offline: true });
    }
  }, [eventId]);

  useEffect(() => { check(); }, [check]);

  // A pending charge usually settles within seconds: look again a few times by itself.
  useEffect(() => {
    if (state.status !== 'PENDING' || state.checking || tries.current >= 4) return undefined;
    const t = setTimeout(check, 3000);
    return () => clearTimeout(t);
  }, [state, check]);

  useEffect(() => {
    if (state.status === 'FAILED') {
      const params = new URLSearchParams({ eventId: eventId || '' });
      if (state.message) params.set('message', state.message);
      window.location.replace(`/Home/PaymentFailed?${params}`);
    }
  }, [state, eventId]);

  if (state.status === 'SUCCEEDED') {
    const service = state.serviceType || SERVICE_BY_EVENT[Number(eventId)];
    return <SuccessPopup destination={checkoutDestination(service, eventId)} game={state.game} />;
  }

  let body;
  if (state.status === 'CANCELLED') {
    body = (
      <>
        <div className="arc-badge-brain"><BrainMark size={48} /></div>
        <h1 className="arc-title arc-wine">পেমেন্ট বাতিল হয়েছে</h1>
        <p className="arc-text">কোনো টাকা কাটা হয়নি। মাথা খাটানোর খেলাটা কিন্তু অপেক্ষা করছে।</p>
        <Buttons eventId={eventId} serviceType={state.serviceType} tone="wine" />
      </>
    );
  } else if (state.status === 'PENDING') {
    body = (
      <>
        <div className="arc-spinner" aria-hidden="true" />
        <h1 className="arc-title">পেমেন্ট যাচাই করা হচ্ছে</h1>
        <p className="arc-text">{state.offline ? 'সার্ভারে পৌঁছানো যায়নি।' : 'নগদ এখনও আপনার পেমেন্টটি নিশ্চিত করছে।'}</p>
        <button type="button" className="arc-btn" disabled={state.checking} onClick={() => { tries.current = 0; check(); }}>
          {state.checking ? 'যাচাই করা হচ্ছে…' : 'আবার যাচাই করুন'}
        </button>
        <button type="button" className="arc-btn arc-ghost" onClick={() => window.location.replace('/')}>হোম</button>
      </>
    );
  } else if (state.status === 'NO_LOGIN') {
    body = (
      <>
        <img src={loginIcon} alt="" aria-hidden="true" className="arc-icon" />
        <h1 className="arc-title">লগ ইন করুন</h1>
        <p className="arc-text">পেমেন্টের অবস্থা দেখতে লগ ইন করুন।</p>
        <button type="button" className="arc-btn" onClick={() => window.location.replace('/')}>হোম</button>
      </>
    );
  } else {
    body = (
      <>
        <div className="arc-spinner" aria-hidden="true" />
        <p className="arc-text">আপনার পেমেন্ট যাচাই করা হচ্ছে…</p>
      </>
    );
  }
  const wine = state.status === 'CANCELLED' ? ' arc-card-wine' : '';
  return <div className="arc-screen"><div className={`arc-card${wine}`} aria-live="polite">{body}</div></div>;
}

// /Account/VerifyOtp?msisdn=01XXXXXXXXX : the code screen as a page of its own.
export function VerifyOtpPage() {
  const msisdn = (query().get('msisdn') || localStorage.getItem('user_msisdn') || '').replace(/\D/g, '').slice(-10);
  const onSend = useCallback(async () => (await axios.post(`${baseUrl}/api/otp/send/`, { msisdn })).data, [msisdn]);
  const onVerify = useCallback(async (code) => {
    const res = await axios.post(`${baseUrl}/api/otp/verify/`, { msisdn, code, portal, qcid: sessionStorage.getItem('cid') });
    localStorage.setItem('AuthToken', res.data.token);
    localStorage.setItem('user_msisdn', msisdn);
    window.location.replace(query().get('next') || '/');
  }, [msisdn]);
  if (!/^1[3-9]\d{8}$/.test(msisdn)) {
    return (
      <div className="arc-screen"><div className="arc-card">
        <h1 className="arc-title">কোডটি দিন</h1>
        <p className="arc-text">হোম পেজের লগ ইন বোতাম থেকে শুরু করুন।</p>
        <button type="button" className="arc-btn" onClick={() => window.location.replace('/')}>হোম</button>
      </div></div>
    );
  }
  return <CodeScreen msisdn={msisdn} onSend={onSend} onVerify={onVerify} overlay={false} />;
}
