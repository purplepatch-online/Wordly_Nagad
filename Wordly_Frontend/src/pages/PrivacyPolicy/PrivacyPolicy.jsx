import React, { useContext, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { FaArrowLeft, FaEnvelope, FaPhone, FaRegClock } from 'react-icons/fa';
import { MdOutlinePrivacyTip } from 'react-icons/md';
import { dataContext } from '../../App';
import activityLogSubmission from '../../helper/activitylog';
import styles from './PrivacyPolicy.module.css';

const sections = [
  {
    title: '1. Introduction',
    body: 'Wordly is a subscription-based social gaming platform where users play Wordly, Spelling Bee, Memory Match and Sudoku games, participate in leaderboards and referral campaigns, and become eligible for rewards. This Privacy Policy explains how Wordly collects, uses, stores, shares and protects personal information.',
  },
  {
    title: '2. Information We Collect',
    body: 'We may collect mobile numbers, Nagad transaction references, subscription details, gameplay statistics, scores, leaderboard rankings, referral codes, support requests, device information, browser type, IP address and cookies.',
  },
  {
    title: '3. Payment Information',
    body: "Wordly accepts subscription payments through Nagad. We never collect or store users' Nagad PIN, OTP or account password.",
  },
  {
    title: '4. Gameplay & Campaign Data',
    body: 'We process gameplay history, scores, rankings, referral activity and campaign participation to operate competitions, determine winners and prevent fraud.',
  },
  {
    title: '5. Cookies & Analytics',
    body: 'Wordly uses cookies, Meta Pixel and Google Analytics to improve website functionality, understand user behaviour and measure advertising performance.',
  },
  {
    title: '6. How We Use Information',
    body: 'Information is used to provide services, manage subscriptions, deliver rewards, provide support, improve the platform, prevent abuse and comply with legal obligations.',
  },
  {
    title: '7. Information Sharing',
    body: 'Information may be shared with Nagad, hosting providers, analytics providers and authorities where legally required. We do not sell personal information.',
  },
  {
    title: '8. Data Security',
    body: 'Reasonable administrative, technical and organisational safeguards are implemented to protect user information.',
  },
  {
    title: '9. User Rights',
    body: 'Users may request access, correction or deletion of personal information, subject to applicable law.',
  },
];

const PrivacyPolicy = () => {
  const navigate = useNavigate();
  const { playerData } = useContext(dataContext);

  useEffect(() => {
    activityLogSubmission('privacy_policy', playerData?.id ? playerData?.msisdn : null);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleBack = () => {
    if (window.history.length > 1) {
      navigate(-1);
    } else {
      navigate('/');
    }
  };

  return (
    <div className={styles.privacyPage}>
      <Helmet>
        <title>Privacy Policy | Wordly Games</title>
        <meta
          name="description"
          content="Wordly Privacy Policy — how Wordly collects, uses, stores, shares and protects your personal information."
        />
        <meta name="robots" content="index, follow" />
        <link rel="canonical" href="https://wordly.quizard.live/privacy-policy/" />
      </Helmet>

      <div className={styles.header}>
        <div className={styles.headerTitleRow}>
          <MdOutlinePrivacyTip className={styles.headerIcon} />
          <span className={styles.headerTitle}> Wordly Privacy Policy</span>
        </div>
        <p className={styles.headerSubtitle}>
          This Privacy Policy explains how Wordly collects, uses, protects and shares your personal information. Please read it carefully to understand our practices.
        </p>
      </div>

      <div className={styles.content}>
        {sections.map((section) => (
          <div className={styles.card} key={section.title}>
            <h2 className={styles.cardTitle}>{section.title}</h2>
            <p className={styles.cardBody}>{section.body}</p>
          </div>
        ))}

        <div className={styles.contactBlock}>
          <div className={styles.contactBlockTitle}>10. Contact Us</div>

          <div className={styles.contactItem}>
            <FaEnvelope className={styles.contactIcon} />
            <div>
              <div className={styles.contactLabel}>Support Email</div>
              <a href="mailto:wordly.live@yahoo.com" className={styles.contactValue}>
                wordly.live@yahoo.com
              </a>
            </div>
          </div>

          <div className={styles.contactItem}>
            <FaPhone className={styles.contactIcon} />
            <div>
              <div className={styles.contactLabel}>Helpline</div>
              <a href="tel:+8801988117755" className={styles.contactValue}>
                +8801988117755
              </a>
            </div>
          </div>

          <div className={styles.contactItem}>
            <FaRegClock className={styles.contactIcon} />
            <div>
              <div className={styles.contactLabel}>Support Hours</div>
              <div className={styles.contactValue}>
                Sunday to Thursday, 10:00 AM to 6:00 PM
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PrivacyPolicy;
