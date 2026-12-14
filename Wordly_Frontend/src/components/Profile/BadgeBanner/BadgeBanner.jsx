import React, { useEffect, useState, useContext } from 'react';
import styles from './BadgeBanner.module.css';
import { FaWhatsapp, FaFacebookF, FaTelegram } from 'react-icons/fa';
import { dataContext } from '../../../App';
import { fetchSudokuTiers } from '../../../services/fetchSudokuTiers';
import { fetchUserPlayingHistory } from '../../../services';

const SUDOKU_BADGE_CONFIG = [
  { id: 'sudoku-1', name: 'Rising Star',        img: '/badge/1.png', quizName: 'সুডোকু স্টার্টার',  shareUrl: (n) => `https://wordly.quizard.live/badge-share/1.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
  { id: 'sudoku-2', name: 'Skilled Challenger', img: '/badge/2.png', quizName: 'সুডোকু এডভান্সড',  shareUrl: (n) => `https://wordly.quizard.live/badge-share/2.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
  { id: 'sudoku-3', name: 'Elite Champion',     img: '/badge/3.png', quizName: 'সুডোকু চ্যাম্পিয়ন', shareUrl: (n) => `https://wordly.quizard.live/badge-share/3.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
  { id: 'sudoku-4', name: 'Sudoku Legend',      img: '/badge/4.png', quizName: 'সুডোকু প্রো',       shareUrl: (n) => `https://wordly.quizard.live/badge-share/4.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
];

const MEMORY_BADGE_CONFIG = [
  { id: 'memory-starter', name: 'Memory Starter', emoji: '🧩', img: '/badge/memory-badge/starter.png', quizName: 'মেমোরি ম্যাচ স্টার্টার', diffKey: 'easy',   threshold: 3, shareUrl: (n) => `https://wordly.quizard.live/badge-share/memory/starter.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
  { id: 'memory-pro',     name: 'Memory Pro',    emoji: '⚡', img: '/badge/memory-badge/pro.png',     quizName: 'মেমোরি ম্যাচ প্রো',       diffKey: 'medium', threshold: 3, shareUrl: (n) => `https://wordly.quizard.live/badge-share/memory/pro.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
  { id: 'memory-legend',  name: 'Memory Legend', emoji: '👑', img: '/badge/memory-badge/legend.png',  quizName: 'মেমোরি ম্যাচ লিজেন্ড',   diffKey: 'hard',   threshold: 3, shareUrl: (n) => `https://wordly.quizard.live/badge-share/memory/legend.html${n ? `?name=${encodeURIComponent(n)}` : ''}` },
];

const getSudokuEarnedBadges = (currentTier) => {
  if (currentTier < 2) return [];
  const topId = currentTier >= 4 ? 4 : currentTier - 1;
  return SUDOKU_BADGE_CONFIG.filter((_, i) => i + 1 === topId);
};

const buildShareText = (badge, name) => {
  if (name) {
    return `${name} ${badge.quizName}-এ '${badge.name}' ব্যাজ জিতেছে! 😎 আপনি কি ${name}-কে হারাতে পারবেন? সবাই পারে না — দম থাকলে চ্যালেঞ্জ নিন! 🔥`;
  }
  return `${badge.quizName} লেভেলে '${badge.name}' ব্যাজটা শেষমেশ পেয়েই গেলাম! 😎\nআমার মনে হয় না আমার এই স্কোর সহজে কেউ টপকাতে পারবে।\nআপনার দম থাকলে চ্যালেঞ্জটা গ্রহণ করুন! 🔥`;
};

const BadgeBanner = () => {
  const { token, playerData } = useContext(dataContext);
  const [currentTier, setCurrentTier] = useState(1);
  const [memoryCompletions, setMemoryCompletions] = useState({ easy: 0, medium: 0, hard: 0 });
  const [sharingBadgeId, setSharingBadgeId] = useState(null);
  const [shareData, setShareData] = useState({ text: '', plainText: '', url: '' });

  useEffect(() => {
    if (!token) return;
    fetchSudokuTiers(token).then((data) => {
      if (data?.current_tier) setCurrentTier(data.current_tier);
    });
    fetchUserPlayingHistory(token).then((data) => {
      const history = (data?.memorymatch_history || []).filter((h) => h.time_taken > 0);
      setMemoryCompletions({
        easy:   history.filter((h) => h.category === 'easy').length,
        medium: history.filter((h) => h.category === 'medium').length,
        hard:   history.filter((h) => h.category === 'hard').length,
      });
    }).catch(() => {});
  }, [token]);

  const sudokuBadges = getSudokuEarnedBadges(currentTier);
  const memoryBadges = MEMORY_BADGE_CONFIG.filter((b) => memoryCompletions[b.diffKey] >= b.threshold);
  const allBadges = [...sudokuBadges, ...memoryBadges];

  const handleShare = async (badge) => {
    const name = playerData?.name || null;
    const sharePageUrl = badge.shareUrl(name);
    const text = buildShareText(badge, name);
    const fallbackText = `${text} 👉 ${sharePageUrl}`;
    const title = name
      ? `${name}-এর '${badge.name}' ব্যাজ — আপনি কি চ্যালেঞ্জ নেবেন?`
      : `আমি '${badge.name}' ব্যাজ অর্জন করেছি — চ্যালেঞ্জ নিন!`;

    if (navigator.share) {
      try {
        await navigator.share({ title, text, url: sharePageUrl });
        return;
      } catch { /* fall through */ }
    }
    setShareData({ text: fallbackText, plainText: text, url: sharePageUrl });
    setSharingBadgeId(badge.id);
  };

  const getWhatsAppUrl = (t) => `https://api.whatsapp.com/send?text=${encodeURIComponent(t)}`;
  const getFacebookUrl = (u, t) => `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(u)}&quote=${encodeURIComponent(t)}`;
  const getTelegramUrl = (u, t) => `https://t.me/share/url?url=${encodeURIComponent(u)}&text=${encodeURIComponent(t)}`;

  if (allBadges.length === 0) return null;

  return (
    <div className={styles.container}>
      <div className={styles.title}>ব্যাজ এচিভমেন্ট</div>
      {allBadges.map((badge) => (
        <div key={badge.id} className={styles.badgeItem}>
          <img src={badge.img} alt={badge.name} className={styles.badgeImage} />
          <div className={styles.badgeInfo}>
            <div className={styles.badgeName}>{badge.emoji ? `${badge.emoji} ` : ''}{badge.name}</div>
            <div className={styles.quizName}>{badge.quizName}</div>
          </div>
          {sharingBadgeId !== badge.id ? (
            <button className={styles.shareButton} onClick={() => handleShare(badge)}>Share</button>
          ) : (
            <div className={styles.shareIcons}>
              <a href={getWhatsAppUrl(shareData.text)} target="_blank" rel="noopener noreferrer">
                <FaWhatsapp className={`${styles.shareIcon} ${styles.iconWhatsapp}`} />
              </a>
              <a href={getFacebookUrl(shareData.url, shareData.plainText)} target="_blank" rel="noopener noreferrer">
                <FaFacebookF className={`${styles.shareIcon} ${styles.iconFacebook}`} />
              </a>
              <a href={getTelegramUrl(shareData.url, shareData.plainText)} target="_blank" rel="noopener noreferrer">
                <FaTelegram className={`${styles.shareIcon} ${styles.iconTelegram}`} />
              </a>
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default React.memo(BadgeBanner);
