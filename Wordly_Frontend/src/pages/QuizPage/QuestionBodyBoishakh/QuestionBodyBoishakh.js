import React, { useContext, useEffect, useRef, useState } from 'react'
import styles from './QuestionBodyBoishakh.module.css';
import axios from 'axios'
import { baseUrl, dataContext, portal } from '../../../App'
import { useElapsedTime } from 'use-elapsed-time'
import { colorCleanUp, secondsToMS, translateToBanglaNum } from './questionHelper'
import TimerBoxLinear from '../TimerBoxLinear/TimerBoxLinear'
import CircularTimer from '../CircularTimer/CircularTimer'
import ProgressBar from '../ProgressBar/ProgressBar'
import activityLogSubmission from '../../../helper/activitylog'
import MixUp from './MixUp';
import { useNavigate } from 'react-router-dom';
import PopUpMenu from '../PopUpMenu/PopUpMenu';
import rightAudio from '../../../assets/sound/right.wav'
import wrongAudio from '../../../assets/sound/wrong2.mp3'
import timesUpAudio from '../../../assets/sound/timesUp.mp3'
import timerAudio from '../../../assets/sound/timer.mp3'
import { logEvent } from '../../../helper/gaEvent';
import { handlePushNotification } from '../../../helper/notificationHandler';
import { encryptPayload } from '../../../helper/cryptoHelper';
import CryptoJS from 'crypto-js'

const submitGuard = (() => {
  const axiosPostRef = axios.post;
  const encryptRef = encryptPayload;

  return {
    isIntact: () => axios.post === axiosPostRef && encryptPayload === encryptRef,
    post: (url, data, config) => axiosPostRef.call(axios, url, data, config),
    encrypt: (payload) => encryptRef(payload)
  };
})();


const QuestionBodyBoishakh = ({ eventDetails, finalScore, setFinalScore, setShowResultModal, playerRound }) => {
  const { token, setToken, playerData, setPlayerData, events, setEvents } = useContext(dataContext);
  // const [timerTick, setTimerTick] = useState(new Audio(timerAudio)) 
  const [allQuestions, setAllQuestions] = useState([])
  const [currentQues, setCurrentQues] = useState({})
  const [currentQuesIndex, setCurrentQuesIndex] = useState(null)
  const [isLoadingEnd, setIsLoadingEnd] = useState(false)
  const [loadError, setLoadError] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false)
  // const [totalRightAnswer, setTotalRightAnswer] = useState(0)
  const [totalWrongAnswer, setTotalWrongAnswer] = useState(0)
  const [timerWidth, setTimerWidth] = useState(100)
  const [progressWidth, setProgressWidth] = useState(0)
  const [singleTimerWidth, setsingleTimerWidth] = useState(100)
  const [timerTime, setTimerTime] = useState(eventDetails.allocated_time)
  const [singleTime, setSingleTime] = useState(6)
  const [isPlaying, setIsPlaying] = useState(false);
  const [showPopUp, setShowPopUp] = useState(false);

  const { elapsedTime } = useElapsedTime({ isPlaying });
  const navigate = useNavigate();

  const _rf1 = useRef(0); // Total Right Answer
  const _rf2 = useRef(0); // Total Wrong Answer
  const _sig = useRef(null); // tamper-evident score engine
  const _answeredIds = useRef([]); // serial log of all answered question IDs
  const gameOverRef = useRef(false);

  const tickingElm = useRef(0);
  useEffect(() => {
    axios.get(`${baseUrl}/api/questions/?rules=${eventDetails.id}&portal=${portal}`, {
      headers: { Authorization: `Token ${token}` }
    })
      .then(response => {
        setAllQuestions(response.data)
        console.log(response.data)
        setIsLoadingEnd(true)
        setCurrentQuesIndex(0)
        _sig.current = createScoreEngine({
          questionIdsInOrder: (response.data || []).map(q => q.id)
        })
        tickingElm.current = new Audio(timerAudio)
        tickingElm.current.volume = 0.5;
        tickingElm.current.play()
        tickingElm.current.loop = true;
        localStorage.setItem('quizPlay_lastActiveTime', Date.now());
        submitProgressRecord([]);
      }).catch(() => setLoadError(true))
  }, [])

  // useEffect(() => {
  //   setFinalScore(totalRightAnswer)
  // }, [totalRightAnswer])

  // timerCode
  // let timerTime = eventDetails.allocated_time;
  let remainingWidth = (((timerTime - elapsedTime) / timerTime) * 100).toFixed(2);
  let remainingTime = (((timerTime - elapsedTime))).toFixed(2);

  useEffect(() => {
    setTimerWidth(remainingWidth)
  }, [remainingWidth])

  if (elapsedTime > timerTime) {
    if (isPlaying) {
      setIsPlaying(false)
      gameDone()
    }
  }



  useEffect(() => {
    let msisdn = null;
    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission(`events-${eventDetails.id}`, msisdn);
    logEvent("start_puzzle", {
      puzzle_id: eventDetails.id,
      puzzle_name: eventDetails.events,
    });
    return () => {
      // cleanup function
      console.log("in cleanup")
    }
  }, [])

  // Loading: [Done]
  useEffect(() => {
    if (isLoadingEnd) {
      console.log(currentQues)
      setIsPlaying(true)
    }
  }, [currentQuesIndex])
  useEffect(() => {
    return () => {
      tickingElm.current.pause()
      console.log("in cleanup")
      setIsPlaying(false)
    }
  }, [])

  function submitProgressRecord(questionIds) {
    let lastActiveTime = localStorage.getItem('quizPlay_lastActiveTime');
    let timeTaken = Math.floor(elapsedTime);
    if (lastActiveTime) {
      const wallClock = Math.floor((Date.now() - parseInt(lastActiveTime, 10)) / 1000);
      if (wallClock > 0) timeTaken = wallClock;
    }
    axios.post(`${baseUrl}/api/participant/quizplay_record`, {
      msisdn: playerData?.msisdn,
      category: null,
      time_taken: timeTaken,
      round_number: playerRound + 1,
      event: eventDetails?.id,
      right_count: _rf1.current,
      question_count: questionIds.length,
      serviceType: "Wordly",
      portal: 18,
      round_questions: questionIds
    }, {
      headers: { Authorization: `Token ${token}` }
    });
  }

  function submitFinalScore() {
    // Calculate elapsed time in seconds between Date.now() and lastActiveTime from localStorage
    let lastActiveTime = localStorage.getItem('quizPlay_lastActiveTime');
    let totalTimeTakenLocalStorage = 0;
    if (lastActiveTime) {
      totalTimeTakenLocalStorage = Math.floor((Date.now() - parseInt(lastActiveTime, 10)) / 1000);
    }
    let finalTimeTaken = Math.min(Math.max(totalTimeTakenLocalStorage, Math.floor(elapsedTime)), 180)
    if (finalTimeTaken === 0) return;

    const maxQuestions = allQuestions?.length || 0;
    const derived = _sig.current?.compute({ maxQuestions }) || {
      integrityOk: false,
      rightCount: 0,
      questionCount: 0
    };

    // If integrity fails or engine missing, submit a safe zero score rather than trusting easily-tampered refs/storage.
    let rightCount = derived.integrityOk ? derived.rightCount : 0;
    let questionCount = derived.integrityOk ? derived.questionCount : 0;

    // If submit/encrypt functions are monkey-patched at runtime, submit zero.
    if (!submitGuard.isIntact()) {
      rightCount = 0;
      questionCount = 0;
    }

    // Ensure any downstream consumers (analytics/notifications) use derived values.
    _rf1.current = rightCount;
    _rf2.current = Math.max(0, questionCount - rightCount);

    const payload = {
      msisdn: playerData?.msisdn,
      category: null,
      time_taken: finalTimeTaken,
      round_number: playerRound + 1,
      event: eventDetails?.id,
      right_count: rightCount,
      question_count: questionCount,
      serviceType: "Wordly",
      portal: 18,
      round_questions: _answeredIds.current.slice()
    };

    const encryptedData = submitGuard.encrypt(payload);

    submitGuard.post(`${baseUrl}/api/participant/quizplay_result_submit`, {
      data: encryptedData
    }, {
      headers: { Authorization: `Token ${token}` }
    });

    localStorage.removeItem('quizPlay_lastActiveTime');
    logEvent("complete_puzzle", {
      puzzle_id: eventDetails.id,
      puzzle_name: eventDetails.events,
      score: rightCount,
      time_taken: finalTimeTaken,
    });
    handlePushNotification('realTimeScoreNotification', `আপনার স্কোর ${_rf1.current}`, 'পরের রাউন্ডে আরও বেশি স্কোর করে বিজয়ী হোন', 'খেলুন', `/`, true);
    if (parseInt(playerRound) === 1) {
      handlePushNotification('referNotification', 'বন্ধুকে রেফার করুন', 'Wordly রেফার করলেই টানা ৩ সপ্তাহ পর্যন্ত বোনাস পাবার সুযোগ!', 'রেফার করুন', '/?page=referral', true);
    }
  }

  function gameDone() {
    if (gameOverRef.current) return;
    gameOverRef.current = true;
    submitFinalScore()
    sessionStorage.setItem('quizPlay_eventId', eventDetails.id);
    sessionStorage.setItem('quizPlay_passingScore', eventDetails.passing_score);
    setIsPlaying(false)
    setShowResultModal(true)
    navigate(`../?page=result&eventId=${eventDetails.id}`)
  }

  function singleTimerSubmit() {
    // console.log('singleSubmitted')
    insertData(0, playerData.msisdn, playerRound + 1, currentQues.id, 'notSelected', 'general', eventDetails.id)
    setIsSubmitted(false)
    setTotalWrongAnswer((totalWrongAnswer + 1))
    if (currentQuesIndex < (allQuestions.length - 1)) {
      setCurrentQuesIndex((currentQuesIndex + 1))
    } else {
      gameDone()
    }
  }

  function insertData(isRight, mobile, round, questionId, selectedAns, category, eventId) {
    // insert Data Function
    console.log(isRight, mobile, round, questionId, selectedAns, category, eventId)
    // axios.post(`${baseUrl}/api/participant/`, {
    //   is_right: isRight,
    //   msisdn: mobile,
    //   round_number: round,
    //   question: questionId,
    //   selected_answer: selectedAns,
    //   category: category,
    //   event: eventId,
    //   portal: portal
    // }, {
    //   headers: { Authorization: `Token ${token}` }
    // });
  }
  if (loadError) return <div role="alert"><p>খেলা লোড হয়নি।</p><button onClick={() => navigate('/')}>হোমে ফিরুন</button></div>;

  return (
    <>
      {allQuestions?.length && <MixUp props={{ insertData, playerData, playerRound, eventDetails, setFinalScore, setShowResultModal, gameDone, allQuestions, remainingTime, timerWidth, setShowPopUp, rightAudio, wrongAudio, _rf1, _rf2, recordSolved: (questionId, questionIndex) => {
          _sig.current?.recordSolved(questionId, questionIndex);
          _answeredIds.current.push(questionId);
          if (_answeredIds.current.length % 10 === 0) submitProgressRecord(_answeredIds.current.slice());
        },
        recordSkipped: (questionId, questionIndex) => {
          _sig.current?.recordSkipped(questionId, questionIndex);
          _answeredIds.current.push(questionId);
          if (_answeredIds.current.length % 10 === 0) submitProgressRecord(_answeredIds.current.slice());
        } }} />}
      {showPopUp && <PopUpMenu setShowPopUp={setShowPopUp} eventDetails={eventDetails} />}
      {/* insertData(0, playerData.msisdn, playerRound + 1, currentQues.id, 'notSelected', 'general', eventDetails.id) */}
    </>
  )
}

export default QuestionBodyBoishakh

function createScoreEngine({ questionIdsInOrder }) {
  const qIds = Array.isArray(questionIdsInOrder) ? questionIdsInOrder.slice() : [];

  const secretKey = (() => {
    try {
      const bytes = new Uint8Array(32);
      window.crypto.getRandomValues(bytes);
      return CryptoJS.lib.WordArray.create(bytes);
    } catch {
      return CryptoJS.lib.WordArray.random(32);
    }
  })();

  const events = [];
  let nextIdx = 0;
  let prevMac = '';

  function rand32() {
    try {
      const b = new Uint32Array(1);
      window.crypto.getRandomValues(b);
      return b[0];
    } catch {
      return Math.floor(Math.random() * 0xffffffff);
    }
  }

  function macFor(type, questionId, ts, nonce, prev) {
    const msg = `${type}|${questionId}|${ts}|${nonce}|${prev}`;
    return CryptoJS.HmacSHA256(msg, secretKey).toString(CryptoJS.enc.Hex);
  }

  function record(type, questionId, questionIndex) {
    if (typeof questionIndex !== 'number' || questionIndex !== nextIdx) return false;
    if (qIds.length && qIds[questionIndex] !== questionId) return false;

    const ts = Date.now();
    const nonce = rand32();
    const mac = macFor(type, questionId, ts, nonce, prevMac);

    events.push({ type, questionId, ts, nonce, mac });
    prevMac = mac;
    nextIdx += 1;
    return true;
  }

  function verify() {
    let prev = '';
    for (const e of events) {
      const expected = macFor(e.type, e.questionId, e.ts, e.nonce, prev);
      if (expected !== e.mac) return false;
      prev = e.mac;
    }
    return true;
  }

  function compute({ maxQuestions }) {
    const maxQ = typeof maxQuestions === 'number' ? Math.max(0, maxQuestions) : qIds.length;
    const integrityOk = verify();
    if (!integrityOk) {
      return { integrityOk: false, rightCount: 0, questionCount: 0 };
    }

    const solved = new Set();
    const skipped = new Set();
    for (const e of events) {
      if (e.type === 'SOLVED') solved.add(e.questionId);
      if (e.type === 'SKIPPED') skipped.add(e.questionId);
    }

    const answered = new Set([...solved, ...skipped]);

    // Lenient "absurd speed" gate: clamp only in extreme cases.
    if (events.length >= 6) {
      const durationMs = events[events.length - 1].ts - events[0].ts;
      if (durationMs >= 0 && durationMs < 800) {
        return { integrityOk: false, rightCount: 0, questionCount: 0 };
      }
    }

    const rightCount = Math.min(solved.size, maxQ);
    const questionCount = Math.min(answered.size, maxQ);

    return { integrityOk: true, rightCount, questionCount };
  }

  return {
    recordSolved: (questionId, questionIndex) => record('SOLVED', questionId, questionIndex),
    recordSkipped: (questionId, questionIndex) => record('SKIPPED', questionId, questionIndex),
    compute
  };
}
