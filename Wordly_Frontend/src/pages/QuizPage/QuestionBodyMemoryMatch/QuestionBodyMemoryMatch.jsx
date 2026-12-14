import React, { useState, useEffect, useRef, useCallback, useContext } from "react";
import styles from "./QuestionBodyMemoryMatch.module.css";
import PopUpMenu from "../PopUpMenu/PopUpMenu";
import { activityLogSubmission } from "../../../helper";
import axios from "axios";
import { baseUrl, dataContext } from "../../../App";
import { useNavigate } from "react-router-dom";
import { Helmet } from "react-helmet-async";
import { logEvent } from "../../../helper/gaEvent";
import { handlePushNotification } from "../../../helper/notificationHandler";
import { encryptPayload } from "../../../helper/cryptoHelper";
import CryptoJS from "crypto-js";
import { fetchUserPlayingHistory } from "../../../services";
import { FaWhatsapp, FaFacebookF, FaTelegram } from "react-icons/fa";

const NEXT_DIFF_MAP  = { beginner: 'intermediate', intermediate: 'advanced', advanced: null };
const DIFF_KEY_MAP   = { beginner: 'easy', intermediate: 'medium', advanced: 'hard' };
const LEVEL_NAME_MAP = { beginner: 'Starter Zone', intermediate: 'Pro Arena', advanced: 'Master Challenge' };

const MEMORY_BADGE_CONFIG = {
  beginner:     { name: 'Memory Starter', emoji: '🧩', img: '/badge/memory-badge/starter.png', quizName: 'মেমোরি ম্যাচ স্টার্টার', shareSlug: 'starter' },
  intermediate: { name: 'Memory Pro',    emoji: '⚡', img: '/badge/memory-badge/pro.png',     quizName: 'মেমোরি ম্যাচ প্রো',       shareSlug: 'pro'     },
  advanced:     { name: 'Memory Legend', emoji: '👑', img: '/badge/memory-badge/legend.png',  quizName: 'মেমোরি ম্যাচ লিজেন্ড',   shareSlug: 'legend'  },
};

const submitGuard = (() => {
  const axiosPostRef = axios.post;
  const encryptRef = encryptPayload;

  return {
    isIntact: () => axios.post === axiosPostRef && encryptPayload === encryptRef,
    post: (url, data, config) => axiosPostRef.call(axios, url, data, config),
    encrypt: (payload) => encryptRef(payload),
  };
})();

const QuestionBodyMemoryMatch = ({ initialDifficulty = "beginner", playerRound, initialHistory }) => {
  // Game state
  const { token, playerData } = useContext(dataContext);
  const navigate = useNavigate();
  const [gameState, setGameState] = useState({
    cards: [],
    flippedCards: [],
    _mp: 0,
    _mv: 0,
    startTime: null,
    isPaused: false,
    _df: initialDifficulty,
    timerInterval: null,
    elapsedTime: 0,
    // totalTime: 180, // Removed time limit - now unlimited
  });

  const [showModal, setShowModal] = useState(false);
  const pauseTimeoutRef = useRef(null);
  const timerIntervalRef = useRef(null);
  const [showPopUp, setShowPopUp] = useState(false);

  const _m1 = useRef(0); // Matched pairs (obscured)
  const _m2 = useRef(0); // Moves (obscured)
  const _d1 = useRef(initialDifficulty); // Difficulty (obscured source of truth)
  const _sig = useRef(createMemoryMatchEngine()); // tamper-evident engine (time + difficulty)
  const _totalCardClicks = useRef(0);
  const _totalSolvedCards = useRef(0);
  const _pairsSolved = useRef(0);
  const _initialRecordSent = useRef(false);
  const _prevCompletions = useRef({ easy: 0, medium: 0, hard: 0 });
  const _localPlayerRound = useRef(playerRound ?? 0);

  const [postGameCount, setPostGameCount] = useState(0);
  const [showBadgeModal, setShowBadgeModal] = useState(false);
  const [earnedBadge, setEarnedBadge] = useState(null);
  const [badgeShareIds, setBadgeShareIds] = useState({ text: '', url: '' });
  const [showBadgeShareIcons, setShowBadgeShareIcons] = useState(false);

  // Card symbols - using memory-icons image paths
  const allCardSymbols = [
    require("../../../assets/memory-icons/1.png"),
    require("../../../assets/memory-icons/2.png"),
    require("../../../assets/memory-icons/3.png"),
    require("../../../assets/memory-icons/4.png"),
    require("../../../assets/memory-icons/5.png"),
    require("../../../assets/memory-icons/6.png"),
    require("../../../assets/memory-icons/7.png"),
    require("../../../assets/memory-icons/8.png"),
    require("../../../assets/memory-icons/9.png"),
    require("../../../assets/memory-icons/10.png"),
    require("../../../assets/memory-icons/11.png"),
    require("../../../assets/memory-icons/12.png"),
    require("../../../assets/memory-icons/13.png"),
    require("../../../assets/memory-icons/14.png"),
    require("../../../assets/memory-icons/15.png"),
    require("../../../assets/memory-icons/16.png"),
    require("../../../assets/memory-icons/17.png"),
    require("../../../assets/memory-icons/18.png"),
    require("../../../assets/memory-icons/19.png"),
    require("../../../assets/memory-icons/20.png"),
    require("../../../assets/memory-icons/21.png"),
    require("../../../assets/memory-icons/22.png"),
    require("../../../assets/memory-icons/23.png"),
    require("../../../assets/memory-icons/24.png"),
    require("../../../assets/memory-icons/25.png"),
    require("../../../assets/memory-icons/26.png"),
    require("../../../assets/memory-icons/27.png"),
    require("../../../assets/memory-icons/28.png"),
    require("../../../assets/memory-icons/29.png"),
    require("../../../assets/memory-icons/30.png"),
    require("../../../assets/memory-icons/31.png"),
    require("../../../assets/memory-icons/32.png"),
    require("../../../assets/memory-icons/33.png"),
    require("../../../assets/memory-icons/34.png"),
    require("../../../assets/memory-icons/35.png"),
  ];

  function submitProgressRecord() {
    const formatDifficulty = gameState._df === "beginner" ? "easy" : gameState._df === "intermediate" ? "medium" : "hard";
    axios.post(`${baseUrl}/api/participant/quizplay_record`, {
      msisdn: playerData?.msisdn,
      category: formatDifficulty,
      time_taken: gameState.elapsedTime,
      round_number: _localPlayerRound.current + 1,
      event: 151,
      right_count: _m1.current,
      question_count: 1,
      serviceType: "MemoryMatch",
      portal: 18,
      round_questions: `${_totalSolvedCards.current}_${_totalCardClicks.current}`
    }, {
      headers: { Authorization: `Token ${token}` }
    });
  }

  function handleMemoryMatchResultSubmission(totalTime, difficultyLevel) {
    let formatDifficulty =
      difficultyLevel === "beginner"
        ? "easy"
        : difficultyLevel === "intermediate"
          ? "medium"
          : "hard";
    const payload = {
      msisdn: playerData?.msisdn,
      total_time: totalTime,
      round_number: _localPlayerRound.current + 1,
      difficulty_level: formatDifficulty,
      event: 151,
      portal: 18,
      round_questions: `${_totalSolvedCards.current}_${_totalCardClicks.current}`
    }

    const encryptedData = submitGuard.encrypt(payload);

    submitGuard.post(`${baseUrl}/api/participant/memorymatch`, {
      data: encryptedData
    }, {
      headers: { Authorization: `Token ${token}` }
    });
    // [ANTI-BOT] Reset obscured refs after submission
    _m1.current = 0;
    _m2.current = 0;

    let msisdn = null;
    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission(`events-151-${formatDifficulty}`, msisdn);
    logEvent("start_puzzle", {
      puzzle_id: 151,
      puzzle_name: "MemoryMatch",
      difficulty_level: formatDifficulty,
    });

  }
  function submitFinalScore() {
    const settings = difficultySettings[gameState._df];
    const maxPairs = settings?.pairs || 0;
    const derived = _sig.current.compute({ maxPairs });

    let difficultyLevel = derived.integrityOk ? derived.difficultyLevel : _d1.current;
    let formatDifficulty =
      difficultyLevel === "beginner"
        ? "easy"
        : difficultyLevel === "intermediate"
          ? "medium"
          : "hard";

    // If tampering detected (or submit/encrypt is monkey-patched), submit worst time.
    let totalTime = derived.integrityOk ? derived.totalTimeSec : 1000;
    if (!submitGuard.isIntact()) totalTime = 1000;

    const payload = {
      msisdn: playerData?.msisdn,
      category: formatDifficulty,
      time_taken: totalTime,
      round_number: _localPlayerRound.current + 1,
      event: 151,
      right_count: 1,
      question_count: 1,
      serviceType: "MemoryMatch",
      portal: 18,
      round_questions: `${_totalSolvedCards.current}_${_totalCardClicks.current}`
    };

    const encryptedData = submitGuard.encrypt(payload);

    submitGuard.post(`${baseUrl}/api/participant/quizplay_result_submit`, {
      data: encryptedData
    }, {
      headers: { Authorization: `Token ${token}` }
    });
    logEvent("complete_puzzle", {
      puzzle_id: 151,
      puzzle_name: "MemoryMatch",
      score: 1,
      difficulty_level: formatDifficulty,
      time_taken: totalTime,
    });
    handlePushNotification('realTimeScoreNotification', `আপনার সময় লেগেছে ${totalTime}`, 'পরের রাউন্ডে আরও কম সময়ে সমাধান করে বিজয়ী হোন', 'খেলুন', `/`, true);
    if (_localPlayerRound.current === 1) {
      handlePushNotification('referNotification', 'বন্ধুকে রেফার করুন', 'Wordly রেফার করলেই টানা ৩ সপ্তাহ পর্যন্ত বোনাস পাবার সুযোগ!', 'রেফার করুন', '/?page=referral', true);
    }
  }

  // Difficulty settings
  const difficultySettings = {
    beginner: { pairs: 8, columns: 4 },
    intermediate: { pairs: 12, columns: 6 },
    advanced: { pairs: 16, columns: 8 },
  };

  // Start timer
  const startTimer = useCallback(() => {
    if (timerIntervalRef.current) {
      clearInterval(timerIntervalRef.current);
    }

    timerIntervalRef.current = setInterval(() => {
      setGameState((prevState) => {
        if (!prevState.isPaused) {
          return {
            ...prevState,
            elapsedTime: Math.floor((Date.now() - prevState.startTime) / 1000),
          };
        }
        return prevState;
      });
    }, 1000);
  }, []);

  // Format time display in Bangla
  const formatTimeBangla = (seconds) => {
    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;
    const banglaNumbers = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯"];

    const toBangla = (num) => {
      return num
        .toString()
        .split("")
        .map((digit) => banglaNumbers[parseInt(digit)])
        .join("");
    };

    return `${toBangla(minutes)}:${toBangla(secs.toString().padStart(2, "0"))}`;
  };
  function formatNumberBangla(number) {
    const banglaNumbers = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯"];
    return number.toString().split("").map((digit) => banglaNumbers[parseInt(digit)]).join("");
  }

  // Handle pause timeout (2 minutes)
  const handlePauseTimeout = useCallback(() => {
    window.location.reload();
  }, []);

  // Start new game
  const startNewGame = useCallback(() => {
    const settings = difficultySettings[gameState._df];

    // Clear existing timers
    if (timerIntervalRef.current) {
      clearInterval(timerIntervalRef.current);
    }
    if (pauseTimeoutRef.current) {
      clearTimeout(pauseTimeoutRef.current);
    }

    // Randomly select unique icons for the pairs
    const shuffledIcons = [...allCardSymbols];
    for (let i = shuffledIcons.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [shuffledIcons[i], shuffledIcons[j]] = [shuffledIcons[j], shuffledIcons[i]];
    }
    const symbols = shuffledIcons.slice(0, settings.pairs);
    const cardPairs = [...symbols, ...symbols];

    // Shuffle cards
    for (let i = cardPairs.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [cardPairs[i], cardPairs[j]] = [cardPairs[j], cardPairs[i]];
    }

    // Create card objects
    const cards = cardPairs.map((symbol, index) => ({
      id: index,
      symbol: symbol,
      isFlipped: false,
      isMatched: false,
    }));

    setGameState((prevState) => ({
      ...prevState,
      cards,
      flippedCards: [],
      _mp: 0,
      _mv: 0,
      startTime: Date.now(),
      isPaused: false,
      elapsedTime: 0,
    }));

    _sig.current.reset({
      difficultyLevel: gameState._df,
      pairs: settings.pairs,
    });

    setShowModal(false);
    startTimer();
  }, [gameState._df, startTimer]);

  // Handle card click
  const handleCardClick = useCallback(
    (index) => {
      if (
        gameState.isPaused ||
        gameState.cards[index]?.isMatched ||
        gameState.cards[index]?.isFlipped ||
        gameState.flippedCards.length === 2
      ) {
        return;
      }
      _totalCardClicks.current += 1;

      setGameState((prevState) => {
        const newCards = prevState.cards.map((card, i) =>
          i === index ? { ...card, isFlipped: true } : card
        );
        const newFlippedCards = [...prevState.flippedCards, index];

        return {
          ...prevState,
          cards: newCards,
          flippedCards: newFlippedCards,
        };
      });
    },
    [gameState.isPaused, gameState.cards, gameState.flippedCards]
  );

  // Check for matches
  useEffect(() => {
    if (gameState.flippedCards.length === 2) {
      const [first, second] = gameState.flippedCards;

      setTimeout(() => {
        setGameState((prevState) => {
          const firstCard = prevState.cards[first];
          const secondCard = prevState.cards[second];
          let newMatchedPairs = prevState._mp;
          let newCards;

          if (firstCard.symbol === secondCard.symbol) {
            // Match found - clone only the two matched cards
            newCards = prevState.cards.map((card, i) =>
              i === first || i === second ? { ...card, isMatched: true } : card
            );
            newMatchedPairs++;
            _m1.current++; // [ANTI-BOT] Update obscured ref
            _sig.current.recordMatch(firstCard.symbol);
            _totalSolvedCards.current += 2;
            _pairsSolved.current += 1;
            if (_pairsSolved.current % 4 === 0) submitProgressRecord();
          } else {
            // No match - flip cards back
            newCards = prevState.cards.map((card, i) =>
              i === first || i === second ? { ...card, isFlipped: false } : card
            );
          }

          const newMoves = prevState._mv + 1;
          _m2.current++; // [ANTI-BOT] Update obscured ref
          _sig.current.recordMove();

          return {
            ...prevState,
            cards: newCards,
            flippedCards: [],
            _mp: newMatchedPairs,
            _mv: newMoves,
          };
        });
      }, 800);
    }
  }, [gameState.flippedCards]);

  // Check if game is complete
  useEffect(() => {
    const settings = difficultySettings[gameState._df];
    if (
      gameState._mp === settings.pairs &&
      gameState._mp > 0 &&
      gameState.cards.length === settings.pairs * 2
    ) {
      if (timerIntervalRef.current) {
        clearInterval(timerIntervalRef.current);
      }
      _sig.current.recordComplete();
      const derived = _sig.current.compute({ maxPairs: settings.pairs });
      const submitDifficulty = derived.integrityOk ? derived.difficultyLevel : _d1.current;
      const submitTime = derived.integrityOk ? derived.totalTimeSec : 1000;
      handleMemoryMatchResultSubmission(submitTime, submitDifficulty)
      submitFinalScore()

      // Update local round counter so next play submits the correct round number
      _localPlayerRound.current += 1;

      // Compute post-game completion count for progress display
      const diffKey = DIFF_KEY_MAP[gameState._df];
      const prevCount = _prevCompletions.current[diffKey] || 0;
      const newCount = prevCount + 1;
      _prevCompletions.current[diffKey] = newCount; // keep accurate for subsequent replays
      setPostGameCount(newCount);

      // Badge check: was this exactly the 3rd valid completion for this difficulty?
      if (newCount === 3) {
        const badge = MEMORY_BADGE_CONFIG[gameState._df];
        setEarnedBadge(badge);
        setShowBadgeModal(true);
        setShowBadgeShareIcons(false);
      }

      setShowModal(true);
    }
  }, [gameState._mp, gameState._df]);

  // Handle pause/resume
  const togglePause = useCallback(() => {
    if (gameState.isPaused) {
      setShowPopUp(true);
    }
    setGameState((prevState) => {
      const newIsPaused = !prevState.isPaused;

      if (newIsPaused) {
        // Game is being paused - set 2 minute timeout
        pauseTimeoutRef.current = setTimeout(handlePauseTimeout, 2 * 60 * 1000);
      } else {
        // Game is being resumed - clear timeout
        if (pauseTimeoutRef.current) {
          clearTimeout(pauseTimeoutRef.current);
          pauseTimeoutRef.current = null;
        }
        // Update start time to account for pause duration
        const pauseDuration =
          Date.now() - prevState.startTime - prevState.elapsedTime * 1000;
        return {
          ...prevState,
          isPaused: newIsPaused,
          startTime: Date.now() - prevState.elapsedTime * 1000,
        };
      }

      return {
        ...prevState,
        isPaused: newIsPaused,
      };
    });
  }, [handlePauseTimeout]);

  // Handle level change
  const _uLv = useCallback((newDifficulty) => {
    _d1.current = newDifficulty;
    setGameState((prevState) => ({
      ...prevState,
      _df: newDifficulty,
    }));
  }, []);

  // Fetch baseline completion counts once on mount so we can detect a new badge
  useEffect(() => {
    if (!token) return;
    (initialHistory ? Promise.resolve(initialHistory) : fetchUserPlayingHistory(token, 151))
      .then((data) => {
        const history = (data?.memorymatch_history || []).filter((h) => h.time_taken > 0);
        _prevCompletions.current = {
          easy:   history.filter((h) => h.category === 'easy').length,
          medium: history.filter((h) => h.category === 'medium').length,
          hard:   history.filter((h) => h.category === 'hard').length,
        };
      })
      .catch(() => {});
  }, [token, initialHistory]);

  // Initialize game on mount
  useEffect(() => {
    startNewGame();
    if (!_initialRecordSent.current) {
      _initialRecordSent.current = true;
      submitProgressRecord();
    }

    // Cleanup on unmount
    return () => {
      if (timerIntervalRef.current) {
        clearInterval(timerIntervalRef.current);
      }
      if (pauseTimeoutRef.current) {
        clearTimeout(pauseTimeoutRef.current);
      }
    };
  }, []);

  // Update game when initialDifficulty changes
  useEffect(() => {
    if (initialDifficulty !== gameState._df) {
      _d1.current = initialDifficulty;
      setGameState((prevState) => ({
        ...prevState,
        _df: initialDifficulty,
      }));
    }
  }, [initialDifficulty]);

  // Update game when difficulty changes
  useEffect(() => {
    startNewGame();
  }, [gameState._df]);

  const handleBadgeShare = async (badge) => {
    const name = playerData?.name || null;
    const sharePageUrl = name
      ? `https://wordly.quizard.live/badge-share/memory/${badge.shareSlug}.html?name=${encodeURIComponent(name)}`
      : `https://wordly.quizard.live/badge-share/memory/${badge.shareSlug}.html`;
    const text = name
      ? `${name} ${badge.quizName}-এ '${badge.emoji} ${badge.name}' ব্যাজ জিতেছে! 😎 আপনি কি ${name}-কে হারাতে পারবেন? দম থাকলে চ্যালেঞ্জ নিন! 🔥`
      : `${badge.quizName} লেভেলে '${badge.emoji} ${badge.name}' ব্যাজটা পেয়েই গেলাম! 😎 আপনার দম থাকলে চ্যালেঞ্জটা গ্রহণ করুন! 🔥`;
    const title = name
      ? `${name}-এর '${badge.name}' ব্যাজ — আপনি কি চ্যালেঞ্জ নেবেন?`
      : `আমি '${badge.name}' ব্যাজ অর্জন করেছি — চ্যালেঞ্জ নিন!`;
    if (navigator.share) {
      try { await navigator.share({ title, text, url: sharePageUrl }); return; } catch { /* fall through */ }
    }
    setBadgeShareIds({ text: `${text} 👉 ${sharePageUrl}`, url: sharePageUrl, plainText: text });
    setShowBadgeShareIcons(true);
  };

  return (
    <div className={styles.gameContainer}>
      {/* This component is both the /memory-match-game route and an embed
          inside /quiz?eventId=151; the title is the same either way. */}
      <Helmet>
        <title>মেমোরি ম্যাচ | Wordly Games</title>
      </Helmet>
      {showPopUp && <PopUpMenu setShowPopUp={setShowPopUp} />}
      {/* Header with Logo */}
      <div className={styles.logoContainer}>
        <img src={"/logo/wordly_logo.png"} alt="logo" className={styles.logo} />
      </div>
      <div style={{ width: '100%', textAlign: 'center', fontSize: '20px', fontWeight: 'bold', color: '#fff', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '16px', position: 'relative' }}>
        মেমোরি ম্যাচ
        <img src={require('./box.png')} alt="" style={{ position: 'absolute', right: '0px', height: '100%', cursor: 'pointer' }} onClick={() => setShowPopUp(true)} />
      </div>


      {/* Game Stats */}
      <div className={styles.statsContainer} style={{ margin: '16px 0px' }}>
        <div className={styles.statItem}>
          <div className={styles.statLabel}>স্কোর:</div>
          <div className={styles.statValue}>{formatNumberBangla(gameState._mp)}</div>
        </div>
        <div className={styles.statItem}>
          <div className={styles.statLabel}>মুভ:</div>
          <div className={styles.statValue}>{formatNumberBangla(gameState._mv)}</div>
        </div>
        <div className={styles.statItem} style={{ width: '80px' }}>
          <div className={styles.statLabel}>সময়:</div>
          <div className={styles.statValue}>
            {formatTimeBangla(gameState.elapsedTime)}
          </div>
        </div>
      </div>


      {/* Game Board */}
      <div className={styles.gameBoard}>
        <div className={`${styles.cardsGrid} ${styles[gameState._df]}`}>
          {gameState.cards.map((card, index) => (
            <div
              key={card.id}
              className={`${styles.card} ${card.isFlipped || card.isMatched ? styles.flipped : ""
                } ${card.isMatched ? styles.matched : ""}`}
              onClick={() => handleCardClick(index)}
            >
              <div className={`${styles.cardFace} ${styles.cardFront}`}>?</div>
              <div className={`${styles.cardFace} ${styles.cardBack}`}>
                {card.symbol && (
                  <img src={card.symbol} alt="icon" style={{ width: '80%', height: '80%' }} />
                )}
              </div>
            </div>
          ))}
        </div>
      </div>



      {/* Game Complete Modal */}
      {showModal && !showBadgeModal && (() => {
        const nextDiff        = NEXT_DIFF_MAP[gameState._df];
        const isFinalLevel    = nextDiff === null;
        const progress        = Math.min(postGameCount, 3);
        const nextUnlocked    = !isFinalLevel && postGameCount >= 3;
        const remaining       = Math.max(0, 3 - postGameCount);
        return (
          <div className={styles.modal}>
            <div className={styles.modalContent}>
              <h2 className={styles.modalTitle}>🎉 অভিনন্দন!</h2>
              <div className={styles.modalText}>
                আপনি গেমটি সম্পূর্ণ করেছেন {formatNumberBangla(gameState._mv)} মুভে এবং{" "}
                {formatTimeBangla(gameState.elapsedTime)} সময়ে!
              </div>

              {!isFinalLevel && (
                <div className={styles.nextLevelSection}>
                  <div className={styles.nlLevelRow}>
                    <span className={styles.nlCurrentLevel}>{LEVEL_NAME_MAP[gameState._df]}</span>
                    <span className={styles.nlArrow}>→</span>
                    <span className={styles.nlNextLevel}>{LEVEL_NAME_MAP[nextDiff]}</span>
                  </div>
                  <div className={styles.nlLabel}>পরবর্তী লেভেল অগ্রগতি</div>
                  <div className={styles.nlBarRow}>
                    <div className={styles.nlProgressBar}>
                      <div className={styles.nlProgressFill} style={{ width: `${(progress / 3) * 100}%` }} />
                    </div>
                    <span className={styles.nlProgressText}>{progress}/3</span>
                  </div>
                  {nextUnlocked
                    ? <div className={styles.nlUnlocked}>🔓 পরবর্তী লেভেল আনলক হয়েছে!</div>
                    : <div className={styles.nlHint}>আরো {remaining}টি সম্পূর্ণ করুন</div>
                  }
                </div>
              )}

              <div className={styles.modalControls}>
                {!isFinalLevel && nextUnlocked && (
                  <button className={styles.gameBtn} onClick={() => _uLv(nextDiff)}>
                    পরবর্তী লেভেল
                  </button>
                )}
                {!isFinalLevel && !nextUnlocked && (
                  <button className={styles.gameBtn} onClick={() => startNewGame()}>
                    আবার খেলুন
                  </button>
                )}
                <button className={`${styles.gameBtn} ${styles.secondaryBtn}`} onClick={() => navigate(`../?page=leader&eventId=151`)}>
                  স্কোরবোর্ড
                </button>
                <button className={`${styles.gameBtn} ${styles.secondaryBtn}`} onClick={() => navigate(`../?page=home&eventId=151`)}>
                  হোম
                </button>
              </div>
            </div>
          </div>
        );
      })()}

      {/* Badge Earned Modal */}
      {showBadgeModal && earnedBadge && (
        <div className={styles.modal}>
          <div className={styles.modalContent}>
            <img src={earnedBadge.img} alt={earnedBadge.name} className={styles.badgeModalImg} />
            <h2 className={styles.modalTitle}>🎉 ব্যাজ অর্জন!</h2>
            <div className={styles.modalText}>
              অভিনন্দন! আপনি <strong>{earnedBadge.emoji} {earnedBadge.name}</strong> ব্যাজ অর্জন করেছেন!
            </div>
            <div className={styles.modalControls}>
              {!showBadgeShareIcons ? (
                <button className={styles.gameBtn} onClick={() => handleBadgeShare(earnedBadge)}>
                  শেয়ার করুন
                </button>
              ) : (
                <div className={styles.shareIconsRow}>
                  <a href={`https://api.whatsapp.com/send?text=${encodeURIComponent(badgeShareIds.text)}`} target="_blank" rel="noopener noreferrer">
                    <FaWhatsapp className={`${styles.shareIcon} ${styles.iconWhatsapp}`} />
                  </a>
                  <a href={`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(badgeShareIds.url)}&quote=${encodeURIComponent(badgeShareIds.plainText)}`} target="_blank" rel="noopener noreferrer">
                    <FaFacebookF className={`${styles.shareIcon} ${styles.iconFacebook}`} />
                  </a>
                  <a href={`https://t.me/share/url?url=${encodeURIComponent(badgeShareIds.url)}&text=${encodeURIComponent(badgeShareIds.plainText)}`} target="_blank" rel="noopener noreferrer">
                    <FaTelegram className={`${styles.shareIcon} ${styles.iconTelegram}`} />
                  </a>
                </div>
              )}
              <button
                className={`${styles.gameBtn} ${styles.secondaryBtn}`}
                onClick={() => navigate('../?page=profile')}
              >
                প্রোফাইলে যান
              </button>
            </div>
            <button
              className={styles.badgeModalSkip}
              onClick={() => setShowBadgeModal(false)}
            >
              এড়িয়ে যান
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default QuestionBodyMemoryMatch;

function createMemoryMatchEngine() {
  const secretKey = (() => {
    try {
      const bytes = new Uint8Array(32);
      window.crypto.getRandomValues(bytes);
      return CryptoJS.lib.WordArray.create(bytes);
    } catch {
      return CryptoJS.lib.WordArray.random(32);
    }
  })();

  let prevMac = "";
  let startTs = 0;
  let endTs = 0;
  let difficultyLevel = "beginner";
  let expectedPairs = 0;

  const events = [];

  function rand32() {
    try {
      const b = new Uint32Array(1);
      window.crypto.getRandomValues(b);
      return b[0];
    } catch {
      return Math.floor(Math.random() * 0xffffffff);
    }
  }

  function normalizeSymbol(symbol) {
    if (typeof symbol === "string") return symbol;
    try {
      return symbol?.toString?.() || "";
    } catch {
      return "";
    }
  }

  function macFor(type, data, ts, nonce, prev) {
    const msg = `${type}|${data}|${ts}|${nonce}|${prev}`;
    return CryptoJS.HmacSHA256(msg, secretKey).toString(CryptoJS.enc.Hex);
  }

  function pushEvent(type, data) {
    const ts = Date.now();
    const nonce = rand32();
    const mac = macFor(type, data, ts, nonce, prevMac);
    events.push({ type, data, ts, nonce, mac });
    prevMac = mac;
    return ts;
  }

  function reset({ difficultyLevel: dl, pairs }) {
    events.length = 0;
    prevMac = "";
    startTs = Date.now();
    endTs = 0;
    difficultyLevel = dl || "beginner";
    expectedPairs = typeof pairs === "number" ? Math.max(0, pairs) : 0;

    pushEvent("START", `${difficultyLevel}|${expectedPairs}`);
  }

  function recordMove() {
    if (!startTs) return false;
    pushEvent("MOVE", "1");
    return true;
  }

  function recordMatch(symbol) {
    if (!startTs) return false;
    pushEvent("MATCH", normalizeSymbol(symbol));
    return true;
  }

  function recordComplete() {
    if (!startTs) return false;
    endTs = pushEvent("DONE", "1");
    return true;
  }

  function verify() {
    let prev = "";
    for (const e of events) {
      const expected = macFor(e.type, e.data, e.ts, e.nonce, prev);
      if (expected !== e.mac) return false;
      prev = e.mac;
    }
    return true;
  }

  function compute({ maxPairs }) {
    const integrityOk = verify();
    if (!integrityOk) {
      return { integrityOk: false, difficultyLevel, totalTimeSec: 1000 };
    }

    const maxP = typeof maxPairs === "number" ? Math.max(0, maxPairs) : expectedPairs;
    const matchEvents = events.filter((e) => e.type === "MATCH");
    const doneEvents = events.filter((e) => e.type === "DONE");

    // Must have completed at least once and have a plausible number of matches.
    if (doneEvents.length < 1) return { integrityOk: false, difficultyLevel, totalTimeSec: 1000 };
    if (maxP > 0 && matchEvents.length < maxP) return { integrityOk: false, difficultyLevel, totalTimeSec: 1000 };

    const end = endTs || doneEvents[doneEvents.length - 1].ts || Date.now();
    const start = startTs || events[0]?.ts || Date.now();
    const totalTimeSec = Math.min(Math.max(1, Math.floor((end - start) / 1000)), 1000);

    return { integrityOk: true, difficultyLevel, totalTimeSec };
  }

  return { reset, recordMove, recordMatch, recordComplete, compute };
}
