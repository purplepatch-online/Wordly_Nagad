import React, { useState, useEffect, useCallback, useContext, useRef } from 'react';
import styles from './SudokuPlay.module.css';
import { baseUrl, dataContext } from '../../App';
import { useNavigate } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';
import { fetchSubscriptionUrl, fetchUserPlayingHistory } from '../../services';
import axios from 'axios';
import LoadingModal from '../../components/Modal/LoadingModal/LoadingModal';
import { getEventIdByDifficulty, getNameFromDifficulty, getOnlyServiceTypeByDifficulty, getServiceTypeByDifficulty } from './helperSoduku';
import LoginModal from '../../components/LoginModal/LoginModal';
import { fetchPlayerDataByToken } from '../../services/fetchPlayerDataByToken';
import rightAudio from './audio/right.wav';
import { handlePushNotification } from '../../helper/notificationHandler';
import { logEvent } from '../../helper/gaEvent';
import { activityLogSubmission } from '../../helper';
import { encryptPayload } from '../../helper/cryptoHelper';
import CryptoJS from 'crypto-js';
import { fetchSudokuTiers } from '../../services/fetchSudokuTiers';
import { TIER_CONFIG } from '../../helper/sudokuTierConfig';

const submitGuard = (() => {
  const axiosPostRef = axios.post;
  const encryptRef = encryptPayload;

  return {
    isIntact: () => axios.post === axiosPostRef && encryptPayload === encryptRef,
    post: (url, data, config) => axiosPostRef.call(axios, url, data, config),
    encrypt: (payload) => encryptRef(payload),
  };
})();

// SudokuGame unchanged
class SudokuGame {
  isValid(board, row, col, num) {
    for (let x = 0; x < 9; x++) {
      if (board[row][x] === num) return false;
    }
    for (let x = 0; x < 9; x++) {
      if (board[x][col] === num) return false;
    }
    const boxRow = Math.floor(row / 3) * 3;
    const boxCol = Math.floor(col / 3) * 3;
    for (let i = boxRow; i < boxRow + 3; i++) {
      for (let j = boxCol; j < boxCol + 3; j++) {
        if (board[i][j] === num) return false;
      }
    }
    return true;
  }

  solve(board) {
    for (let row = 0; row < 9; row++) {
      for (let col = 0; col < 9; col++) {
        if (board[row][col] === 0) {
          for (let num = 1; num <= 9; num++) {
            if (this.isValid(board, row, col, num)) {
              board[row][col] = num;
              if (this.solve(board)) return true;
              board[row][col] = 0;
            }
          }
          return false;
        }
      }
    }
    return true;
  }

  generate(difficulty) {
    let board = Array(9).fill(null).map(() => Array(9).fill(0));
    this.fillBoard(board);

    const solution = board.map(row => [...row]);

    const cellsToRemove = {
      easy: 30,
      medium: 45,
      hard: 52,
      expert: 58
    };

    const puzzle = board.map(row => [...row]);
    let removed = 0;
    const target = cellsToRemove[difficulty] || 45;

    while (removed < target) {
      const row = Math.floor(Math.random() * 9);
      const col = Math.floor(Math.random() * 9);
      if (puzzle[row][col] !== 0) {
        puzzle[row][col] = 0;
        removed++;
      }
    }

    return { puzzle, solution };
  }

  fillBoard(board) {
    for (let box = 0; box < 3; box++) {
      const nums = [1, 2, 3, 4, 5, 6, 7, 8, 9].sort(() => Math.random() - 0.5);
      let idx = 0;
      const startRow = box * 3;
      const startCol = box * 3;
      for (let i = startRow; i < startRow + 3; i++) {
        for (let j = startCol; j < startCol + 3; j++) {
          board[i][j] = nums[idx++];
        }
      }
    }
    this.solve(board);
  }
}

const STORAGE_PREFIX = 'sudoku_save_';

const SudokuPlay = () => {
  const navigate = useNavigate();
  const { token, setToken, playerData, setPlayerData, setOpeningLoader } = useContext(dataContext);
  const [gameState, setGameState] = useState('home'); // 'home', 'game'
  const [_df, _uDf] = useState(() => {
    const saved = sessionStorage.getItem('sudokuDifficulty');
    sessionStorage.removeItem('sudokuDifficulty');
    return saved || 'easy';
  });
  const [puzzle, setPuzzle] = useState([]);
  const [solution, setSolution] = useState([]);
  const [currentBoard, setCurrentBoard] = useState([]);
  const [selectedCell, setSelectedCell] = useState(null);
  const [_et, _uEt] = useState(0);
  const [timerInterval, setTimerIntervalState] = useState(null);
  const [errorsCount, setErrorsCount] = useState(0);
  const [errorCells, setErrorCells] = useState(new Set());
  const [history, setHistory] = useState([]);
  const [historyIndex, setHistoryIndex] = useState(-1);
  const [showErrorModal, setShowErrorModal] = useState(false);
  const [errorModalContent, setErrorModalContent] = useState({ message: '', list: [] });
  const [showVictoryModal, setShowVictoryModal] = useState(false);
  const [currentPlayerRound, setCurrentPlayerRound] = useState(null);
  const [showLoadingModal, setShowLoadingModal] = useState(false);
  const [showLoginModal, setShowLoginModal] = useState(false);
  const sudokuClickRef = useRef(null);

  const _s1 = useRef(0); // Completion flag
  const _s2 = useRef(0); // Errors
  const _s3 = useRef(0); // Time taken
  const _sd = useRef('easy'); // Difficulty truth
  const _sig = useRef(createSudokuAntiBotEngine());
  const _totalCellClicked = useRef(0);
  const _totalNumberClicked = useRef(0);
  const _totalEmptyCellFilledUp = useRef(0);
  const _blanks = useRef(0);

  // New states for resume modal and saved data
  const [showResumeModal, setShowResumeModal] = useState(false);
  const [savedCandidate, setSavedCandidate] = useState(null); // parsed saved data when a save exists

  const [tierProfile, setTierProfile] = useState({ current_tier: 1, easy_completions: 0, easy_total_top_30: 0, medium_completions: 0, medium_total_top_30: 0, hard_max_active_days_in_week: 0, hard_total_top_20: 0 });
  const [lockModal, setLockModal] = useState({ open: false, targetTier: null });
  const [achievementModal, setAchievementModal] = useState({ open: false, completedTier: null });
  const prevTierRef = useRef(null);

  useEffect(() => {
    if (!token) {
      return;
    }
    if (!playerData?.id) {
      setOpeningLoader(true);
      fetchPlayerDataByToken(token)
        .then((data) => {
          if (data) setPlayerData(data);
          setOpeningLoader(false);
        })
        .catch(() => { setPlayerData({}); setOpeningLoader(false); });
    }
  }, [token]);
  useEffect(() => {
    activityLogSubmission("sudoku-view");
    logEvent("sudoku-view");
  }, []);

  const loadTierProfile = useCallback(() => {
    if (!token) return;
    fetchSudokuTiers(token).then((data) => {
      if (!data) return;
      if (prevTierRef.current !== null && data.current_tier > prevTierRef.current) {
        const oldTier = prevTierRef.current;
        if (oldTier === 1) setAchievementModal({ open: true, completedTier: 'starter' });
        else if (oldTier === 2) setAchievementModal({ open: true, completedTier: 'advanced' });
        else if (oldTier === 3) setAchievementModal({ open: true, completedTier: 'champion' });
      }
      prevTierRef.current = data.current_tier;
      setTierProfile(data);
    });
  }, [token]);

  useEffect(() => {
    if (token) loadTierProfile();
  }, [token]);

  function submitProgressRecord(roundNumber) {
    const totalClick = _totalCellClicked.current + _totalNumberClicked.current;
    axios.post(`${baseUrl}/api/participant/quizplay_record`, {
      msisdn: playerData?.msisdn,
      category: _sd.current,
      time_taken: _s3.current,
      round_number: roundNumber ?? currentPlayerRound ?? 0,
      event: getEventIdByDifficulty(_sd.current),
      right_count: 0,
      question_count: _blanks.current,
      serviceType: getOnlyServiceTypeByDifficulty(_sd.current),
      portal: 18,
      round_questions: `${_totalEmptyCellFilledUp.current}_${totalClick}`
    }, {
      headers: { Authorization: `Token ${token}` }
    });
  }

  const game = new SudokuGame();

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
  };
  var banArr = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯",];
  function translateToBanglaNum(timeArr) {
    let resultStr = ``;
    for (let singleLetter of timeArr) {
      if (!isNaN(parseInt(singleLetter))) {
        resultStr += banArr[parseInt(singleLetter)]
      } else {
        resultStr += singleLetter
      }
    }
    return resultStr;
  }

  // ---------- Persistence helpers ----------
  // Removed vulnerable localStorage resume logic for bot prevention

  // ---------- Game start / resume logic ----------
  const startNewGameInternal = useCallback((selectedDifficulty, roundNumber) => {
    const { puzzle: newPuzzle, solution: newSolution } = game.generate(selectedDifficulty);
    activityLogSubmission(`sudoku-start-${selectedDifficulty}`);
    logEvent("start_puzzle", {
      puzzle_id: getEventIdByDifficulty(selectedDifficulty),
      puzzle_name: `Sudoku-${selectedDifficulty}`,
    });
    setPuzzle(newPuzzle);
    setSolution(newSolution);
    const newBoard = newPuzzle.map(row => [...row]);
    setCurrentBoard(newBoard);
    _uDf(selectedDifficulty);
    _sd.current = selectedDifficulty;
    setGameState('game');
    _uEt(0);
    _s3.current = 0;
    setErrorsCount(0);
    _s2.current = 0;
    setErrorCells(new Set());
    setHistory([newBoard.map(row => [...row])]);
    setHistoryIndex(0);
    setShowVictoryModal(false);
    setShowErrorModal(false);
    setCurrentPlayerRound(roundNumber);

    _sig.current.reset({
      difficulty: selectedDifficulty,
      puzzle: newPuzzle
    });

    _totalCellClicked.current = 0;
    _totalNumberClicked.current = 0;
    _totalEmptyCellFilledUp.current = 0;
    let bc = 0;
    for (let i = 0; i < 9; i++) for (let j = 0; j < 9; j++) if (newPuzzle[i][j] === 0) bc++;
    _blanks.current = bc;
    submitProgressRecord(roundNumber);

    // clear any existing interval
    if (timerInterval) clearInterval(timerInterval);
    const newInterval = setInterval(() => {
      _uEt(prevTime => {
        const nt = prevTime + 1;
        _s3.current = nt;
        return nt;
      });
    }, 1000);
    setTimerIntervalState(newInterval);
  }, [game, timerInterval]);

  // This startGame first checks for subscription, login etc. But before generating a new puzzle
  // it will check localStorage. If a saved game exists it shows the resume modal.
  const startGame = useCallback((selectedDifficulty) => {
    if (!playerData?.id) {
      setShowLoginModal(true);
      return;
    }
    const serviceType = getServiceTypeByDifficulty(selectedDifficulty, playerData);
    if (serviceType) {
      setShowLoadingModal(true);
      fetchSubscriptionUrl(token, serviceType)
        .then((res) => {
          if (res?.redirectURL) {
            window.location.replace(`${res?.redirectURL}`);
          } else {
            console.error('Something went wrong. Redirect URL not found', res);
            setShowLoadingModal(false);
          }
        }).catch(() => setShowLoadingModal(false));
      return;
    }
    activityLogSubmission(`sudoku-startBtnClicked-${selectedDifficulty}`);
    fetchUserPlayingHistory(token)
      .then(({ event_history = [] }) => {
        const eventId = getEventIdByDifficulty(selectedDifficulty);
        const playerLeaderboard = event_history.filter(a => a.event_id === eventId);
        const newRound = playerLeaderboard.length
          ? playerLeaderboard[0].round_number__max + 1
          : 1;
        startNewGameInternal(selectedDifficulty, newRound);
      })
      .catch(() => startNewGameInternal(selectedDifficulty, 1));
  }, [token, playerData, setShowLoadingModal, startNewGameInternal]);

  const onTierClick = useCallback((tierIndex) => {
    const tier = TIER_CONFIG[tierIndex - 1];
    if (tierIndex === 1) {
      startGame('easy');
    } else if (tierProfile.current_tier >= tierIndex) {
      startGame(tier.difficulty);
    } else {
      setLockModal({ open: true, targetTier: tier.key });
      activityLogSubmission(`tier-locked-view-${tier.key}`);
      logEvent(`tier-locked-view-${tier.key}`);
    }
  }, [tierProfile.current_tier, startGame]);

  // Resume saved game
  // Removed resume logic helpers

  // ---------- rest of your game handlers (mostly unchanged) ----------
  const computeErrorCells = useCallback((board) => {
    const newErrorCells = new Set();
    if (!solution || !puzzle || puzzle.length === 0) return newErrorCells;

    for (let i = 0; i < 9; i++) {
      for (let j = 0; j < 9; j++) {
        // only flag errors for originally empty puzzle cells
        if (puzzle[i][j] === 0 && board[i][j] !== 0) {
          if (!solution[i] || board[i][j] !== solution[i][j]) {
            newErrorCells.add(`${i}-${j}`);
          }
        }
      }
    }
    return newErrorCells;
  }, [puzzle, solution]);

  useEffect(() => {
    return () => {
      if (timerInterval) clearInterval(timerInterval);
    };
  }, [timerInterval]);

  const goHome = () => {
    if (timerInterval) clearInterval(timerInterval);
    setShowVictoryModal(false);
    setShowErrorModal(false);
    // keep or clear saved game? We'll keep saved state by default, but navigate away
    navigate('../');
  };
  const goLeaderboard = () => {
    if (timerInterval) clearInterval(timerInterval);
    setShowVictoryModal(false);
    setShowErrorModal(false);
    navigate('../?page=leader');
  };

  const handleCellClick = (row, col, e) => {
    if (puzzle[row][col] === 0) {
      _sig.current.recordSelect(row, col, Boolean(e?.nativeEvent?.isTrusted));
      setSelectedCell({ row, col });
      _totalCellClicked.current += 1;
    }
  };

  const handleNumberInput = (num, e) => {
    if (!selectedCell) return;

    _totalNumberClicked.current += 1;
    _totalEmptyCellFilledUp.current += 1;
    if (_totalEmptyCellFilledUp.current % 8 === 0) {
      submitProgressRecord(currentPlayerRound);
    }

    const { row, col } = selectedCell;
    const newBoard = currentBoard.map(r => [...r]);
    newBoard[row][col] = num;

    const newHistory = history.slice(0, historyIndex + 1);
    newHistory.push(newBoard.map(r => [...r]));
    setHistory(newHistory);
    setHistoryIndex(newHistory.length - 1);

    const newErrorCells = new Set(errorCells);
    const isTrusted = Boolean(e?.nativeEvent?.isTrusted);
    const isCorrectInput = num === solution[row][col];
    _sig.current.recordInput(row, col, num, isTrusted, isCorrectInput);

    if (num !== solution[row][col]) {
      newErrorCells.add(`${row}-${col}`);
      setErrorsCount(prev => prev + 1);
      _s2.current++;
      _sig.current.recordPenalty(isTrusted);
      _uEt(prevTime => {
        const nt = prevTime + 10;
        _s3.current = nt;
        return nt;
      });
    } else {
      newErrorCells.delete(`${row}-${col}`);
    }
    setErrorCells(newErrorCells);
    setCurrentBoard(newBoard);

    // Check for victory
    let isComplete = true;
    let isCorrect = true;
    for (let i = 0; i < 9; i++) {
      for (let j = 0; j < 9; j++) {
        if (newBoard[i][j] === 0) {
          isComplete = false;
        }
        if (newBoard[i][j] !== solution[i][j]) {
          isCorrect = false;
        }
      }
    }

    if (isComplete && isCorrect) {
      if (timerInterval) clearInterval(timerInterval);
      setShowVictoryModal(true);
      if (sudokuClickRef.current) {
        sudokuClickRef.current.play();
      }

      _sig.current.recordComplete(Boolean(e?.nativeEvent?.isTrusted));
      const derived = _sig.current.compute({
        clientTimeSec: _s3.current,
        difficulty: _sd.current,
      });

      // Submit worst time if tampering/bot-like behavior is detected.
      const submitTimeTaken = (derived.integrityOk && submitGuard.isIntact())
        ? derived.timeTakenSec
        : 10000;

      const payload = {
        msisdn: playerData?.msisdn,
        category: _sd.current,
        time_taken: submitTimeTaken,
        round_number: currentPlayerRound,
        event: getEventIdByDifficulty(_sd.current),
        right_count: 1,
        question_count: 1,
        serviceType: getOnlyServiceTypeByDifficulty(_sd.current),
        portal: 18,
        round_questions: `${_totalEmptyCellFilledUp.current}_${_totalCellClicked.current + _totalNumberClicked.current}`
      };

      const encryptedData = submitGuard.encrypt(payload);

      submitGuard.post(`${baseUrl}/api/participant/quizplay_result_submit`, {
        data: encryptedData
      }, {
        headers: { Authorization: `Token ${token}` }
      }).then(() => loadTierProfile());

      activityLogSubmission(`sudoku-complete-${_sd.current}`);
      logEvent("complete_puzzle", {
        puzzle_id: getEventIdByDifficulty(_sd.current),
        puzzle_name: `Sudoku-${_sd.current}`,
        time_taken: _s3.current,
      });

      handlePushNotification('realTimeScoreNotification', `আপনার সময় লেগেছে ${_s3.current}`, 'পরের রাউন্ডে আরও কম সময়ে সমাধান করে বিজয়ী হোন', 'খেলুন', `/`, true);
      if (parseInt(currentPlayerRound) === 2) {
        handlePushNotification('referNotification', 'বন্ধুকে রেফার করুন', 'Wordly রেফার করলেই টানা ৩ সপ্তাহ পর্যন্ত বোনাস পাবার সুযোগ!', 'রেফার করুন', '/?page=referral', true);
      }
    }
  };

  const erase = () => {
    if (!selectedCell) return;
    const { row, col } = selectedCell;
    if (puzzle[row][col] === 0) {
      const newBoard = currentBoard.map(r => [...r]);
      newBoard[row][col] = 0;

      const newHistory = history.slice(0, historyIndex + 1);
      newHistory.push(newBoard.map(r => [...r]));
      setHistory(newHistory);
      setHistoryIndex(newHistory.length - 1);

      const newErrorCells = new Set(errorCells);
      newErrorCells.delete(`${row}-${col}`);
      setErrorCells(newErrorCells);
      setCurrentBoard(newBoard);
    }
  };

  // replace your undo with this
  const undo = useCallback(() => {
    if (historyIndex <= 0 || history.length === 0) return;

    const newIndex = historyIndex - 1;
    // deep copy the board from history
    const board = history[newIndex].map(row => [...row]);

    setHistoryIndex(newIndex);
    setCurrentBoard(board);
    const newErrors = computeErrorCells(board);
    setErrorCells(newErrors);
    // setErrorsCount(newErrors.size);
    setSelectedCell(null);
  }, [historyIndex, history, computeErrorCells]);

  // replace your redo with this
  const redo = useCallback(() => {
    if (historyIndex < 0 || historyIndex >= history.length - 1) return;

    const newIndex = historyIndex + 1;
    const board = history[newIndex].map(row => [...row]);

    setHistoryIndex(newIndex);
    setCurrentBoard(board);
    const newErrors = computeErrorCells(board);
    setErrorCells(newErrors);
    // setErrorsCount(newErrors.size);
    setSelectedCell(null);
  }, [historyIndex, history, computeErrorCells]);

  const check = () => {
    const errors = [];
    const newErrorCells = new Set();
    for (let i = 0; i < 9; i++) {
      for (let j = 0; j < 9; j++) {
        if (puzzle[i][j] === 0 && currentBoard[i][j] !== 0) {
          if (currentBoard[i][j] !== solution[i][j]) {
            newErrorCells.add(`${i}-${j}`);
            errors.push(`Row ${i + 1}, Col ${j + 1}: Wrong number`);
          }
        }
      }
    }
    setErrorCells(newErrorCells);
    if (errors.length > 0) {
      setErrorsCount(prev => prev + errors.length);
      setErrorModalContent({ message: `Found ${errors.length} error(s)!`, list: errors });
      setShowErrorModal(true);
    } else {
      alert('✓ No errors found! Keep going!');
    }
  };

  const st = tierProfile;
  const lockModalContent = {
    advanced: {
      title: '🔒 Advanced Level এখনো আনলক হয়নি',
      body: 'Starter level আগে সম্পূর্ণ করতে হবে।',
      requirements: [
        { label: '৬টি Easy Puzzle সম্পূর্ণ করুন', current: st.easy_completions, total: 6 },
        { label: 'অথবা সপ্তাহে অন্তত ২ দিন Top 30 এ থাকুন', current: st.easy_total_top_30, total: 2 },
      ],
      prize: null,
      ctaLabel: '➡ Starter Level খেলুন',
      ctaAction: () => { setLockModal({ open: false, targetTier: null }); startGame('easy'); activityLogSubmission('tier-locked-cta-advanced'); },
    },
    champion: {
      title: '🔒 Champion Level এখনো আনলক হয়নি',
      body: 'আগে Advanced Level সম্পূর্ণ করুন।',
      requirements: [
        { label: '৫টি Medium Puzzle সম্পূর্ণ করুন', current: st.medium_completions, total: 5 },
        { label: 'সপ্তাহে অন্তত ২ দিন Top 30 এ থাকুন', current: st.medium_total_top_30, total: 2 },
      ],
      prize: null,
      ctaLabel: '➡ Advanced Level চালিয়ে যান',
      ctaAction: () => { setLockModal({ open: false, targetTier: null }); onTierClick(2); activityLogSubmission('tier-locked-cta-champion'); },
    },
    pro: {
      title: '🔒 Pro Level এখনো আনলক হয়নি',
      body: null,
      requirements: [
        { label: 'সপ্তাহে অন্তত ৪ দিন সক্রিয় থাকতে হবে', current: st.hard_max_active_days_in_week, total: 4 },
        { label: 'অন্তত একবার Top 20 এ থাকতে হবে', current: st.hard_total_top_20, total: 1 },
      ],
      prize: null,
      ctaLabel: '➡ Champion Level খেলুন',
      ctaAction: () => { setLockModal({ open: false, targetTier: null }); onTierClick(3); activityLogSubmission('tier-locked-cta-pro'); },
    },
  };

  const achievementModalContent = {
    starter: {
      title: '🎉 অভিনন্দন! আপনি Starter Level সম্পূর্ণ করেছেন!',
      body: 'আপনি এখন Advanced Level এ খেলুন আর আরও বড় চ্যালেঞ্জ জিতে নিন!',
      badge: '⭐ Rising Star',
      nextLabel: 'Advanced Level খেলুন',
      nextAction: () => { setAchievementModal({ open: false, completedTier: null }); startGame('medium'); },
    },
    advanced: {
      title: '🔥 দারুণ! আপনি Advanced Level সম্পূর্ণ করেছেন!',
      body: 'Champion Level এ উঠে আরও বড় চ্যালেঞ্জ জিতে নিন!',
      badge: '🔥 Skilled Challenger',
      nextLabel: 'Champion Level খেলুন',
      nextAction: () => { setAchievementModal({ open: false, completedTier: null }); startGame('hard'); },
    },
    champion: {
      title: '🏆 আপনি এখন Champion!',
      body: 'Pro Level এ উঠে চূড়ান্ত চ্যালেঞ্জ জিতে নিন!',
      badge: '🏆 Elite Champion',
      nextLabel: 'Pro Level খেলুন',
      nextAction: () => { setAchievementModal({ open: false, completedTier: null }); startGame('expert'); },
    },
  };

  const activeLock = lockModal.open && lockModal.targetTier ? lockModalContent[lockModal.targetTier] : null;
  const activeAchievement = achievementModal.open && achievementModal.completedTier ? achievementModalContent[achievementModal.completedTier] : null;

  if (gameState === 'home') {
    return (
      <>
        <Helmet>
          <title>সুডোকু চ্যালেঞ্জ | Wordly Games</title>
        </Helmet>
        <div className={styles.container}>
          {/* lang="en" on the fully-English strings — the page language is bn,
              so without it a Bengali TTS voice reads these phonetically. */}
          <h1 lang="en">🧩 Sudoku Master</h1>
          <p className={styles.subtitle} lang="en">Challenge your mind with the ultimate puzzle experience</p>
          <div>
            <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={goHome} lang="en">Home</button>
            <button className={`${styles.btn} ${styles.btnPrimary}`} onClick={goLeaderboard} lang="en">Leaderboard</button>
          </div>

          {tierProfile.current_tier === 4 && (
            <div className={styles.proWelcomeBanner}>
              <div className={styles.proWelcomeIcon}>👑</div>
              <div className={styles.proWelcomeTitle}>স্বাগতম Sudoku Legend!</div>
              <div className={styles.proWelcomeText}>Leaderboard এ নিজের অবস্থান ধরে রাখার ও শীর্ষে ওঠার সুযোগ!</div>
            </div>
          )}

          <div className={styles.tierSection}>
            <h2>Difficulty Select করুন</h2>
            <div className={styles.tierGrid}>
              {TIER_CONFIG.map((tier) => {
                const unlocked = tierProfile.current_tier >= tier.tierIndex;
                const completed = tierProfile.current_tier > tier.tierIndex;
                return (
                  <div
                    key={tier.key}
                    className={`${styles.tierCard} ${unlocked ? styles.tierUnlocked : styles.tierLocked}`}
                    onClick={() => onTierClick(tier.tierIndex)}
                    tabIndex={0}
                    onKeyDown={(e) => e.key === 'Enter' && onTierClick(tier.tierIndex)}
                    role="button"
                    aria-label={`${tier.displayName}${!unlocked ? ', locked' : ''}`}
                  >
                    {!unlocked && <span className={styles.tierLockIcon}>🔒</span>}
                    {completed && <span className={styles.tierCompletedMark}>✓</span>}
                    <div className={styles.tierEmoji}>{tier.emoji}</div>
                    <div className={styles.tierName}>{tier.displayName}</div>
                    <div className={styles.tierBadgeChip}>{tier.badge}</div>
                    {tier.prize && <div className={styles.tierPrize}>🏆 {tier.prize}</div>}
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {showLoadingModal && <LoadingModal showLoadingModal={showLoadingModal} setShowLoadingModal={setShowLoadingModal} />}
        {showLoginModal && <LoginModal showLoginModal={showLoginModal} setShowLoginModal={setShowLoginModal} />}

        {lockModal.open && activeLock && (
          <div className={`${styles.modal} ${styles.active}`}>
            <div className={styles.modalContent}>
              <button className={styles.modalClose} onClick={() => setLockModal({ open: false, targetTier: null })}>✕</button>
              <h2>{activeLock.title}</h2>
              {activeLock.body && <p>{activeLock.body}</p>}
              <div className={styles.requirementsList}>
                {activeLock.requirements.map((req, i) => (
                  <div key={i} className={styles.requirementItem}>
                    <span className={styles.requirementLabel}>{req.label}</span>
                    <span className={styles.requirementProgress}>{req.current}/{req.total}</span>
                    <div className={styles.progressBar}>
                      <div className={styles.progressFill} style={{ width: `${Math.min(100, (req.current / req.total) * 100)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
              {activeLock.prize && <div className={styles.prizeLine}>🎁 {activeLock.prize}</div>}
              <button className={`${styles.btn} ${styles.btnPrimary}`} onClick={activeLock.ctaAction}>{activeLock.ctaLabel}</button>
            </div>
          </div>
        )}

        {achievementModal.open && activeAchievement && (
          <div className={`${styles.modal} ${styles.active}`}>
            <div className={styles.modalContent}>
              <h2>{activeAchievement.title}</h2>
              <p>{activeAchievement.body}</p>
              <div className={styles.achievementBadge}>{activeAchievement.badge}</div>
              <button className={`${styles.btn} ${styles.btnPrimary}`} autoFocus onClick={activeAchievement.nextAction}>{activeAchievement.nextLabel}</button>
              <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={() => { setAchievementModal({ open: false, completedTier: null }); goHome(); }}>Home</button>
            </div>
          </div>
        )}
      </>
    );
  }

  return (
    <>
      <audio ref={sudokuClickRef} id="sudokuClick" preload="auto">
        <source src={rightAudio} type="audio/wav" />
      </audio>
      <Helmet>
        <title>সুডোকু চ্যালেঞ্জ | Wordly Games</title>
      </Helmet>
      <div className={styles.container}>
        {/* lang="en" on the wrapper — every string in this header block is
            English, so one attribute covers the heading, subtitle and button. */}
        <div style={{ textAlign: 'center', marginBottom: '15px' }} lang="en">
          <h1 style={{ fontSize: '2.5em', margin: '0 0 10px 0', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', backgroundClip: 'text' }}>🧩 Sudoku Master</h1>
          <h2 style={{ margin: '5px 0 15px 0', fontSize: '1.2em', color: '#444' }}>{getNameFromDifficulty(_df)} Difficulty</h2>
          <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={goHome} style={{ margin: '0', padding: '8px 16px', fontSize: '0.9em' }}>🏠 Home</button>
        </div>

        <div className={styles.stats}>
          <div className={styles.statItem}>
            <div className={styles.statLabel}>⏱️ Time:</div>
            <div className={styles.statValue}>{formatTime(_et)}</div>
          </div>
          <div className={styles.statItem}>
            <div className={styles.statLabel}>❌ Errors:</div>
            <div className={styles.statValue}>{errorsCount}</div>
          </div>
        </div>

        <div className={styles.board}>
          {currentBoard.map((row, rIndex) =>
            row.map((cell, cIndex) => {
              const isFixed = puzzle[rIndex][cIndex] !== 0;
              const isSelected = selectedCell && selectedCell.row === rIndex && selectedCell.col === cIndex;
              const isError = errorCells.has(`${rIndex}-${cIndex}`);
              return (
                <div
                  key={`${rIndex}-${cIndex}`}
                  className={`
                                        ${styles.cell}
                                        ${isFixed ? styles.fixed : ''}
                                        ${isSelected ? styles.selected : ''}
                                        ${isError ? styles.error : ''}
                                    `}
                  onClick={(e) => handleCellClick(rIndex, cIndex, e)}
                >
                  {cell !== 0 ? cell : ''}
                </div>
              );
            })
          )}
        </div>

        <div className={styles.numberPad}>
          {Array.from({ length: 9 }, (_, i) => i + 1).map(num => (
            <button key={num} className={styles.numberBtn} onClick={(e) => handleNumberInput(num, e)}>{num}</button>
          ))}
        </div>

        <div className={styles.controls}>
          <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={undo}>↶ Undo</button>
          <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={redo}>↷ Redo</button>
          <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={erase}>⌫ Erase</button>
          <button className={`${styles.btn} ${styles.btnPrimary}`} onClick={check} style={{ display: 'none' }}>✓ Check</button>
        </div>
      </div>

      {showErrorModal && (
        <div className={`${styles.modal} ${styles.active}`}>
          <div className={styles.modalContent}>
            <h2>❌ ভুল সংখ্যা বসিয়েছেন!</h2>
            <p>{errorModalContent.message}</p>
            <div className={styles.errorList}>
              {errorModalContent.list.map((e, i) => <div key={i}>• {e}</div>)}
            </div>
            <button className={`${styles.btn} ${styles.btnPrimary}`} onClick={() => setShowErrorModal(false)}>ওকে</button>
          </div>
        </div>
      )}

      {showVictoryModal && !achievementModal.open && (
        <div className={`${styles.modal} ${styles.active}`}>
          <div className={styles.modalContent}>
            <h2>🎉 অভিনন্দন!</h2>
            <p> আপনি  {translateToBanglaNum(formatTime(_s3.current))} সময়ে সমাধান করেছেন!</p>
            <button className={`${styles.btn} ${styles.btnPrimary}`} onClick={goLeaderboard}>Leaderboard</button>
            <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={goHome}>Home</button>
          </div>
        </div>
      )}

      {achievementModal.open && activeAchievement && (
        <div className={`${styles.modal} ${styles.active}`}>
          <div className={styles.modalContent}>
            <h2>{activeAchievement.title}</h2>
            <p>{activeAchievement.body}</p>
            <div className={styles.achievementBadge}>{activeAchievement.badge}</div>
            <button className={`${styles.btn} ${styles.btnPrimary}`} autoFocus onClick={activeAchievement.nextAction}>{activeAchievement.nextLabel}</button>
            <button className={`${styles.btn} ${styles.btnSecondary}`} onClick={() => { setAchievementModal({ open: false, completedTier: null }); goHome(); }}>Home</button>
          </div>
        </div>
      )}
    </>
  );
};

export default SudokuPlay;

function createSudokuAntiBotEngine() {
  const secretKey = (() => {
    try {
      const bytes = new Uint8Array(32);
      window.crypto.getRandomValues(bytes);
      return CryptoJS.lib.WordArray.create(bytes);
    } catch {
      return CryptoJS.lib.WordArray.random(32);
    }
  })();

  let prevMac = '';
  let startTs = 0;
  let endTs = 0;
  let blanks = 0;
  let difficulty = 'easy';
  let puzzleHash = '';

  const events = [];
  let trustedSignals = 0;
  let penalties = 0;
  let inputs = 0;

  function rand32() {
    try {
      const b = new Uint32Array(1);
      window.crypto.getRandomValues(b);
      return b[0];
    } catch {
      return Math.floor(Math.random() * 0xffffffff);
    }
  }

  function macFor(type, data, ts, nonce, prev) {
    const msg = `${type}|${data}|${ts}|${nonce}|${prev}`;
    return CryptoJS.HmacSHA256(msg, secretKey).toString(CryptoJS.enc.Hex);
  }

  function pushEvent(type, data, isTrusted) {
    const ts = Date.now();
    const nonce = rand32();
    const mac = macFor(type, data, ts, nonce, prevMac);
    events.push({ type, data, ts, nonce, mac, t: isTrusted ? 1 : 0 });
    prevMac = mac;
    if (isTrusted) trustedSignals += 1;
    return ts;
  }

  function hashPuzzle(puz) {
    try {
      const flat = (puz || []).map(r => (r || []).join('')).join('|');
      return CryptoJS.SHA256(flat).toString(CryptoJS.enc.Hex);
    } catch {
      return '';
    }
  }

  function countBlanks(puz) {
    let c = 0;
    for (let i = 0; i < 9; i++) {
      for (let j = 0; j < 9; j++) {
        if (puz?.[i]?.[j] === 0) c += 1;
      }
    }
    return c;
  }

  function reset({ difficulty: df, puzzle }) {
    events.length = 0;
    prevMac = '';
    trustedSignals = 0;
    penalties = 0;
    inputs = 0;

    difficulty = df || 'easy';
    blanks = countBlanks(puzzle);
    puzzleHash = hashPuzzle(puzzle);
    startTs = Date.now();
    endTs = 0;

    pushEvent('START', `${difficulty}|${blanks}|${puzzleHash}`, true);
  }

  function recordSelect(row, col, isTrusted) {
    if (!startTs) return false;
    pushEvent('SEL', `${row},${col}`, isTrusted);
    return true;
  }

  function recordInput(row, col, num, isTrusted, isCorrect) {
    if (!startTs) return false;
    inputs += 1;
    pushEvent('IN', `${row},${col},${num},${isCorrect ? 1 : 0}`, isTrusted);
    return true;
  }

  function recordPenalty(isTrusted) {
    if (!startTs) return false;
    penalties += 1;
    pushEvent('PEN', '10', isTrusted);
    return true;
  }

  function recordComplete(isTrusted) {
    if (!startTs) return false;
    endTs = pushEvent('DONE', '1', isTrusted);
    return true;
  }

  function verify() {
    let prev = '';
    for (const e of events) {
      const expected = macFor(e.type, e.data, e.ts, e.nonce, prev);
      if (expected !== e.mac) return false;
      prev = e.mac;
    }
    return true;
  }

  function compute({ clientTimeSec, difficulty: df }) {
    const integrityOk = verify();
    const now = Date.now();
    const end = endTs || now;
    const realElapsed = Math.max(0, Math.floor((end - (startTs || end)) / 1000));
    const computedTime = realElapsed + penalties * 10;
    const expectedDifficulty = difficulty;
    const submittedDifficulty = df || expectedDifficulty;

    // Minimal "human" gating. Very lenient to avoid false positives.
    // Bots tend to complete many inputs in < ~5-8 seconds.
    const minSolveSec = 8;
    const hasEnoughInputs = blanks === 0 ? true : inputs >= Math.max(1, Math.min(blanks, blanks - 1));
    const hasSomeTrusted = trustedSignals >= Math.min(6, Math.max(1, Math.floor(blanks / 5)));

    const difficultyMismatch = submittedDifficulty !== expectedDifficulty;
    const clientTimeMismatch = typeof clientTimeSec === 'number' && Math.abs(clientTimeSec - computedTime) > 45;
    const tooFast = blanks >= 20 && realElapsed < minSolveSec;

    const looksBotLike = tooFast || !hasSomeTrusted || !hasEnoughInputs || difficultyMismatch || clientTimeMismatch;

    // Prefer computed time; clamp to match existing backend expectations.
    const timeTakenSec = Math.min(Math.max(1, computedTime), 10000);

    return {
      integrityOk: Boolean(integrityOk && !looksBotLike),
      timeTakenSec
    };
  }

  return { reset, recordSelect, recordInput, recordPenalty, recordComplete, compute };
}
