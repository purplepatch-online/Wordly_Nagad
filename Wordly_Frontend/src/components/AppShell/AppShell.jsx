import { checkoutDestination } from '../../services/checkoutDestination';
import axios from "axios";
import React, { useContext, useEffect, useRef, useState, lazy, Suspense } from "react";
import { Outlet, useNavigate, useSearchParams } from "react-router-dom";
import { baseUrl, dataContext, portal } from "../../App";
import Navbar from "../Navbar/Navbar";
import Bottombar from "../Bottombar/Bottombar";
import OpeningLoader from "../OpeningLoader/OpeningLoader";
import activityLogSubmission from "../../helper/activitylog";
import analyticEvent, { setGAUserData } from "../../helper/gaEvent";
import { fetchSubscriptionUrlByEventId } from "../../services";
import { handlePushNotification, isNotificationShown } from "../../helper/notificationHandler";
import { isPlayerHasLastWeekWinnerPlayData } from "../../services/notification-popup/fetchLastWeekWinnerPlayData";
import { isPlayerHasMidWeekWinnerPlayData } from "../../services/notification-popup/fetchMidWeekWinnerPlayData";
import { isPlayerHasWordlyPlayData } from "../../services/notification-popup/fetchWordlyPlayData";
import styles from "./AppShell.module.css";
import { captureCampaignAttribution } from "../../helper/campaignAttribution";

const Sidebar             = lazy(() => import("../Sidebar/Sidebar"));
const LoginModal          = lazy(() => import("../LoginModal/LoginModal"));
const GameSelectionModal  = lazy(() => import("../Modal/GameSelectionModal/GameSelectionModal"));
const DifficultySelectionModal = lazy(() => import("../Modal/DifficultySelectionModal/DifficultySelectionModal"));
const QuizSelectModal     = lazy(() => import("../Modal/QuizSelectModal/QuizSelectModal"));
const LoadingModal        = lazy(() => import("../Modal/LoadingModal/LoadingModal"));
const FeedbackModal       = lazy(() => import("../Modal/FeedbackModal/FeedbackModal"));
const RedeemModal         = lazy(() => import("../Modal/RedeemModal/RedeemModal"));
const SubscriptionModal   = lazy(() => import("../Modal/SubscriptionModal/SubscriptonModal"));
const UnSubscriptionModal = lazy(() => import("../Modal/UnSubscriptionModal/UnSubscriptionModal"));
const ErrorSubscriptionModal = lazy(() => import("../Modal/ErrorSubscriptionModal/ErrorSubscriptionModal"));
const SpellingInfoModal   = lazy(() => import("../Modal/SpellingInfoModal/SpellingInfoModal"));
const ReferralPolicyModal = lazy(() => import("../Modal/ReferralPolicyModal/ReferralPolicyModal"));
const RefundModal         = lazy(() => import("../Modal/RefundModal/RefundModal"));
const RewardsModal        = lazy(() => import("../Modal/RewardsModal/RewardsModal"));
const TCModal             = lazy(() => import("../Modal/TCModal/TCModal"));

const AppShell = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const { token, setToken, playerData, setPlayerData, setOpeningLoader, showLoadingModal, setShowLoadingModal } = useContext(dataContext);

  let bottomBarPageFromSession = searchParams.get("page");
  let tcPage = false;
  if (bottomBarPageFromSession === 'tc') {
    tcPage = true;
    bottomBarPageFromSession = 'home';
  }
  const bottomBarPosition = bottomBarPageFromSession || "home";

  const [activeBottom, setActiveBottom]             = useState(bottomBarPosition);
  const [showSidebar, setShowSidebar]               = useState(false);
  const [showLoginModal, setShowLoginModal]         = useState(false);
  const [showFeedbackModal, setShowFeedbackModal]   = useState(false);
  const [showGameSelectionModal, setShowGameSelectionModal] = useState(false);
  const [showDifficultyModal, setShowDifficultyModal]       = useState(false);
  const [showQuizSelectModal, setShowQuizSelectModal]       = useState(false);
  const [showRedeemModal, setShowRedeemModal]               = useState(false);
  const [showContactModal, setShowContactModal]             = useState(false);
  const [showTCModal, setShowTCModal]               = useState(tcPage);
  const [showSpellingInfoModal, setShowSpellingInfoModal]   = useState(false);
  const [showReferralPolicyModal, setShowReferralPolicyModal] = useState(false);
  const [showRewardsModal, setShowRewardsModal]     = useState(false);
  const [showRefundModal, setShowRefundModal]       = useState(false);
  const [showSubscriptionModal, setShowSubscriptionModal]   = useState(false);
  const [showErrorSubscriptionModal, setShowErrorSubscriptionModal] = useState(false);
  const [showUnSubscriptionModal, setShowUnSubscriptionModal] = useState(false);
  const [showOpeningBanner, setShowOpeningBanner]   = useState(false);
  const [toggleToUpdate, setToggleToUpdate]         = useState(false);

  useEffect(() => {
    const handleCheckoutError = () => setShowErrorSubscriptionModal(true);
    window.addEventListener('wordly-checkout-error', handleCheckoutError);
    return () => window.removeEventListener('wordly-checkout-error', handleCheckoutError);
  }, []);

  const homePageBodyRef = useRef(null);
  const mainRef = useRef(null);
  let cid = sessionStorage.getItem('cid');
  let hiddenPopup = false;

  const checkFailedSubscription     = searchParams.get("status") === 'CANCELLED' || searchParams.get("status") === 'FAILED';
  const checkSuccessfulSubscription = searchParams.get("status") === 'SUCCEEDED';

  function hideOpeningBanner() {
    if (!hiddenPopup) { setShowOpeningBanner(false); hiddenPopup = true; }
  }

  function popUpBannerFunction(pd = {}) {
    return;
    if (!pd?.id) return;
    if (sessionStorage.getItem("login_event_id")) return;
    if (sessionStorage.getItem("banner_shown_session")) return;
    const today = new Date().toDateString();
    const bannerStats = JSON.parse(localStorage.getItem("banner_view_stats") || "{}");
    if (bannerStats.date === today && bannerStats.count >= 2) return;
    const updatedStats = { date: today, count: bannerStats.date === today ? bannerStats.count + 1 : 1 };
    localStorage.setItem("banner_view_stats", JSON.stringify(updatedStats));
    sessionStorage.setItem("banner_shown_session", "true");
    setShowOpeningBanner(true);
    activityLogSubmission("feedback-popup-banner-view");
    setTimeout(() => hideOpeningBanner(), 5000);
  }

  function popUpBannerClicked() {
    activityLogSubmission('feedback-popup-banner-click');
    setShowFeedbackModal(true);
  }

  useEffect(() => {
    sessionStorage.removeItem('leaderEventId');
  }, []);

  useEffect(() => {
    searchParams.delete('page');
    setSearchParams(searchParams);
    if (searchParams.get('qcid')) {
      sessionStorage.setItem('cid', searchParams.get('qcid'));
      cid = searchParams.get('qcid');
      captureCampaignAttribution(window.location.search);
    }
  }, [bottomBarPosition]);

  useEffect(() => {
    if (checkSuccessfulSubscription) setShowSubscriptionModal(true);
    if (checkFailedSubscription) setShowErrorSubscriptionModal(true);

    if (!token) {
      setPlayerData({});
      popUpBannerFunction({});
    } else {
      const config = { headers: { Authorization: `Token ${token}` } };
      if (!playerData?.id) setOpeningLoader(true);

      axios
        .get(
          `${baseUrl}/api/clients/participant_profile_only/?portal=${portal}&profile=wordly${
            checkSuccessfulSubscription
              ? `&status=SUCCEEDED&reference=${encodeURIComponent(searchParams.get("reference") || "")}&service_type=${encodeURIComponent(searchParams.get("service_type") || "Wordly")}`
              : ""
          }`,
          config
        )
        .then((response) => {
          if (response.data[0]?.isSubscribeWordly !== undefined) {
            response.data[0].isSubscribe = response.data[0].isSubscribeWordly;
          }
          if (checkSuccessfulSubscription) {
            analyticEvent('bkash-subscription', 'bkash-subscription-success');
            activityLogSubmission("subscription_success", response.data[0]?.msisdn);
          }
          if (checkFailedSubscription) {
            analyticEvent('bkash-subscription', 'bkash-subscription-failed');
            activityLogSubmission("subscription_failed", response.data[0]?.msisdn);
          }
          popUpBannerFunction(response.data[0]);
          setOpeningLoader(false);
          searchParams.delete('status');
          setSearchParams(searchParams);
          setPlayerData(response.data[0]);
          setGAUserData(response.data[0]);
          if (checkSuccessfulSubscription) {
            const service = searchParams.get('service_type') || 'Wordly';
            if (response.data[0]?.[`isSubscribe${service}`]) {
              const stored = sessionStorage.getItem('checkout_game_path');
              const expected = checkoutDestination(service);
              const destination = service === 'Wordly' && stored === '/quiz/?eventId=79' ? stored : expected;
              sessionStorage.removeItem('checkout_game_path');
              setShowSubscriptionModal(false);
              navigate(destination, { replace: true });
            }
          }


          const data = response.data[0];
          if (!(data?.isSubscribe || data?.isSubscribeMemoryMatch || data?.isSubscribeSpellingBee)) {
            handlePushNotification('doSubscriptionNotification', 'কেন এখনো সাবস্ক্রাইব করেননি?', 'সাবস্ক্রিপশন করলে আপনিও হতে পারেন বিজয়ী', 'সাবস্ক্রাইব করুন', '/?page=subscription', false);
          }
          if (!isNotificationShown('progressReminderNotification')) {
            isPlayerHasMidWeekWinnerPlayData(data.msisdn, token).then((hasPlayData) => {
              if (hasPlayData) {
                if (hasPlayData.isSudokuMemory) {
                  handlePushNotification('progressReminderNotification', `আপনি ${hasPlayData.playDays} দিন খেলেছেন ${hasPlayData.totalTime}s এ`, 'এখনই খেলুন, সাপ্তাহিক বিজয়ী হবার সুযোগ আপনার হাতে!', 'খেলুন', `/`, false);
                } else {
                  handlePushNotification('progressReminderNotification', `আপনার স্কোর এখন ${hasPlayData.score}`, 'এখনই খেলুন, সাপ্তাহিক বিজয়ী হবার সুযোগ আপনার হাতে!', 'খেলুন', `/`, false);
                }
              }
            }).catch(() => {});
          }
          if (!isNotificationShown('congratsNotification')) {
            isPlayerHasLastWeekWinnerPlayData(data.msisdn, token).then((hasPlayData) => {
              if (hasPlayData) {
                handlePushNotification('congratsNotification', 'অভিনন্দন 🎉 আপনি ছিলেন গত সপ্তাহের বিজয়ী!', 'এই সপ্তাহেও জেতার সুযোগ মিস করবেন না', 'খেলুন', `/`, false);
              }
            }).catch(() => {});
          }
          if (!isNotificationShown('crossPromotionNotification')) {
            isPlayerHasWordlyPlayData(data.msisdn, token).then((hasPlayData) => {
              if (hasPlayData) {
                handlePushNotification('crossPromotionNotification', 'আপনি দারুণ খেলছেন!', 'এবার খেলুন Wordly-তে আর জিতুন মেগা প্রাইজ', 'খেলুন', '/', false);
              }
            }).catch(() => {});
          }

          if (sessionStorage.getItem("login_event_id")) {
            quizClickHandlerInLogin(parseInt(sessionStorage.getItem("login_event_id")), response.data[0]);
            sessionStorage.removeItem("login_event_id");
          }
        })
        .catch((error) => {
          setOpeningLoader(false);
          if (error.response?.status !== 401 && error.response?.status !== 403) return;
          popUpBannerFunction({});
          localStorage.setItem("user_msisdn", "");
          localStorage.setItem("AuthToken", "");
          setOpeningLoader(false);
          setPlayerData({});
          setToken(null);
        });
    }
  }, [token, toggleToUpdate]);

  function handleSubscriptionById(eventId) {
    setShowLoadingModal(true);
    fetchSubscriptionUrlByEventId(token, eventId).then((res) => {
      if (res?.redirectURL) window.location.replace(`${res?.redirectURL}`);
      setShowLoadingModal(false);
    }).catch(() => setShowLoadingModal(false));
  }

  async function quizClickHandlerInLogin(eventId, pd) {
    if (!pd?.id) {
      sessionStorage.setItem("login_event_id", eventId);
      setShowLoginModal(true);
      return;
    }
    if (eventId === 67 || eventId === 79) {
      if (pd?.isSubscribe) { navigate(`/quiz/?eventId=${eventId}`, { replace: true }); }
      else { handleSubscriptionById(eventId); }
    } else if (eventId === 134) {
      if (pd?.isSubscribeSpellingBee) { navigate(`/quiz/?eventId=${eventId}`, { replace: true }); }
      else { handleSubscriptionById(eventId); }
    } else if (eventId === 151) {
      if (pd?.isSubscribeMemoryMatch) { navigate(`/quiz/?eventId=${eventId}`, { replace: true }); }
      else { handleSubscriptionById(eventId); }
    }
  }

  const outletContext = {
    activeBottom, setActiveBottom,
    showLoginModal, setShowLoginModal,
    showLoadingModal, setShowLoadingModal,
    showGameSelectionModal, setShowGameSelectionModal,
    showDifficultyModal, setShowDifficultyModal,
    showRedeemModal, setShowRedeemModal,
    showContactModal, setShowContactModal,
    showTCModal, setShowTCModal,
    showRefundModal, setShowRefundModal,
    showRewardsModal, setShowRewardsModal,
    showReferralPolicyModal, setShowReferralPolicyModal,
    showUnSubscriptionModal, setShowUnSubscriptionModal,
    setShowSpellingInfoModal,
    setShowFeedbackModal,
    toggleToUpdate, setToggleToUpdate,
    quizClickHandlerInLogin,
    handleSubscriptionById,
  };

  return (
    <div className={styles.homePageBody} ref={homePageBodyRef} style={{ background: '#f5f5f5' }}>

      <a
        href="#main-content"
        className={styles.skipLink}
        onClick={(e) => { e.preventDefault(); mainRef.current?.focus(); }}
      >
        মূল কন্টেন্টে যান
      </a>

      <div className={styles.extraHiddenFile}>
        বাংলাদেশের জনপ্রিয় Brain Puzzle Platform WORDLY GAMES ! বাংলা ও ইংরেজি
        Word Game, Spelling Bee, Memory Match এবং Sudoku খেলুন, শিখুন এবং প্রতিদিন
        নিজেকে চ্যালেঞ্জ করুন।
      </div>

      {showOpeningBanner && (
        <div className={styles.initialBanner}>
          <button type="button" className={styles.closeBtn} onClick={hideOpeningBanner} aria-label="বন্ধ করুন">X</button>
          <img
            src={"/banners/popup/feedback_popup.jpeg"}
            alt=""
            className={styles.openingBannerImg}
            onClick={() => { hideOpeningBanner(); popUpBannerClicked(); }}
          />
        </div>
      )}

      <Suspense fallback={null}>
        <Sidebar
          props={{
            showSidebar, setShowSidebar,
            setShowLoginModal, showLoginModal,
            activeBottom, setActiveBottom,
            showContactModal, setShowContactModal,
            showTCModal, setShowTCModal,
            showReferralPolicyModal, setShowReferralPolicyModal,
            showRefundModal, setShowRefundModal,
            showRewardsModal, setShowRewardsModal,
          }}
        />
      </Suspense>

      <div className={styles.fixedNavbar}>
        <Navbar showSidebar={showSidebar} setShowSidebar={setShowSidebar} />
      </div>

      <main id="main-content" tabIndex={-1} ref={mainRef} className={styles.scrollableContent}>
        <Suspense fallback={<OpeningLoader />}>
          <Outlet context={outletContext} />
        </Suspense>
      </main>

      <div className={styles.fixedBottombar}>
        <Bottombar
          activeBottom={activeBottom}
          setActiveBottom={setActiveBottom}
          setShowLoginModal={setShowLoginModal}
          setShowShobDekho={() => {}}
          setShowQuizSelectModal={setShowQuizSelectModal}
        />
      </div>

      <Suspense fallback={null}>
        {showGameSelectionModal && (
          <GameSelectionModal
            showGameSelectionModal={showGameSelectionModal}
            setShowGameSelectionModal={setShowGameSelectionModal}
            quizClickHandlerInLogin={quizClickHandlerInLogin}
          />
        )}
        {showDifficultyModal && (
          <DifficultySelectionModal
            showModal={showDifficultyModal}
            setShowModal={setShowDifficultyModal}
            onDifficultySelect={(difficulty) => {
              sessionStorage.setItem("memoryMatchDifficulty", difficulty);
              quizClickHandlerInLogin(151, playerData);
            }}
          />
        )}
        {showQuizSelectModal && (
          <QuizSelectModal setShowQuizSelectModal={setShowQuizSelectModal} />
        )}
        {showLoginModal && (
          <LoginModal
            showLoginModal={showLoginModal}
            setShowLoginModal={setShowLoginModal}
            activeBottom={activeBottom}
            setActiveBottom={setActiveBottom}
            setShowLoadingModal={setShowLoadingModal}
          />
        )}
        {showLoadingModal && (
          <LoadingModal
            showLoadingModal={showLoadingModal}
            setShowLoadingModal={setShowLoadingModal}
          />
        )}
        {showFeedbackModal && (
          <FeedbackModal
            showFeedbackModal={showFeedbackModal}
            setShowFeedbackModal={setShowFeedbackModal}
          />
        )}
        {showRedeemModal && (
          <RedeemModal
            showRedeemModal={showRedeemModal}
            setShowRedeemModal={setShowRedeemModal}
            setShowLoadingModal={setShowLoadingModal}
            setToggleToUpdate={setToggleToUpdate}
            toggleToUpdate={toggleToUpdate}
          />
        )}
        {showSubscriptionModal && (
          <SubscriptionModal
            showSubscriptionModal={showSubscriptionModal}
            setShowSubscriptionModal={setShowSubscriptionModal}
            setShowGameSelectionModal={setShowGameSelectionModal}
            setShowDifficultyModal={setShowDifficultyModal}
            setActiveBottom={setActiveBottom}
          />
        )}
        {showErrorSubscriptionModal && (
          <ErrorSubscriptionModal
            showErrorSubscriptionModal={showErrorSubscriptionModal}
            setShowErrorSubscriptionModal={setShowErrorSubscriptionModal}
          />
        )}
        {showSpellingInfoModal && (
          <SpellingInfoModal
            showSpellingInfoModal={showSpellingInfoModal}
            setShowSpellingInfoModal={setShowSpellingInfoModal}
          />
        )}
        {showUnSubscriptionModal && (
          <UnSubscriptionModal
            showUnSubscriptionModal={showUnSubscriptionModal}
            setShowUnSubscriptionModal={setShowUnSubscriptionModal}
          />
        )}
        {showReferralPolicyModal && (
          <ReferralPolicyModal
            showReferralPolicyModal={showReferralPolicyModal}
            setShowReferralPolicyModal={setShowReferralPolicyModal}
          />
        )}
        {showRewardsModal && (
          <RewardsModal
            showRewardsModal={showRewardsModal}
            setShowRewardsModal={setShowRewardsModal}
          />
        )}
        {showRefundModal && (
          <RefundModal
            showRefundModal={showRefundModal}
            setShowRefundModal={setShowRefundModal}
            setToggleToUpdate={setToggleToUpdate}
            toggleToUpdate={toggleToUpdate}
            setShowUnSubscriptionModal={setShowUnSubscriptionModal}
          />
        )}
        {showTCModal && (
          <TCModal
            showTCModal={showTCModal}
            setShowTCModal={setShowTCModal}
            showRefundModal={showRefundModal}
            setShowRefundModal={setShowRefundModal}
          />
        )}
      </Suspense>
    </div>
  );
};

export default AppShell;
