import React, { useContext, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { dataContext } from "../../App";
import LoginModalCampaign from "../../components/LoginModalCampaign/LoginModalCampaign";
import activityLogSubmission from "../../helper/activitylog";
import TCModalTournament from "../../components/Modal/TCModalTournament/TCModalTournament";
import { captureCampaignAttribution } from "../../helper/campaignAttribution";
import styles from "./Campaign.module.css";

const Campaign = ({subscriptionType, campaignPageNumber, bannerImgSrc}) => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { playerData } = useContext(dataContext);
  const [activeBottom, setActiveBottom] = useState("campaign");
  const [showLoginModalCampaign, setShowLoginModalCampaign] = useState(false);
  const [showTCModalTournament, setShowTCModalTournament] = useState(false);


  useEffect(() => {
    // Redirect if no campaign ID
    const campaignId = searchParams.get("qcid");
    if (!campaignId) {
      navigate("../");
      return;
    }
    sessionStorage.setItem('cid', campaignId);
    captureCampaignAttribution(window.location.search);

    // Handle login modal
    const timer = setTimeout(() => {
      setShowLoginModalCampaign(true);
    }, 2000);

    // activity logs
    const msisdn = playerData?.msisdn ?? null;
    activityLogSubmission("campaign", msisdn);
    activityLogSubmission(`campaign${campaignPageNumber}`, msisdn);

    return () => clearTimeout(timer);
  }, []);


  return (
    <div className={styles.landingPage}>
      <img
        src={bannerImgSrc}
        loading="lazy"
        alt="Campaign Banner"
        className={styles.landingImg}
      />
      <LoginModalCampaign
        showLoginModalCampaign={showLoginModalCampaign}
        setShowLoginModalCampaign={setShowLoginModalCampaign}
        activeBottom={activeBottom}
        setActiveBottom={setActiveBottom}
        subscriptionType={subscriptionType}
        setShowTCModalTournament={setShowTCModalTournament}
      />
      {showTCModalTournament && (
        <TCModalTournament
          showTCModalTournament={showTCModalTournament}
          setShowTCModalTournament={setShowTCModalTournament}
        ></TCModalTournament>
      )}
    </div>
  );
};

export default Campaign;
