import React, { useContext, useState, lazy, Suspense } from "react";
import { useOutletContext } from "react-router-dom";
import { dataContext } from "../../App";
import OpeningLoader from "../../components/OpeningLoader/OpeningLoader";

const BannerPart3     = lazy(() => import("../../components/BannerPart3/BannerPart3"));
const NewWinnerList   = lazy(() => import("../../components/NewWinnerList/NewWinnerList"));
const Services        = lazy(() => import("../../components/Services/Services"));
const Category        = lazy(() => import("../../components/Category/Category"));
const Referral        = lazy(() => import("../../components/Referral/Referral"));
const ResultPage      = lazy(() => import("../../components/ResultPage/ResultPage"));
const NewLeaderboard  = lazy(() => import("../../components/NewLeaderboard/NewLeaderboard"));
const NewLeaderboardModal = lazy(() => import("../../components/Modal/NewLeaderboardModal/NewLeaderboardModal"));
const Profile         = lazy(() => import("../../components/Profile/Profile"));
const Subscription    = lazy(() => import("../../components/Subscription/Subscription"));
const ContactModal    = lazy(() => import("../../components/Modal/ContactModal/ContactModal"));
const RewardsModal    = lazy(() => import("../../components/Modal/RewardsModal/RewardsModal"));
const TCModal         = lazy(() => import("../../components/Modal/TCModal/TCModal"));

// "/" is not one page — it swaps sections off `activeBottom`, so a single
// hardcoded <h1> would be wrong on every tab but one. Wording follows the
// bottom bar's labels where they overlap (see NAV_ITEMS in Bottombar.js).
const PAGE_TITLES = {
  home:         'ওয়ার্ডলি গেমস',
  tournaments:  'টুর্নামেন্টস',
  leader:       'স্কোরবোর্ড',
  winner:       'উইনারস',
  profile:      'প্রোফাইল',
  category:     'ক্যাটাগরি',
  referral:     'রেফারেল',
  rewards:      'পুরস্কার',
  subscription: 'সাবস্ক্রিপশন',
  help:         'সহায়তা',
  tc:           'শর্তাবলী',
  result:       'ফলাফল',
};

const HomePageV3 = () => {
  const { events } = useContext(dataContext);

  const {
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
  } = useOutletContext();

  const [showNewLeaderboardModal, setShowNewLeaderboardModal] = useState(false);
  const [activeBoard, setActiveBoard] = useState(
    sessionStorage.getItem('leaderEventId')
      ? parseInt(sessionStorage.getItem('leaderEventId'))
      : events[0]?.id
  );
  const [activeLeaderPage, setActiveLeaderPage] = useState('singleLeaderPage');

  return (
    <>
      {/* The page's only <h1>. Visually hidden because every tab already shows
          its own title in the UI; this exists so the document has a top level
          for screen-reader heading navigation. */}
      <h1 className="sr-only">{PAGE_TITLES[activeBottom] ?? PAGE_TITLES.home}</h1>

      <Suspense fallback={<OpeningLoader />}>
        {activeBottom === "home" && (
          <BannerPart3
            props={{
              setShowSpellingInfoModal,
              handleSubscriptionById,
              setShowLoginModal,
              setShowGameSelectionModal,
              showLoginModal,
              setShowLoadingModal,
              activeBottom,
              setActiveBottom,
              showLoadingModal,
              showRedeemModal,
              setShowRedeemModal,
              quizClickHandlerInLogin,
              showDifficultyModal,
              setShowDifficultyModal,
            }}
          />
        )}
        {activeBottom === "winner" && (
          <NewWinnerList setShowNewLeaderboardModal={setShowNewLeaderboardModal} />
        )}
        {activeBottom === "tournaments" && (
          <Services
            props={{
              quizClickHandlerInLogin,
              setShowLoginModal,
              showLoginModal,
              setShowLoadingModal,
              showLoadingModal,
              setShowGameSelectionModal,
              setShowDifficultyModal,
            }}
          />
        )}
        {activeBottom === "category" && <Category />}
        {activeBottom === "leader" && (
          <NewLeaderboard setShowNewLeaderboardModal={setShowNewLeaderboardModal} />
        )}
        {activeBottom === "profile" && (
          <Profile
            showLoginModal={showLoginModal}
            setShowLoginModal={setShowLoginModal}
            setActiveBottom={setActiveBottom}
          />
        )}
        {activeBottom === "referral" && (
          <Referral
            props={{ setShowLoginModal, showLoginModal, setShowLoadingModal, showLoadingModal }}
          />
        )}
        {activeBottom === "rewards" && (
          <RewardsModal
            showRewardsModal={showRewardsModal}
            setShowRewardsModal={setShowRewardsModal}
          />
        )}
        {activeBottom === "subscription" && (
          <Subscription quizClickHandler={quizClickHandlerInLogin} />
        )}
        {activeBottom === "help" && (
          <ContactModal
            showContactModal={showContactModal}
            setShowContactModal={setShowContactModal}
            setShowRefundModal={setShowRefundModal}
          />
        )}
        {activeBottom === "tc" && (
          <TCModal
            showTCModal={showTCModal}
            setShowTCModal={setShowTCModal}
            showRefundModal={showRefundModal}
            setShowRefundModal={setShowRefundModal}
          />
        )}
        {activeBottom === "result" && (
          <ResultPage
            quizClickHandler={quizClickHandlerInLogin}
            setActiveBottom={setActiveBottom}
            setActiveBoard={setActiveBoard}
            setShowFeedbackModal={setShowFeedbackModal}
          />
        )}
      </Suspense>

      <Suspense fallback={null}>
        {showNewLeaderboardModal && (
          <NewLeaderboardModal
            activeBoard={activeBoard}
            activeBottom={activeBottom}
            showNewLeaderboardModal={showNewLeaderboardModal}
            setShowNewLeaderboardModal={setShowNewLeaderboardModal}
          />
        )}
      </Suspense>
    </>
  );
};

export default HomePageV3;
