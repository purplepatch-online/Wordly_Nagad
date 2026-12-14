import React, { useContext, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import Spinner from "react-bootstrap/Spinner";
import { IoCall } from "react-icons/io5";
import axios from "axios";
import { baseUrl, portal, dataContext } from "../../App";
import activityLogSubmission from "../../helper/activitylog";
import analyticEvent, { logEvent } from "../../helper/gaEvent";
import { pixelLead, stashSubscriptionCheckout } from "../../helper/metaPixel";
import { captureCampaignAttribution, getCampaignAttributionParams } from "../../helper/campaignAttribution";
import {
  getTikTokCommerceProperties,
  prepareTikTokCheckout,
  tiktokTrack,
  trackTikTokLogin,
} from "../../helper/tiktokPixel";
import styles from "./CampaignFullscreen.module.css";

// Per-campaign banner overrides, keyed by campaign page and qcid. These banners
// are not 720x1280, so they are letterboxed on a matching colour instead of
// being stretched to the screen.
const BANNER_OVERRIDES = {
  "3:62": { src: "/banners/campaign/wordly-camp3-62-redmi.jpg", background: "#052c33" },
  // GoldenGoose Spelling Bee landing (campaign 311). The poster carries its own
  // call to action, so the login card waits 3 s, like the /campaign2 landing.
  "7:311": { src: "/banners/campaign/wordly-camp7-311-spellingbee.jpeg", background: "#2a0b45", loginRevealDelayMs: 3000 },
};

const CampaignFullscreen = ({ bannerImgSrc, subscriptionType = "Wordly", campaignPageNumber, loginRevealDelayMs = 0 }) => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { setToken, playerData } = useContext(dataContext);
  const [mobileNumber, setMobileNumber] = useState("");
  const [showErrorOutline, setShowErrorOutline] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  // Banners that carry their own call to action keep the login card out of the
  // way at first: it appears on a banner tap, or on its own after the delay.
  const bannerOverride = BANNER_OVERRIDES[`${campaignPageNumber}:${searchParams.get("qcid")}`];
  const revealDelayMs = bannerOverride?.loginRevealDelayMs ?? loginRevealDelayMs;
  const [showLogin, setShowLogin] = useState(revealDelayMs <= 0);

  useEffect(() => {
    const campaignId = searchParams.get("qcid");
    if (!campaignId) {
      navigate("../");
      return;
    }
    sessionStorage.setItem("cid", campaignId);
    captureCampaignAttribution(window.location.search);
    localStorage.setItem("AuthToken", "");
    analyticEvent("login", "login-view");
    const msisdn = playerData?.msisdn ?? null;
    activityLogSubmission("campaign", msisdn);
    activityLogSubmission(`campaign${campaignPageNumber}`, msisdn);
  }, []);

  useEffect(() => {
    if (showLogin) return;
    const timer = setTimeout(() => setShowLogin(true), revealDelayMs);
    return () => clearTimeout(timer);
  }, []);

  function checkMobileNumber() {
    return /^(?:\+88|88)?(01[3-9]\d{8})$/.test(mobileNumber);
  }

  function loginOperation() {
    if (isLoading) return;
    if (!checkMobileNumber()) {
      setShowErrorOutline(true);
      analyticEvent("login", "login-error");
      return;
    }
    setIsLoading(true);
    axios
      .post(`${baseUrl}/api/login/`, {
        msisdn: mobileNumber.toString().slice(-10),
        portal: portal,
      })
      .then((response) => {
        const newToken = response.data.token;
        if (response.data?.isSubscribeWordly !== undefined) {
          response.data.isSubscribe = response.data.isSubscribeWordly;
        }
        localStorage.setItem("AuthToken", newToken);
        localStorage.setItem("user_msisdn", mobileNumber.toString().slice(-10));
        setToken(newToken);
        analyticEvent("login", "login-success");
        pixelLead({ service_type: subscriptionType });
        trackTikTokLogin(response.data, subscriptionType);

        const alreadySubscribed =
          (subscriptionType === "Wordly" && response.data?.isSubscribe) ||
          (subscriptionType === "SpellingBee" && response.data?.isSubscribeSpellingBee) ||
          (subscriptionType === "MemoryMatch" && response.data?.isSubscribeMemoryMatch) ||
          (subscriptionType === "SudokuEasy" && response.data?.isSubscribeSudokuEasy) ||
          (subscriptionType === "SudokuMedium" && response.data?.isSubscribeSudokuMedium) ||
          (subscriptionType === "SudokuHard" && response.data?.isSubscribeSudokuHard) ||
          (subscriptionType === "SudokuExpert" && response.data?.isSubscribeSudokuExpert);

        if (alreadySubscribed) {
          navigate("../");
          return;
        }

        activityLogSubmission("login_submit", mobileNumber.toString().slice(-10));
        const config = { headers: { Authorization: `Token ${newToken}` } };
        const paramsObject = Object.fromEntries(new URLSearchParams(window.location.search));
        const price = subscriptionType === "SpellingBee" ? 40 : 30;
        stashSubscriptionCheckout(subscriptionType);
        const tiktokMetadata = prepareTikTokCheckout(subscriptionType);
        const tiktokCommerce = getTikTokCommerceProperties(subscriptionType, { value: price, price });
        tiktokTrack("AddToCart", tiktokCommerce, `${tiktokMetadata.tiktok_event_id}-cart`);
        return axios
          .post(
            `${baseUrl}/wordly/subscription/create/`,
            { portal, qcid: sessionStorage.getItem("cid"), service_type: subscriptionType, ...paramsObject, ...getCampaignAttributionParams(), ...tiktokMetadata },
            config
          )
          .then((response) => {
            sessionStorage.setItem("pixel_service_type", subscriptionType);
            // Stash before redirecting to Nagad so the success modal on the home
            // page can name the service and offer its খেলুন entry point.
            tiktokTrack("InitiateCheckout", tiktokCommerce, `${tiktokMetadata.tiktok_event_id}-checkout`);
            logEvent("begin_checkout", { service_type: subscriptionType, currency: "BDT", price });
            const data = response.data;
            if (data?.redirectURL) {
              window.location.replace(data.redirectURL);
            }
          }).catch(() => { setIsLoading(false); });
      }).catch(() => setIsLoading(false));
  }

  return (
    <div style={{ position: "fixed", inset: 0, height: "100dvh", overflow: "hidden", zIndex: 0, background: bannerOverride?.background }}>
      <div style={{ position: "relative", width: "100%", height: "100%", maxWidth: "500px", margin: "0 auto" }}>
        <img
          src={bannerOverride?.src || bannerImgSrc}
          alt="Campaign Banner"
          onClick={() => setShowLogin(true)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: bannerOverride ? "contain" : "fill",
            objectPosition: bannerOverride ? "center top" : undefined,
            display: "block",
            cursor: showLogin ? "default" : "pointer",
          }}
        />
        <div
          className={`${styles.loginSlot} ${showLogin ? "" : styles.loginSlotHidden}`}
          style={{ position: "absolute", bottom: 0, left: 0, right: 0, padding: "0 12px 8%" }}
        >
          <div className={styles.formCard}>
            <span className={`${styles.inputSpan} ${showErrorOutline ? styles.errorOutline : ""}`}>
              <IoCall className={styles.phoneIcon} />
              +88&nbsp;
              <input
                type="tel"
                maxLength={11}
                suppressHydrationWarning
                placeholder="01XXXXXXXXX"
                className={styles.inputField}
                onKeyUp={(e) => {
                  setMobileNumber(e.target.value);
                  setShowErrorOutline(false);
                }}
                id="mobileNumber"
                name="mobileNumber"
              />
            </span>
            <button type="button" className={styles.submitBtn} onClick={loginOperation} disabled={isLoading}>
              {isLoading ? <Spinner animation="border" variant="light" size="sm" /> : "লগ ইন"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CampaignFullscreen;
