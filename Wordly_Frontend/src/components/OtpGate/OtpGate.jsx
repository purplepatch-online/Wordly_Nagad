import { useCallback, useEffect, useRef, useState } from 'react';
import Modal from 'react-bootstrap/Modal';
import Spinner from 'react-bootstrap/Spinner';
import loginIcon from '../LoginModal/assets/login_icon.png';
import xImg from '../LoginModal/assets/x.png';
import '../../styles/wordlyPopup.css';
import { cancelLogin, sendCode, subscribeOtpGate, verifyCode } from '../../services/otpGate';

const CODE_LENGTH = 6;

function fmt(seconds) {
  const s = Math.max(0, seconds);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

function detailOf(error, fallback) {
  return error?.response?.data?.detail || fallback;
}

// "PLAYER 1 / ENTER CODE". Shown over the page whenever a login waits for its SMS code.
// `standalone` is for the /Account/VerifyOtp page, which has no login form behind it.
export function CodeScreen({ msisdn, onSend, onVerify, onClose, overlay = true }) {
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [wait, setWait] = useState(0);
  const inputRef = useRef(null);
  const submitted = useRef('');

  const send = useCallback(async () => {
    setError('');
    try {
      const data = await onSend();
      setWait(Number(data?.resendIn) || 30);
    } catch (e) {
      const retry = Number(e?.response?.data?.resendIn);
      if (retry) setWait(retry);
      setError(detailOf(e, 'কোড পাঠানো যায়নি। আবার চেষ্টা করুন।'));
    }
  }, [onSend]);

  const firstSend = useRef(false);
  useEffect(() => {
    if (firstSend.current) return; // one SMS per screen, also under React StrictMode
    firstSend.current = true;
    send();
  }, [send]);
  useEffect(() => {
    if (wait <= 0) return undefined;
    const t = setTimeout(() => setWait(w => w - 1), 1000);
    return () => clearTimeout(t);
  }, [wait]);
  useEffect(() => { inputRef.current?.focus(); }, []);

  const submit = useCallback(async (value) => {
    if (value.length !== CODE_LENGTH || busy) return;
    submitted.current = value;
    setBusy(true);
    setError('');
    try {
      await onVerify(value);
    } catch (e) {
      setError(detailOf(e, 'কোডটি সঠিক নয়। আবার চেষ্টা করুন।'));
      setCode('');
      inputRef.current?.focus();
    } finally {
      setBusy(false);
    }
  }, [busy, onVerify]);

  const onChange = (e) => {
    const value = e.target.value.replace(/\D/g, '').slice(0, CODE_LENGTH);
    setCode(value);
    if (value.length === CODE_LENGTH && value !== submitted.current) submit(value); // auto-submit on the 6th digit
  };

  const masked = msisdn ? `0${msisdn}`.replace(/^(\d{3})\d+(\d{3})$/, '$1•••••$2') : '';

  return (
    <div className={`arc-screen${overlay ? ' arc-overlay' : ''}`} role="dialog" aria-modal="true" aria-labelledby="arc-otp-title">
      <form className="arc-card" onSubmit={(e) => { e.preventDefault(); submit(code); }}>
        {onClose && (
          <button type="button" className="arc-close" aria-label="বন্ধ করুন" onClick={onClose}>
            <img src={xImg} alt="" />
          </button>
        )}
        <img src={loginIcon} alt="" aria-hidden="true" className="arc-icon" />
        <h2 className="arc-title" id="arc-otp-title">কোডটি দিন</h2>
        <p className="arc-text">{masked || 'আপনার নম্বরে'} নম্বরে SMS-এ ৬ সংখ্যার একটি কোড পাঠানো হয়েছে।</p>
        <div className="arc-code" onClick={() => inputRef.current?.focus()}>
          {Array.from({ length: CODE_LENGTH }).map((_, i) => (
            <span key={i} className={`arc-digit${code[i] ? ' arc-filled' : ''}${i === code.length ? ' arc-cursor' : ''}`} aria-hidden="true">
              {code[i] || ''}
            </span>
          ))}
          <input
            ref={inputRef}
            value={code}
            onChange={onChange}
            inputMode="numeric"
            autoComplete="one-time-code"
            pattern="[0-9]*"
            maxLength={CODE_LENGTH}
            aria-label="৬ সংখ্যার কোড"
            disabled={busy}
          />
        </div>
        <p className="arc-error" role="alert">{error}</p>
        <button type="submit" className="arc-btn" disabled={busy || code.length !== CODE_LENGTH}>
          {busy ? <Spinner animation="border" variant="light" size="sm" /> : 'খেলা শুরু করুন'}
        </button>
        <button type="button" className="arc-btn arc-ghost" disabled={wait > 0 || busy} onClick={send}>
          {wait > 0 ? `আবার কোড পাঠান ${fmt(wait)}` : 'আবার কোড পাঠান'}
        </button>
      </form>
    </div>
  );
}

function Passthrough({ children }) {
  return children;
}

export default function OtpGate() {
  const [pending, setPending] = useState(null);
  useEffect(() => subscribeOtpGate(setPending), []);
  if (!pending) return null;
  // A react-bootstrap Modal of its own, so it becomes the top modal: the login modal underneath then stops
  // holding the keyboard focus, and this screen draws above it.
  return (
    <Modal show onHide={cancelLogin} backdrop={false} animation={false} dialogAs={Passthrough} style={{ zIndex: 1000001 }}>
      <CodeScreen key={pending.msisdn} msisdn={pending.msisdn} onSend={sendCode} onVerify={verifyCode} onClose={cancelLogin} />
    </Modal>
  );
}
