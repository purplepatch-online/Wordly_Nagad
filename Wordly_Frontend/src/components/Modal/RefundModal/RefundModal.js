/* eslint-disable no-unused-vars */
import React, { useContext, useEffect, useState } from 'react'
import Modal from 'react-bootstrap/Modal';
import '../../../assets/css/modal.css'
import './RefundModal.css'
import { baseUrl, dataContext, portal } from '../../../App';
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
import axios from "axios";
import Spinner from "react-bootstrap/Spinner";

const RefundModal = ({ showRefundModal, setShowRefundModal, setToggleToUpdate, toggleToUpdate, setShowUnSubscriptionModal }) => {
  const { token, setToken, playerData, setPlayerData, events, setEvents } = useContext(dataContext);
  const [selectedRefund, setSelectedRefund] = useState('unsubscribe')
  const [showError, setShowError] = useState(false)
  const [reason, setReason] = useState('unsubscribe')
  const [mainReason, setMainReason] = useState('rulesNotClear');
  const [input, setInput] = useState('');
  const [errorOutLine, setErrorOutLine] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  function hideModalOperation() {
    setShowRefundModal(false)
  }
  function submitOperation() {
    if (input) {
      setIsLoading(true)
      const serviceTypeMap = {
        unsubscribe: 'Wordly',
        unsubscribe_spellingbee: 'SpellingBee',
        unsubscribe_memorymatch: 'MemoryMatch',
        unsubscribe_sudoku_easy: 'SudokuEasy',
        unsubscribe_sudoku_medium: 'SudokuMedium',
        unsubscribe_sudoku_hard: 'SudokuHard',
        unsubscribe_sudoku_expert: 'SudokuExpert'
      };
      const serviceType = serviceTypeMap[selectedRefund] || 'Wordly';
      axios
        .get(`${baseUrl}/wordly/subscription/cancel/?portal=${portal}&reason=${mainReason}_${input}&serviceType=${serviceType}`, {
          headers: {
            Authorization: `Token ${token}`,
          }
        })
        .then((response) => {
          setIsLoading(false)
          console.log(response)
          // setToken(null)
          // sessionStorage.setItem('AuthToken', '')
          // setPlayerData({})
          if (response?.data?.errorCode) {
            setShowError(true)
            return
          } else {
            activityLogSubmission("unsubscribe-success", playerData?.msisdn);
            
            setShowError(false)
            setToggleToUpdate(!toggleToUpdate)
            setShowRefundModal(false)
            setShowUnSubscriptionModal(true)
          }

        });
    } else {
      setErrorOutLine(true)
    }
  }

  const onOptionChange = e => {
    setSelectedRefund(e.target.value)
  }
  useEffect(() => {
    let msisdn = null;

    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("refund", msisdn);
    analyticEvent('refundUnsubscribe', 'refundUnsubscribe-view')
  }, [])
  useEffect(() => {
    const subscriptionMap = [
      { key: 'isSubscribe', value: 'unsubscribe' },
      { key: 'isSubscribeSpellingBee', value: 'unsubscribe_spellingbee' },
      { key: 'isSubscribeMemoryMatch', value: 'unsubscribe_memorymatch' },
      { key: 'isSubscribeSudokuEasy', value: 'unsubscribe_sudoku_easy' },
      { key: 'isSubscribeSudokuMedium', value: 'unsubscribe_sudoku_medium' },
      { key: 'isSubscribeSudokuHard', value: 'unsubscribe_sudoku_hard' },
      { key: 'isSubscribeSudokuExpert', value: 'unsubscribe_sudoku_expert' }
    ];
    const found = subscriptionMap.find(({ key }) => playerData?.[key]);
    if (found) setSelectedRefund(found.value);
  }, []);
  return (
    <>
      <Modal show={showRefundModal} centered dialogClassName="modal-dialog" contentClassName="modalContent" onHide={hideModalOperation}>
        <Modal.Header closeButton >
          <Modal.Title>আনসাবস্ক্রাইব</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <>
            <img src={playerData?.avatar_img
              ? `${baseUrl}${playerData?.avatar_img}`
              : require(`../../../assets/avatar/avatar${playerData?.avatar_id ? playerData.avatar_id : 1
                }.png`)} className="refundProfileImg" alt="" srcSet="" />
            <div className="detailBox text-center">
              <div className="detailName">{((playerData?.name) ? playerData.name : '')}</div>
              <div className="refundPlayerMobile">{((playerData?.id) ? `0${(playerData.msisdn).toString().slice(-10)}` : '-')}</div>
            </div>
            <div className="radioBox mt-2">
              {/* <div className="refundBox">
                <input type="radio" id="refund1" name="refund" value="refund" checked={selectedRefund === 'refund'} onChange={onOptionChange} />
                <label htmlFor="refund1" className='mx-2'>Refund</label>
              </div> */}
              {playerData?.isSubscribe && <div className="unsubscribeBox">
                  <input type="radio" id="refund2" name="refund" value="unsubscribe" checked={selectedRefund === 'unsubscribe'} onChange={onOptionChange} />
                  <label htmlFor="refund2" className='mx-2'>Wordly</label><br />
                </div>}
              {playerData?.isSubscribeSpellingBee && <div className="unsubscribeBox">
                <input type="radio" id="refund1" name="refund" value="unsubscribe_spellingbee" checked={selectedRefund === 'unsubscribe_spellingbee'} onChange={onOptionChange} />
                <label htmlFor="refund1" className='mx-2'>SpellingBee</label>
              </div>}
            {playerData?.isSubscribeMemoryMatch && <div className="unsubscribeBox">
                <input type="radio" id="refund3" name="refund" value="unsubscribe_memorymatch" checked={selectedRefund === 'unsubscribe_memorymatch'} onChange={onOptionChange} />
                <label htmlFor="refund3" className='mx-2'>MemoryMatch</label>
              </div>}
              {playerData?.isSubscribeSudokuEasy && <div className="unsubscribeBox">
                <input type="radio" id="refund4" name="refund" value="unsubscribe_sudoku_easy" checked={selectedRefund === 'unsubscribe_sudoku_easy'} onChange={onOptionChange} />
                <label htmlFor="refund4" className='mx-2'>SudokuStarter</label>
              </div>}
              {playerData?.isSubscribeSudokuMedium && <div className="unsubscribeBox">
                <input type="radio" id="refund5" name="refund" value="unsubscribe_sudoku_medium" checked={selectedRefund === 'unsubscribe_sudoku_medium'} onChange={onOptionChange} />
                <label htmlFor="refund5" className='mx-2'>SudokuAdvanced</label>
              </div>}
              {playerData?.isSubscribeSudokuHard && <div className="unsubscribeBox">
                <input type="radio" id="refund6" name="refund" value="unsubscribe_sudoku_hard" checked={selectedRefund === 'unsubscribe_sudoku_hard'} onChange={onOptionChange} />
                <label htmlFor="refund6" className='mx-2'>SudokuChampion</label>
              </div>}
              {playerData?.isSubscribeSudokuExpert && <div className="unsubscribeBox">
                <input type="radio" id="refund7" name="refund" value="unsubscribe_sudoku_expert" checked={selectedRefund === 'unsubscribe_sudoku_expert'} onChange={onOptionChange} />
                <label htmlFor="refund7" className='mx-2'>SudokuPro</label>
              </div>}

            </div>

            <div className="mt-3">
              <label htmlFor="reasons">কারণ:</label>
              {/* {(selectedRefund === 'refund') && <select name="reasons" id="reasons" className="refundSelect">
                <option value="r2">সার্ভিসে সমস্যা</option>
                <option value="r3">কুইজের প্রশ্নে সমস্যা</option>
                <option value="r4">প্রাইজ পাইনি</option>
              </select>} */}
              { <select name="reasons" id="reasons" className="refundSelect" value={mainReason} onChange={(e) => { setMainReason(e.target.value) }}>
                <option value="rulesNotClear">নিয়ম বুঝিনি</option>
                <option value="questionHard">প্রশ্ন অনেক কঠিন</option>
                <option value="didnotGetPrize">প্রাইজ পাইনি</option>
                <option value="otherReason">অন্যান্য</option>
              </select>}
            </div>
            <div style={{ width: '80%' }} className="mt-2">
              <label htmlFor="detailsReason">বিস্তারিত*:</label>
              <textarea name="detailsReason" id="detailsReason" rows="5"
                className={`refundTextArea ${(errorOutLine) ? 'requiredErrorOutline' : ''}`} value={input} onInput={e => { setInput(e.target.value); setErrorOutLine(false) }}></textarea>
            </div>
            {showError && <div style={{ color: "#ff0000", textAlign: 'center', fontWeight: 600 }}>*Unsubscription Failed</div>}
          </>
        </Modal.Body>
        <Modal.Footer>
          <button type="button" className="btn numberSubmit" onClick={submitOperation}>
            {isLoading ? (
              <Spinner animation="border" variant="light" size="sm" />
            ) : (
              "Submit"
            )}
          </button>
        </Modal.Footer>
      </Modal>
    </>
  )
}

export default RefundModal