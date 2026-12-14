import React, { useContext, useEffect, useRef, useState } from 'react'
import axios from 'axios'
import { baseUrl, dataContext, portal } from '../../../App'
import { useElapsedTime } from 'use-elapsed-time'
import { colorCleanUp, secondsToMS, translateToBanglaNum } from './questionHelper'
import activityLogSubmission from '../../../helper/activitylog'
import { useNavigate } from 'react-router-dom';
import SpellingGamePlay from './SpellingGamePlay/SpellingGamePlay'
import PopUpMenu from '../PopUpMenu/PopUpMenu'
import rightAudio from '../../../assets/sound/right.wav'
import wrongAudio from '../../../assets/sound/wrong2.mp3'
import timesUpAudio from '../../../assets/sound/timesUp.mp3'
import timerAudio from '../../../assets/sound/timer.mp3'
import { logEvent } from '../../../helper/gaEvent'
import { handlePushNotification } from '../../../helper/notificationHandler'
import { encryptPayload } from '../../../helper/cryptoHelper'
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

const getServiceTypeFromEventId = (id) => {
  if (id === 67 || id === 79) return "Wordly";
  if (id === 134) return "SpellingBee";
  if (id === 151) return "MemoryMatch";
  return "Wordly";
};


const QuestionBodySpelling = ({ eventDetails, finalScore, setFinalScore, setShowResultModal, playerRound }) => {
  const { token, setToken, playerData, setPlayerData, events, setEvents } = useContext(dataContext);
  const [allQuestions, setAllQuestions] = useState([])
  const [currentQues, setCurrentQues] = useState({})
  const [currentQuesIndex, setCurrentQuesIndex] = useState(null)
  const [isLoadingEnd, setIsLoadingEnd] = useState(false)
  const [loadError, setLoadError] = useState(false);
  const [timerWidth, setTimerWidth] = useState(100)
  const [timerTime, setTimerTime] = useState(eventDetails.allocated_time)
  const [isPlaying, setIsPlaying] = useState(false);
  const [showPopUp, setShowPopUp] = useState(false);
  const { elapsedTime } = useElapsedTime({ isPlaying });
  const navigate = useNavigate();

  const _rf1 = useRef(0); // Total Right Answer
  const _rf2 = useRef(0); // Total Wrong Answer
  const _sig = useRef(null); // tamper-evident score engine
  const _totalClicks = useRef(0);
  const _totalWordLength = useRef(0);
  const _wordsFound = useRef(0);

  const tickingElm = useRef(0);
  useEffect(() => {
    axios.get(`${baseUrl}/api/questions/?rules=${eventDetails.id}&portal=${portal}`, {
      headers: { Authorization: `Token ${token}` }
    })
      .then(response => {
        setAllQuestions(response.data)
        setIsLoadingEnd(true)
        setCurrentQuesIndex(0)
        _sig.current = createSpellingScoreEngine()
        tickingElm.current = new Audio(timerAudio)
        tickingElm.current.volume = 0.5;
        tickingElm.current.play()
        tickingElm.current.loop = true;
        submitProgressRecord(response.data.map(q => q.id));
      }).catch(() => setLoadError(true))
  }, [])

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
    }
  }, [])

  // Loading: [Done]
  useEffect(() => {
    if (isLoadingEnd) {
      if (allQuestions.length <= 0) {
        navigate('../', { replace: true })
      } else {
        setIsPlaying(true)
      }
    }
  }, [currentQuesIndex])



  function gameDone() {
    submitFinalScore()
    sessionStorage.setItem('quizPlay_eventId', eventDetails.id);
    sessionStorage.setItem('quizPlay_passingScore', eventDetails.passing_score);
    setIsPlaying(false)
    setShowResultModal(true)
    navigate(`../?page=result&eventId=${eventDetails.id}`)
  }
  useEffect(() => {
    return () => {
      tickingElm.current.pause()
    }
  }, [])

  function submitProgressRecord(roundQuestions) {
    axios.post(`${baseUrl}/api/participant/quizplay_record`, {
      msisdn: playerData?.msisdn,
      category: null,
      time_taken: Math.floor(elapsedTime),
      round_number: playerRound + 1,
      event: eventDetails?.id,
      right_count: _sig.current?.compute()?.rightCount ?? _rf1.current,
      question_count: 1,
      serviceType: "SpellingBee",
      portal: 18,
      round_questions: roundQuestions
    }, {
      headers: { Authorization: `Token ${token}` }
    });
  }

  function submitFinalScore() {
    let lastActiveTime = localStorage.getItem('quizPlay_lastActiveTime');
    let totalTimeTakenLocalStorage = 0;
    if (lastActiveTime) {
      totalTimeTakenLocalStorage = Math.floor((Date.now() - parseInt(lastActiveTime, 10)) / 1000);
    }
    let finalTimeTaken = Math.min(Math.max(totalTimeTakenLocalStorage, Math.floor(elapsedTime)), 180)
    if (finalTimeTaken === 0) return;

    const derived = _sig.current?.compute() || { integrityOk: false, rightCount: 0 };
    let rightCount = derived.integrityOk ? derived.rightCount : 0;

    // If submit/encrypt functions are monkey-patched at runtime, submit zero.
    if (!submitGuard.isIntact()) rightCount = 0;

    // Keep existing downstream behavior consistent (notifications/analytics).
    _rf1.current = rightCount;

    const payload = {
      msisdn: playerData?.msisdn,
      category: null,
      time_taken: finalTimeTaken,
      round_number: playerRound + 1,
      event: 134,
      right_count: rightCount,
      question_count: 1,
      serviceType: "SpellingBee",
      portal: 18,
      round_questions: `${_totalWordLength.current}_${_totalClicks.current}`
    };

    const encryptedData = submitGuard.encrypt(payload);

    submitGuard.post(`${baseUrl}/api/participant/quizplay_result_submit`, {
      data: encryptedData
    }, {
      headers: { Authorization: `Token ${token}` }
    });

    localStorage.removeItem('quizPlay_lastActiveTime');
    logEvent("complete_puzzle", {
      puzzle_id: eventDetails?.id || 134,
      puzzle_name: "SpellingBee",
      score: rightCount,
      time_taken: finalTimeTaken,
    });
    handlePushNotification('realTimeScoreNotification', `আপনার স্কোর ${_rf1.current}`, 'পরের রাউন্ডে আরও বেশি স্কোর করে বিজয়ী হোন', 'খেলুন', `/`, true);
    if (parseInt(playerRound) === 1) {
      handlePushNotification('referNotification', 'বন্ধুকে রেফার করুন', 'Wordly রেফার করলেই টানা ৩ সপ্তাহ পর্যন্ত বোনাস পাবার সুযোগ!', 'রেফার করুন', '/?page=referral', true);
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
      {/* {allQuestions?.length && <MixUp props={{ insertData, playerData, playerRound, eventDetails, setFinalScore, setShowResultModal, gameDone,allQuestions,remainingTime,timerWidth }} />} */}
      {/* <>Hello from spelling</> */}
      {(allQuestions?.length > 0) && <SpellingGamePlay props={{ insertData, playerData, playerRound, eventDetails, setFinalScore, setShowResultModal, gameDone, allQuestions, remainingTime, timerWidth, setShowPopUp, rightAudio, wrongAudio, _rf1, _rf2, recordFoundWord: (word) => {
          _sig.current?.recordFoundWord(word);
          _totalWordLength.current += word.length;
          _wordsFound.current += 1;
          if (_wordsFound.current % 5 === 0) submitProgressRecord(`${_totalWordLength.current}_${_totalClicks.current}`);
        },
        onLetterClick: () => { _totalClicks.current += 1; },
        getDerivedRightCount: () => _sig.current?.compute()?.rightCount ?? 0 }} />}
      {showPopUp && <PopUpMenu setShowPopUp={setShowPopUp} eventDetails={eventDetails} />}
    </>
  )
}

export default QuestionBodySpelling

function createSpellingScoreEngine() {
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

  function macFor(type, word, ts, nonce, prev) {
    const msg = `${type}|${word}|${ts}|${nonce}|${prev}`;
    return CryptoJS.HmacSHA256(msg, secretKey).toString(CryptoJS.enc.Hex);
  }

  function recordFoundWord(wordRaw) {
    if (typeof wordRaw !== 'string') return false;
    const word = wordRaw.trim().toLowerCase();
    if (!/^[a-z]{3,20}$/.test(word)) return false;

    const ts = Date.now();
    const nonce = rand32();
    const mac = macFor('FOUND', word, ts, nonce, prevMac);

    events.push({ type: 'FOUND', word, ts, nonce, mac });
    prevMac = mac;
    return true;
  }

  function verify() {
    let prev = '';
    for (const e of events) {
      const expected = macFor(e.type, e.word, e.ts, e.nonce, prev);
      if (expected !== e.mac) return false;
      prev = e.mac;
    }
    return true;
  }

  function compute() {
    const integrityOk = verify();
    if (!integrityOk) return { integrityOk: false, rightCount: 0 };

    const uniqueWords = new Set();
    for (const e of events) {
      if (e.type === 'FOUND') uniqueWords.add(e.word);
    }
    return { integrityOk: true, rightCount: uniqueWords.size };
  }

  return { recordFoundWord, compute };
}
