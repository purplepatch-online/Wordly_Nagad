import { useContext, useState, useEffect } from "react";
import { dataContext } from "../../App";
import "./Profile.css";
import ProfileEditModal from "../ProfileEditModal/ProfileEditModal";
import activityLogSubmission from "../../helper/activitylog";
import analyticEvent from "../../helper/gaEvent";
import { pushCleverTapEvent } from "../../helper/clevertapFunction";
import ProfileUpper from "./ProfileUpper/ProfileUpper";
import EventScore from "./EventScore/EventScore";
import ReferralHistory from "./ReferralHistory/ReferralHistory";
import PlayingHistory from "../BannerPart3/PlayingHistory/PlayingHistory";
import SubscriptionStatus from "../Subscription/SubscriptionStatus/SubscriptionStatus";
import { fetchUserLeaderboard } from "../../services";
import BadgeBanner from "./BadgeBanner/BadgeBanner";

const Profile = ({ setShowLoginModal, quizClickHandler }) => {
  const { token, playerData, events } = useContext(dataContext);
  const [showProfileEditModal, setShowProfileEditModal] = useState(false);
  const [showReferralHistory, setShowReferralHistory] = useState(false);
  const [playerLeaderboardData, setPlayerLeaderboardData] = useState([]);
  const [memoryMatchLeaderboardData, setMemoryMatchLeaderboardData] = useState([]);


  useEffect(() => {
    if (playerData?.id) {
    } else {
      setShowLoginModal(true);
    }
    let msisdn = null;

    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("profile", msisdn);
    analyticEvent('profile', 'profile-view')
    pushCleverTapEvent('CheckIn-Profile');
  }, []);
  
  useEffect(() => {
    if (token) {
      fetchUserLeaderboard(token).then((res) => {
        setPlayerLeaderboardData(res?.leaderboard || []);
        setMemoryMatchLeaderboardData(res?.memorymatch_leaderboard || []);
      }).catch(() => {});
    }
  }, [playerData]);

  return (
    <>
      <div className="profileWrapper">
        <ProfileUpper playerData={playerData} setShowProfileEditModal={setShowProfileEditModal} />
        <EventScore events={events} playerLeaderboardData={playerLeaderboardData} memoryMatchLeaderboardData={memoryMatchLeaderboardData} />
        <BadgeBanner />
        <div className="subsCription" style={{ padding: '24px 16px' }}>
          <SubscriptionStatus
            isSubscribe={playerData?.isSubscribe}
            isSubscribeSpellingBee={playerData?.isSubscribeSpellingBee}
            isSubscribeMemoryMatch={playerData?.isSubscribeMemoryMatch}
          />
        </div>
        <ReferralHistory />
        <PlayingHistory events={events} playerData={playerData} quizClickHandler={quizClickHandler} />
      </div>
      
      {showProfileEditModal && (
        <ProfileEditModal
          showProfileEditModal={showProfileEditModal}
          setShowProfileEditModal={setShowProfileEditModal}
        ></ProfileEditModal>
      )}
      {showReferralHistory && (
        <ReferralHistory
          showReferralHistory={showReferralHistory}
          setShowReferralHistory={setShowReferralHistory}
          setShowLoginModal={setShowLoginModal}
        ></ReferralHistory>
      )}
    </>
  );
};

export default Profile;
