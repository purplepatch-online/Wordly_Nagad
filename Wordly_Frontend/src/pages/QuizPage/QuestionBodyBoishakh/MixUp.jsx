import { gsap } from 'gsap'
import React, { useEffect, useRef, useState } from 'react'
import $ from 'jquery';
import './MixUp.css'
import { Draggable } from 'gsap/Draggable';
import { words_filter } from './words';
import TimerBoxLinear from '../TimerBoxLinear/TimerBoxLinear';
import { IoArrowUndoOutline } from "react-icons/io5";
import { getTimeInBangla, secondsToMS, translateToBanglaNum, translateToBanglaNumOnlyDigit } from './questionHelper';
import { splitWordPreservingModifiers } from './helperFunc';
const MixUp = ({ props }) => {
  gsap.registerPlugin(Draggable);
  const [totalRightAnswer, setTotalRightAnswer] = useState(0)
  const currentScore = useRef(0);
  const { insertData, playerData, playerRound, eventDetails, setFinalScore, gameDone, allQuestions, remainingTime, timerWidth, setShowPopUp, rightAudio, wrongAudio, _rf1, _rf2, recordSolved, recordSkipped } = props;
  var wordArr, mixedArr, // arrays that hold the original and jumbled letters
    currentTile, // updated when you pickup a tile
    emptySlot; // holds the X position of the empty slot
  const currentQuestionIndex = useRef(0);
  var i = 1;
  // ************** Customization ****************************
  let questionsIdLocal = 2107;
  let noOfLetter = 5;

  var tileFrontImage = 'url(/front.png)'
  var tileShadeImage = 'url(https://assets.codepen.io/721952/tileShade.png)'

  var successBackground = 'rgba(60,250,60,0.8)'
  var letterColor = '#430676'

  useEffect(() => {
    setFinalScore(totalRightAnswer)
  }, [totalRightAnswer])

  useEffect(() => {
    // Current time tracking is handled by parent's useElapsedTime
  }, [])

  var cellSize = 50;
  var cellDistance = cellSize + 6;
  var divWidth = $('.slotAndTiles').width();
  var leftSide = ((divWidth - ((cellDistance * 4) + cellSize)) / 2);
  function deal() {
    // wordArr = words_filter.splice(gsap.utils.random(0, words_filter.length - 1, 1), 1).toString().toUpperCase().split('') // pull a random word, convert to upper case, then separate chars into an array
    // wordArr = allQuestions[currentQuestionIndex].question.toString().toUpperCase().split('') // pull a random word, convert to upper case, then separate chars into an array
    wordArr = splitWordPreservingModifiers(allQuestions[currentQuestionIndex.current].question)
    let a = wordArr;
    leftSide = ((divWidth - ((cellDistance * (a.length - 1)) + cellSize)) / 2);
    let sameArr = true;
    while (sameArr) {
      // wordArr = a.toUpperCase().split('')
      mixedArr = gsap.utils.shuffle(gsap.utils.shuffle(gsap.utils.shuffle([...wordArr]))); // create a second array and triple shuffle its contents
      if (wordArr.join('') != mixedArr.join('')) { sameArr = false; }
    }
    noOfLetter = a.length
    let j = noOfLetter;

    let slotsHtml = ``;
    let tilesHtml = ``;
    while (j) {
      slotsHtml = `<div class="slot" id="s${j}"></div> ` + slotsHtml;
      tilesHtml = `<div class="tile" id="t${j}">
        <div class="tileShade"></div>
        <div class="tileFront"></div>
      </div> `+ tilesHtml;
      j--;
    }
    let slotAndTiles = slotsHtml + tilesHtml;
    document.querySelector('.slotAndTiles').innerHTML = slotAndTiles;

    gsap.timeline()
      .set('.slot', { width: cellSize, height: 110, borderRadius: 10, background: successBackground, top: 50, left: leftSide, x: (i) => i * cellDistance })
      .set('.tile', { width: cellSize - 4, height: 106, top: 52, left: leftSide + 2, x: (i) => i * cellDistance, color: letterColor, fontSize: 30, lineHeight: '80px', textAlign: 'center' })
      .set('.tileFront', { width: cellSize - 8, height: 102, pointerEvents: 'none', borderRadius: 8, overflow: 'hidden', backgroundSize: 'cover', backgroundImage: tileFrontImage })
      .set('.tileShade', { width: cellSize - 8, height: 102, pointerEvents: 'none', backgroundSize: 'cover', backgroundImage: tileShadeImage, y: 2, scale: 1.1, opacity: 0.8 })

    Draggable.create('.tile', { onPress: (t) => { pickup(t) }, onDrag: drag, onRelease: drop });



    gsap.timeline()
      .set('.tileFront', { innerHTML: (i) => mixedArr[i], userSelect: 'none' })
      .fromTo('.tile', { x: (i) => i * cellDistance, opacity: 0 }, { duration: 0.1, opacity: 1, stagger: 0.06, ease: 'power1.inOut' }, 0)
      .fromTo('.tile', { y: 50, rotation: 0.05 }, { duration: 0.3, y: 0, rotation: 0, stagger: 0.06, ease: 'power4.out' }, 0)
      .to('.slot', { duration: 0.1, background: '#FF7B33' }, 0)
      .call(function () {
        for (var i = 1; i <= noOfLetter; i++) Draggable.get('#t' + i).enable(); //enable tile dragging (disabled on correct answer + time-out)
        checkAnswer(); //check to see if any tiles are already in the correct slot
      }, null, 0.4);



  }


  function pickup(t) { // on press, set vars and animate tile lifting up
    currentTile = t.target;
    emptySlot = gsap.getProperty(currentTile, 'x');
    gsap.timeline({ defaults: { duration: 0.2, overwrite: true, ease: 'power3.out' } })
      .to($(currentTile).children('.tileFront')[0], { scale: 1.1 }, 0)
      .to($(currentTile).children('.tileShade')[0], { y: 30, opacity: 0.4, scale: 1 }, 0)
  }


  function drag() {
    for (var i = 1; i <= noOfLetter; i++) {
      if (currentTile.id.substr(-1) != String(i)) {
        var t = '#t' + i;
        let targetTile = document.querySelector(t);

        // Skip if tile is already animating or we're currently swapping
        if (targetTile.isAnimating) continue;

        if (Draggable.hitTest(currentTile, t, 40)) {
          // Mark tile as animating
          targetTile.isAnimating = true;

          gsap.timeline({
            onComplete: () => {
              targetTile.isAnimating = false;
            }
          })
            .to(t, {
              duration: 0.1,
              y: () => gsap.getProperty(currentTile, 'y') < 0 ? 66 : -66,
              ease: 'slow(0.7,0.7)',
              repeat: 1,
              yoyo: true,
              zIndex: 100
            })
            .to(t, {
              duration: 0.2,
              x: emptySlot,
              ease: 'power2.inOut'
            }, "<");

          emptySlot = gsap.getProperty(t, 'x');
          break; // Exit loop after finding first hit
        }
      }
    }
  }


  function drop() { // on release, put current tile in the empty slot
    gsap.timeline({ defaults: { duration: 0.1, overwrite: true, ease: 'power1.in' }, onComplete: () => { checkAnswer() } })
      .to(currentTile, { x: emptySlot, y: 0 }, 0)
      .to($(currentTile).children('.tileFront')[0], { scale: 1 }, 0)
      .to($(currentTile).children('.tileShade')[0], { y: 2, opacity: 0.8, scale: 1.1 }, 0)
  }


  function checkAnswer() {
    var arr = new Array(2000);
    for (var i = 1; i <= noOfLetter; i++) {
      arr.splice(gsap.getProperty('#t' + i, 'x'), 1, $('#t' + i).children('.tileFront').html());
    }

    // Convert arr to proper array of characters by removing empty elements
    let currentArr = arr.filter(x => x !== undefined);

    // Compare each character unit
    for (var j = 0; j < noOfLetter; j++) {
      if (wordArr[j] === currentArr[j]) {
        gsap.to('#s' + (j + 1), { duration: 0.33, ease: 'bounce.out', background: successBackground });
      } else {
        gsap.to('#s' + (j + 1), { duration: 0.3, background: '#FF7B33' });
      }
    }

    // Compare full words
    if (wordArr.join('') === currentArr.join('')) {
      currentTile = emptySlot = undefined
      for (var i = 1; i <= noOfLetter; i++) Draggable.get('#t' + i).disable(); // disable all tiles
      recordSolved?.(allQuestions[currentQuestionIndex.current].id, currentQuestionIndex.current)
      insertData(1, playerData.msisdn, playerRound + 1, allQuestions[currentQuestionIndex.current].id, 'solved', allQuestions[currentQuestionIndex.current]?.category, eventDetails.id)
      var n = currentScore.current;
      let result = n + 1;
      new Audio(rightAudio).play()
      sessionStorage.setItem('quizPlay_totalRightScore', result);
      _rf1.current = result;
      setTotalRightAnswer(result)
      currentScore.current += 1;
      // $('.correctN').html(n += 1); // add to correct number tally
      // $('.correctList').append(arr.join('') + '<br>'); // add to list of correct words

      currentQuestionIndex.current++;
      gsap.timeline({
        onComplete: () => {
          if (currentQuestionIndex.current < allQuestions.length) {
            deal();
          } else {
            gameDone();
          }
        }
      }) // success animation, then deal() new letter tiles
        // .to('.timePlus', { duration: 0.1, opacity: 1, yoyo: true, repeat: 1, repeatDelay: 0.4 }, 0)
        // .fromTo('.timePlus', { scale: 0, rotation: 0.1 }, { duration: 0.3, scale: 1, rotation: 0, ease: 'back.out(3)' }, 0)
        .to('.slot', { duration: 0.2, background: '#FF7B33', overwrite: true }, 0)
        .to('.tile', { duration: 0.35, scale: 1.16, ease: 'back.inOut(7)' }, 0.1)
        .to('.tile', { duration: 0.2, opacity: 0, scale: 1, ease: 'power1.inOut' }, 0.8)
    }
  }
  useEffect(() => {
    cellSize = 50;
    cellDistance = cellSize + 6;
    divWidth = $('.slotAndTiles').width();
    leftSide = ((divWidth - ((cellDistance * 4) + cellSize)) / 2);

    deal();
    insertData(0, playerData.msisdn, playerRound + 1, 2107, 'initial', 'general', eventDetails.id);
    _rf1.current = 0;
    _rf2.current = 0;
    sessionStorage.setItem('quizPlay_totalRightScore', 0);
    sessionStorage.setItem('quizPlay_totalWrongScore', 0);
  }, [])
  function skipQuestion() {
    recordSkipped?.(allQuestions[currentQuestionIndex.current].id, currentQuestionIndex.current)
    insertData(0, playerData.msisdn, playerRound + 1, allQuestions[currentQuestionIndex.current].id, 'skipped', allQuestions[currentQuestionIndex.current]?.category, eventDetails.id)
    _rf2.current += 1;
    sessionStorage.setItem('quizPlay_totalWrongScore', Number(sessionStorage.getItem('quizPlay_totalWrongScore')) + 1);
    new Audio(wrongAudio).play()
    currentQuestionIndex.current++;
    if (currentQuestionIndex.current < allQuestions.length) {
      deal();
    } else {
      gameDone();
    }
  }
  return (
    <>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', paddingTop: '6%' }}><img src={require('./logo.png')} alt="" style={{ width: '35%', margin: '0 auto' }} />  </div>
      <div style={{ width: '100%', padding: '16px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '6px' }}>
        <div className="timer-container">
          <div className="timer-bar" style={{ width: `${timerWidth}%` }}></div>
        </div>
        <img src={require('./box.png')} alt="" style={{ width: '24px', height: '24px' }} onClick={() => setShowPopUp(true)} />
      </div>
      {/* <div className="quiz_navbar">
        <div className="backBtn" alt="" srcSet="" onClick={() => { sessionStorage.removeItem("login_event_id"); window.location.href = "../"; }} ><IoArrowUndoOutline /></div>
      </div> */}
      <div style={{ display: 'flex', alignItems: 'center', position: 'relative', margin: '16px', border: '2px solid #fff', borderRadius: '6px', gap: '16px', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', position: 'relative', margin: '16px', borderRadius: '6px', gap: '16px' }}>
          <div className="correctHead">স্কোর:</div>
          <div className="correctN" style={{ fontSize: '18px', color: '#fff' }}>{translateToBanglaNumOnlyDigit(currentScore.current)}</div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', position: 'relative', margin: '16px', borderRadius: '6px', width: '100px', color: '#fff', justifyContent: 'space-between', fontFamily: 'ContinuumBold', fontWeight: '600' }}>
          <div>সময়:</div>
          <div className="">{getTimeInBangla(secondsToMS(remainingTime))}</div>
        </div>
      </div>
      {/* <div style={{ height: '4dvh', width: '95%', position: 'relative', maxHeight: '24px', margin: '5% auto' }}>
        <TimerBoxLinear timerWidth={timerWidth} outerBorderColor="#fff" innerColor="#257dff"></TimerBoxLinear>
      </div> */}
      <div className="background"></div>
      <div className="slotAndTiles">
        <div className="slot" id="s1"></div>
        <div className="slot" id="s2"></div>
        <div className="slot" id="s3"></div>
        <div className="slot" id="s4"></div>
        <div className="slot" id="s5"></div>


        <div className="tile" id="t1">
          <div className="tileShade"></div>
          <div className="tileFront">H</div>
        </div>
        <div className="tile" id="t2">
          <div className="tileShade"></div>
          <div className="tileFront">O</div>
        </div>
        <div className="tile" id="t3">
          <div className="tileShade"></div>
          <div className="tileFront">U</div>
        </div>
        <div className="tile" id="t4">
          <div className="tileShade"></div>
          <div className="tileFront">S</div>
        </div>
        <div className="tile" id="t5">
          <div className="tileShade"></div>
          <div className="tileFront">E</div>
        </div>
      </div>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', marginTop: '18%' }}>
        <button onClick={skipQuestion} style={{ backgroundColor: '#fff0', color: '#fff', padding: '4px 26px', borderRadius: '26px', fontWeight: 500, fontSize: '14px', border: '2px solid #fff' }}>স্কিপ করুন</button>
      </div>
    </>
  )
}

export default MixUp
