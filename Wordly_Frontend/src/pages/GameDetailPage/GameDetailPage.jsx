import React, { useContext, useEffect, useState } from 'react';
import { useNavigate, useOutletContext } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { Spinner } from 'react-bootstrap';
import { LuClock3 } from 'react-icons/lu';
import { GrCircleQuestion } from 'react-icons/gr';
import { dataContext } from '../../App';
import { fetchSubscriptionUrl } from '../../services';
import { fetchSudokuTiers } from '../../services/fetchSudokuTiers';
import activityLogSubmission from '../../helper/activitylog';
import { gameConfig, GAME_NAV_OPTIONS } from './gameConfig';
import { createTikTokEventId, getTikTokCommerceProperties, tiktokTrack } from '../../helper/tiktokPixel';
import styles from './GameDetailPage.module.css';

const GameDetailPage = ({ gameKey }) => {
  const { token, playerData } = useContext(dataContext);
  const navigate = useNavigate();
  const { setShowLoginModal } = useOutletContext();
  const config = gameConfig[gameKey];

  const [selectedSubOption, setSelectedSubOption] = useState(config?.defaultSubOption ?? null);
  const [isLoading, setIsLoading] = useState(false);
  const [tierProfile, setTierProfile] = useState(null);
  const [tierLoading, setTierLoading] = useState(false);

  useEffect(() => {
    setSelectedSubOption(config?.defaultSubOption ?? null);
  }, [gameKey]);

  useEffect(() => {
    if (!config) return;
    const serviceType = config.getServiceType(config.defaultSubOption);
    tiktokTrack(
      "ViewContent",
      getTikTokCommerceProperties(serviceType),
      createTikTokEventId("view-content")
    );
  }, [config, gameKey]);

  useEffect(() => {
    if (!config?.tierBased || !token) return;
    setTierLoading(true);
    fetchSudokuTiers(token).then((data) => {
      setTierProfile(data);
      setTierLoading(false);
    });
  }, [config?.tierBased, token]);

  if (!config) return null;

  const selectedSubConfig = config.subOptions?.find(o => o.value === selectedSubOption);
  const isTierLocked = config.tierBased && tierProfile && selectedSubConfig
    ? tierProfile.current_tier < selectedSubConfig.tierIndex
    : false;
  const lockRequirements = isTierLocked && config.getLockRequirements
    ? config.getLockRequirements(selectedSubConfig.tierIndex, tierProfile)
    : null;

  const isLoggedIn    = !!playerData?.id;
  const isDataLoading = (!!token && !playerData?.id) || tierLoading;
  const isSubscribed  = config.getIsSubscribed(playerData, selectedSubOption);
  const showPlayButton      = isLoggedIn && isSubscribed && !isTierLocked;
  const showSubscribeButton = !showPlayButton && !isTierLocked;

  function handlePlay() {
    activityLogSubmission(`game-detail-play-${gameKey}`, playerData?.msisdn);
    if (gameKey === 'memoryMatch') {
      sessionStorage.setItem('memoryMatchDifficulty', selectedSubOption);
      navigate('/quiz/?eventId=151');
    } else if (gameKey === 'sudoku') {
      navigate('/sudoku-play');
    } else if (gameKey === 'spellingBee') {
      navigate('/quiz/?eventId=134');
    } else {
      navigate(`/quiz/?eventId=${selectedSubOption}`);
    }
  }

  function handleSubscribeOrLogin() {
    activityLogSubmission(`game-detail-subscribe-${gameKey}`, playerData?.msisdn);
    if (!isLoggedIn) {
      sessionStorage.setItem('login_ServiceType', config.getServiceType(selectedSubOption));
      setShowLoginModal(true);
      return;
    }
    setIsLoading(true);
    fetchSubscriptionUrl(token, config.getServiceType(selectedSubOption))
      .then((res) => {
        if (res?.redirectURL) window.location.replace(res.redirectURL);
        setIsLoading(false);
      })
      .catch(() => setIsLoading(false));
  }

  const slug = GAME_NAV_OPTIONS.find((o) => o.key === gameKey)?.slug;

  return (
    <div className={styles.pageWrapper}>

      {/* App.js sets an app-wide <title> and canonical. Without this block all
          four game pages inherit the *home* canonical, which tells search
          engines not to index them separately. */}
      <Helmet>
        <title>{`${config.label} | Wordly Games`}</title>
        <meta name="description" content={`${config.label} খেলুন Wordly Games এ — ${config.timeText}, ${config.roundsText}।`} />
        {slug && <link rel="canonical" href={`https://wordly.quizard.live/game/${slug}`} />}
      </Helmet>

      <div className={styles.container}>

        {/* Game Switcher */}
        <div className={styles.quizSwitcher}>
          <select
            className={styles.quizSelect}
            value={gameKey}
            onChange={(e) => {
              const opt = GAME_NAV_OPTIONS.find((o) => o.key === e.target.value);
              if (opt) navigate(`/game/${opt.slug}`);
            }}
          >
            {GAME_NAV_OPTIONS.map((opt) => (
              <option key={opt.key} value={opt.key}>{opt.label}</option>
            ))}
          </select>
        </div>

        {/* Hero Banner */}
        <div className={styles.heroSection}>
          <img src={config.bannerImg} alt={config.label} className={styles.bannerImage} />
        </div>

        {/* Info + CTA Card */}
        <div className={styles.infoCard}>
          <h1 className={styles.gameTitle}>{config.label}</h1>

          <div className={styles.metaRow}>
            <div className={styles.metaItem}>
              <LuClock3 className={styles.metaIcon} />
              <span>সময়: {config.timeText}</span>
            </div>
            <div className={styles.metaItem}>
              <GrCircleQuestion className={styles.metaIcon} />
              <span>{config.roundsText}</span>
            </div>
          </div>

          {config.subOptions && (
            <div className={styles.subOptionWrapper}>
              <span className={styles.subOptionLabel}>{config.subOptionLabel}</span>
              <div className={styles.subOptionButtons}>
                {config.subOptions.map((opt) => {
                  const optLocked    = config.tierBased && tierProfile && tierProfile.current_tier < opt.tierIndex;
                  const optCompleted = config.tierBased && tierProfile && tierProfile.current_tier > opt.tierIndex;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      /* lang="en" on the English-only labels (English, Easy,
                         Starter…) so a Bengali TTS voice does not mangle them.
                         The emoji and lock/tick glyphs are language-neutral. */
                      lang={opt.lang}
                      className={`${styles.subOptionBtn} ${selectedSubOption === opt.value ? styles.subOptionBtnActive : ''} ${optLocked ? styles.subOptionBtnLocked : ''}`}
                      onClick={() => setSelectedSubOption(opt.value)}
                    >
                      {opt.emoji && <span>{opt.emoji}</span>}
                      {opt.label}
                      {optLocked && <span className={styles.tierLockIcon}>🔒</span>}
                      {optCompleted && <span className={styles.tierDoneIcon}>✓</span>}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          <div className={styles.ctaSection}>
            {isDataLoading && (
              <div className={styles.dataLoadingRow}>
                <Spinner animation="border" size="sm" />
              </div>
            )}
            {!isDataLoading && isTierLocked && lockRequirements && (
              <div className={styles.lockPanel}>
                <p className={styles.lockTitle}>{lockRequirements.title}</p>
                {lockRequirements.conditionType === 'OR' && (
                  <p className={styles.lockConditionHint}>নিচের যেকোনো একটি শর্ত পূরণ করুন</p>
                )}
                <div className={styles.lockRequirements}>
                  {lockRequirements.requirements.map((req, i) => (
                    <div key={i} className={styles.lockReqItem}>
                      <div className={styles.lockReqLabelRow}>
                        <span className={styles.lockReqLabel}>{req.label}</span>
                        <span className={styles.lockReqCount}>{req.current}/{req.total}</span>
                      </div>
                      <div className={styles.lockProgressBar}>
                        <div
                          className={styles.lockProgressFill}
                          style={{ width: `${Math.min(100, (req.current / req.total) * 100)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
                <button
                  className={styles.lockCtaBtn}
                  onClick={() => setSelectedSubOption(lockRequirements.prevOption)}
                >
                  ➡ {lockRequirements.prevLabel}
                </button>
              </div>
            )}
            {!isDataLoading && showPlayButton && (
              <button className={styles.playBtn} onClick={handlePlay}>
                খেলুন →
              </button>
            )}
            {!isDataLoading && showSubscribeButton && (
              <button
                className={styles.subscribeBtn}
                onClick={handleSubscribeOrLogin}
                disabled={isLoading}
              >
                {isLoading ? (
                  <Spinner animation="border" variant="light" size="sm" />
                ) : isLoggedIn ? (
                  'সাবস্ক্রাইব করে খেলুন'
                ) : (
                  'সাবস্ক্রাইব করুন'
                )}
              </button>
            )}
          </div>
        </div>

        {/* Prize & Rules */}
        {config.details && (
          <div className={styles.prizeCard}>
            <h2 className={styles.sectionTitle}>পুরস্কার ও নিয়মাবলী</h2>
            <div className={styles.prizeContent}>{config.details}</div>
          </div>
        )}

      </div>
    </div>
  );
};

export default GameDetailPage;
