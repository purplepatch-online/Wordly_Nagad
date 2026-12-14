import React, { useContext, useEffect, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { dataContext } from "../../App";
import activityLogSubmission from "../../helper/activitylog";
import { captureCampaignAttribution } from "../../helper/campaignAttribution";

const REDIRECT_DELAY_MS = 3500;

const Campaign9 = ({ bannerImgSrc, campaignPageNumber = "9" }) => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { playerData } = useContext(dataContext);
  const hasRedirected = useRef(false);

  const campaignId = searchParams.get("qcid");

  const goHome = () => {
    if (hasRedirected.current) return;
    hasRedirected.current = true;
    navigate(`../?qcid=${campaignId}`);
  };

  useEffect(() => {
    // Redirect if no campaign ID
    if (!campaignId) {
      navigate("../");
      return;
    }
    sessionStorage.setItem("cid", campaignId);
    captureCampaignAttribution(window.location.search);

    // activity logs
    const msisdn = playerData?.msisdn ?? null;
    activityLogSubmission("campaign", msisdn);
    activityLogSubmission(`campaign${campaignPageNumber}`, msisdn);

    // Auto-redirect to homepage after the delay
    const timer = setTimeout(goHome, REDIRECT_DELAY_MS);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div style={{ position: "fixed", inset: 0, height: "100dvh", overflow: "hidden", zIndex: 0 }}>
      <div style={{ position: "relative", width: "100%", height: "100%", maxWidth: "500px", margin: "0 auto" }}>
        <img
          src={bannerImgSrc}
          alt="Campaign Banner"
          onClick={goHome}
          style={{ width: "100%", height: "100%", objectFit: "fill", display: "block", cursor: "pointer" }}
        />
      </div>
    </div>
  );
};

export default Campaign9;
