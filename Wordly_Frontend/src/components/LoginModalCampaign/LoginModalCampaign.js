import React, { useContext, useEffect, useState } from "react";
import Modal from "react-bootstrap/Modal";
import Spinner from "react-bootstrap/Spinner";
import "../../assets/css/modal.css";
import "./LoginModalCampaign.css";
import axios from "axios";
import { baseUrl, portal, dataContext } from "../../App";
import activityLogSubmission from "../../helper/activitylog";
import { useNavigate, useSearchParams } from "react-router-dom";
import analyticEvent, { logEvent } from "../../helper/gaEvent";
import { pixelLead, stashSubscriptionCheckout } from "../../helper/metaPixel";
import {
  getTikTokCommerceProperties,
  prepareTikTokCheckout,
  tiktokTrack,
  trackTikTokLogin,
} from "../../helper/tiktokPixel";
import { getCampaignAttributionParams } from "../../helper/campaignAttribution";

const LoginModalCampaign = ({
  showLoginModalCampaign,
  setShowLoginModalCampaign,
  activeBottom,
  setActiveBottom,
  subscriptionType="Wordly",
  setShowTCModalTournament,
}) => {
  const { token, setToken, playerData, setPlayerData } =
    useContext(dataContext);
  const [mobileNumber, setMobileNumber] = useState("");
  const [showErrorOutline, setShowErrorOutline] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [searchParams, setSearchParams] = useSearchParams();

  let navigate = useNavigate();
  useEffect(() => {
    analyticEvent('login', 'login-view')
    if (activeBottom === "campaign") {
      localStorage.setItem("AuthToken", "");
    }
  }, [])
  function checkMobileNumber() {
    var mobilePattern = /^(?:\+88|88)?(01[3-9]\d{8})$/;
    if (mobileNumber.match(mobilePattern)) {
      return true;
    } else {
      return false;
    }
  }
  function loginOperation() {
    if (isLoading) return;
    if (checkMobileNumber()) {
      setIsLoading(true);
      axios
        .post(`${baseUrl}/api/login/`, {
          msisdn: mobileNumber.toString().slice(-10),
          portal: portal,
        })
        .then((response) => {
          // console.log(response.data.token);
          let newToken = response.data.token;
          if (response.data.isSubscribeWordly !== undefined) response.data.isSubscribe = response.data.isSubscribeWordly;
          if (response.data?.isSubscribeWordly !== undefined) {
            response.data.isSubscribe = response.data.isSubscribeWordly;
          }
          localStorage.setItem("AuthToken", newToken);
          localStorage.setItem("user_msisdn", mobileNumber.toString().slice(-10));
          setToken(newToken);
          analyticEvent('login', 'login-success')
          pixelLead({ service_type: subscriptionType })
          trackTikTokLogin(response.data, subscriptionType);
          if (activeBottom === "campaign") {
            if( subscriptionType === "Wordly" && response.data?.isSubscribe){navigate("../");}
            else if( subscriptionType === "SpellingBee" && response.data?.isSubscribeSpellingBee){navigate("../");}
            else if( subscriptionType === "MemoryMatch" && response.data?.isSubscribeMemoryMatch){navigate("../");}
            else if( subscriptionType === "SudokuEasy" && response.data?.isSubscribeSudokuEasy){navigate("../");}
            else if( subscriptionType === "SudokuMedium" && response.data?.isSubscribeSudokuMedium){navigate("../");}
            else if( subscriptionType === "SudokuHard" && response.data?.isSubscribeSudokuHard){navigate("../");}
            else if( subscriptionType === "SudokuExpert" && response.data?.isSubscribeSudokuExpert){navigate("../");}
            else{
              activityLogSubmission(
                "login_submit",
                mobileNumber.toString().slice(-10)
              );
              const config = {
                headers: { Authorization: `Token ${newToken}` },
              };
              const searchParamsWordly = new URLSearchParams(window.location.search);
              const paramsObjectWordly = Object.fromEntries(searchParamsWordly);
              console.log(paramsObjectWordly,'loginCampaign')
              const price = subscriptionType === "SpellingBee" ? 40 : 30;
              stashSubscriptionCheckout(subscriptionType);
              const tiktokMetadata = prepareTikTokCheckout(subscriptionType);
              const tiktokCommerce = getTikTokCommerceProperties(subscriptionType, { value: price, price });
              tiktokTrack("AddToCart", tiktokCommerce, `${tiktokMetadata.tiktok_event_id}-cart`);
              return axios
                .post(
                  `${baseUrl}/wordly/subscription/create/`,
                  { portal: portal, qcid: sessionStorage.getItem("cid"), "service_type": subscriptionType, ...paramsObjectWordly, ...getCampaignAttributionParams(), ...tiktokMetadata },
                  config
                )
                .then((response) => {
                  let currency = "BDT";
                  sessionStorage.setItem("pixel_service_type", subscriptionType);
                  tiktokTrack("InitiateCheckout", tiktokCommerce, `${tiktokMetadata.tiktok_event_id}-checkout`);
                  logEvent("begin_checkout",{
                    service_type: subscriptionType,
                    currency: currency,
                    price: price,
                  });
                  let data = response.data;
                  if (data?.redirectURL) {
                    console.log(`${data?.redirectURL}`);
                    window.location.replace(`${data?.redirectURL}`);
                  }
                });
            }
          } else {
            setShowLoginModalCampaign(false);
            setIsLoading(false);
          }
        }).catch(() => { setIsLoading(false); });
    } else {
      console.log("error");
      setShowErrorOutline(true);
      analyticEvent('login', 'login-error')
    }
  }

  function hideModalOperation() {
    setShowLoginModalCampaign(false);
    if (activeBottom === "profile") {
      if (!playerData?.id) {
        setActiveBottom("home");
      }
    }
    if (activeBottom === "campaign") {
      navigate("../");
    }
  }
  return (
    <>
      <Modal
        show={showLoginModalCampaign}
        // centered
        dialogClassName="campaign-login-modal-dialog"
        contentClassName="modalContent"
        onHide={hideModalOperation}
        backdrop="static"
        backdropClassName='backdropOpacity'
      >
        <Modal.Header closeButton>
          <Modal.Title style={{padding: '0rem 1.5rem'}}>পাজল খেলতে রেজিস্টার/ লগ ইন করুন</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <span className={`inputSpan ${showErrorOutline && "errorOutline"}`}>
            +88{" "}
            <input
              type="tel"
              maxLength={11}
              onKeyUp={(e) => {
                setMobileNumber(e.target.value);
                setShowErrorOutline(false);
              }}
              id="mobileNumber"
              name="mobileNumber"
              placeholder="01XXXXXXXXX"
              className="inputFieldMobile"
            />{" "}
          </span>
        </Modal.Body>
        <Modal.Footer>
        <div style={{display: "flex", justifyContent: "center", width: "100%"}}>
          <button
            type="button"
            className="btn numberSubmit"
            onClick={loginOperation}
          >
            {isLoading ? (
              <Spinner animation="border" variant="light" size="sm" />
            ) : (
              "লগ ইন"
            )}
          </button>
          </div>
          <span style={{textDecoration: "underline", cursor: "pointer", fontSize: "12px"}} onClick={() => {setShowTCModalTournament(true)}}>Terms & Conditions</span>
        </Modal.Footer>
      </Modal>
    </>
  );
};

export default LoginModalCampaign;
