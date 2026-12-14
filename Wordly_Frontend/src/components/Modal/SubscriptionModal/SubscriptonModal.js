import React, { useContext, useEffect } from 'react'
import Modal from 'react-bootstrap/Modal';
import { useNavigate } from 'react-router-dom';
import './SubscriptionModal.css'
import '../../../assets/css/modal.css'
import { dataContext } from '../../../App';
import { fetchPaymentHistory } from '../../../services';
import { pixelPurchase, getServicePrice, getServiceNameBn } from '../../../helper/metaPixel';
import { getTikTokCommerceProperties, tiktokTrack } from '../../../helper/tiktokPixel';
import activityLogSubmission from '../../../helper/activitylog';

// Trust the stashed checkout only within 10 minutes of initiating it, so a stale
// localStorage entry from an old, abandoned flow never mislabels a new success.
const CHECKOUT_WINDOW_MS = 10 * 60 * 1000;

// The sudoku board reads this on mount, so the player lands on the very level
// they just subscribed to instead of the default 'easy'.
const SUDOKU_DIFFICULTY = {
  SudokuEasy: 'easy',
  SudokuMedium: 'medium',
  SudokuHard: 'hard',
  SudokuExpert: 'expert',
};

const SubscriptionModal = ({
  showSubscriptionModal,
  setShowSubscriptionModal,
  setShowGameSelectionModal,
  setShowDifficultyModal,
  setActiveBottom,
}) => {
  const { token } = useContext(dataContext);
  const navigate = useNavigate();

  // Service type is stashed in localStorage at checkout initiation; it survives
  // the external Nagad redirect back to the app with ?status=SUCCEEDED.
  const checkout = (() => {
    try { return JSON.parse(localStorage.getItem("subscription_checkout")) || {}; }
    catch (e) { return {}; }
  })();
  const isCheckoutFresh = checkout?.time && (Date.now() - checkout.time) <= CHECKOUT_WINDOW_MS;
  const serviceType = isCheckoutFresh ? checkout.serviceType : null;
  const serviceNameBn = serviceType ? getServiceNameBn(serviceType) : "";

  function hideModalOperation() {
    setShowSubscriptionModal(false);
    localStorage.removeItem("subscription_checkout");
  }

  // Entry point for the game the player just paid for — mirrors the banner
  // handlers in BannerPart3. Null for an unknown/absent service type, which also
  // keeps the খেলুন button from rendering as a dead control.
  function getPlayAction(type) {
    if (!type) return null;
    if (type === "Wordly") return () => setShowGameSelectionModal?.(true);
    if (type === "MemoryMatch") return () => setShowDifficultyModal?.(true);
    if (type === "SpellingBee") return () => navigate("/quiz/?eventId=134");
    if (SUDOKU_DIFFICULTY[type]) {
      return () => {
        sessionStorage.setItem("sudokuDifficulty", SUDOKU_DIFFICULTY[type]);
        navigate("/sudoku-play");
      };
    }
    return null;
  }

  const playAction = getPlayAction(serviceType);

  function handleKhelunBtnClick() {
    activityLogSubmission(`subscription_success_khelun-${serviceType}`);
    hideModalOperation();
    playAction();
  }

  // Route into the existing subscription screen (HomePageV3 renders it for
  // activeBottom === "subscription"), so a player who has just subscribed has
  // a visible way back to manage or cancel it.
  function handleManageBtnClick() {
    activityLogSubmission(`subscription_success_manage-${serviceType}`);
    hideModalOperation();
    setActiveBottom?.("subscription");
  }

  // Fire the Meta Pixel Purchase conversion ONLY after the payment is confirmed
  // complete — a ?status=SUCCEEDED redirect alone is not proof, so verify against
  // the payment history that a payment for this service type actually landed today.
  // Guarded per checkout timestamp so a re-render / re-mount never double-counts.
  useEffect(() => {
    if (!showSubscriptionModal || !serviceType || !token) return;
    const triggerKey = `purchase_fired_${checkout?.time || 'na'}`;
    if (sessionStorage.getItem(triggerKey)) return;

    fetchPaymentHistory(token)
      .then((res) => {
        const today = new Date().toLocaleDateString('en-CA'); // YYYY-MM-DD (local)
        const isPaidToday = Array.isArray(res) && res.some((payment) =>
          payment?.paymentDate?.slice(0, 10) === today &&
          payment?.serviceType === serviceType
        );
        if (!isPaidToday) return;
        if (sessionStorage.getItem(triggerKey)) return; // re-check after the async gap
        const qcid = parseInt(sessionStorage.getItem('cid'), 10);
        if (qcid === 279) {
          pixelPurchase({
            value: getServicePrice(serviceType),
            currency: "BDT",
            content_name: serviceType,
            content_type: "product",
          });
        }
        const tiktokCommerce = getTikTokCommerceProperties(
          serviceType,
          { value: getServicePrice(serviceType), price: getServicePrice(serviceType) }
        );
        tiktokTrack("Purchase", tiktokCommerce, checkout?.tiktokEventId);
        tiktokTrack("Subscribe", tiktokCommerce, checkout?.tiktokEventId);
        sessionStorage.setItem(triggerKey, "true");
      })
      .catch(() => { /* payment history unavailable — do not fire Purchase */ });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [showSubscriptionModal, token])

  const successText = serviceNameBn
    ? `আপনি সফলভাবে ${serviceNameBn}-এ সাবস্ক্রাইবড হয়েছেন।`
    : `আপনি সফলভাবে সাবস্ক্রাইবড হয়েছেন।`;

  return (
    <>
      <Modal show={showSubscriptionModal} centered dialogClassName="modal-dialog" contentClassName="modalContent" onHide={hideModalOperation}>
        <Modal.Header closeButton>
          <Modal.Title>সাবস্ক্রিপশন</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <span className='modalSubsCustom'> {successText} </span>
          {playAction && (
            <button className='khelunBtn' onClick={handleKhelunBtnClick}>খেলুন</button>
          )}
          <button type='button' className='manageSubsBtn' onClick={handleManageBtnClick}>
            সাবস্ক্রিপশন ম্যানেজ করুন
          </button>
        </Modal.Body>
      </Modal>
    </>
  )
}

export default SubscriptionModal
