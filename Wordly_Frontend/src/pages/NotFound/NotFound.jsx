import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import styles from './NotFound.module.css';

// Rendered by the catch-all route inside AppShell, so the navbar, bottom bar
// and sidebar stay available — a dead URL should not be a dead end.
const NotFound = () => {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <div className={styles.pageWrapper}>
      <Helmet>
        <title>পেজটি পাওয়া যায়নি | Wordly Games</title>
        <meta name="robots" content="noindex" />
      </Helmet>

      <div className={styles.card}>
        <div className={styles.icon} aria-hidden="true">🧩</div>
        <h1 className={styles.title}>পেজটি খুঁজে পাওয়া যায়নি</h1>
        <p className={styles.message}>
          আপনি যে পেজটি খুঁজছেন সেটি সরিয়ে ফেলা হয়েছে, অথবা ঠিকানাটি সঠিক নয়।
        </p>
        <p className={styles.path}>{location.pathname}</p>
        <button
          type="button"
          className={styles.homeBtn}
          onClick={() => navigate('/')}
        >
          হোমে ফিরে যান →
        </button>
      </div>
    </div>
  );
};

export default NotFound;
