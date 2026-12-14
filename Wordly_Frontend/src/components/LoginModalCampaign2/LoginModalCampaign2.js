import React, { useContext, useEffect, useState } from "react";
import Modal from "react-bootstrap/Modal";
import Spinner from "react-bootstrap/Spinner";
import "../../assets/css/modal.css";
import "./LoginModalCampaign2.css";
import axios from "axios";
import { baseUrl, portal, dataContext } from "../../App";
import activityLogSubmission from "../../helper/activitylog";
import { useNavigate, useSearchParams } from "react-router-dom";
import analyticEvent, { logEvent } from "../../helper/gaEvent";
import { stashSubscriptionCheckout } from "../../helper/metaPixel";
import {
  getTikTokCommerceProperties,
  prepareTikTokCheckout,
  tiktokTrack,
  trackTikTokLogin,
} from "../../helper/tiktokPixel";
import { getCampaignAttributionParams } from "../../helper/campaignAttribution";

const LoginModalCampaign2 = ({
  showLoginModalCampaign2,
  setShowLoginModalCampaign2,
  activeBottom,
  setActiveBottom,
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
          localStorage.setItem("AuthToken", newToken);
          localStorage.setItem("user_msisdn", mobileNumber.toString().slice(-10));
          setToken(newToken);
          analyticEvent('login', 'login-success')
          trackTikTokLogin(response.data, "Wordly");
          if (activeBottom === "campaign") {
            if (response.data.isSubscribe) {
              navigate("../");
            } else {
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
              stashSubscriptionCheckout("Wordly");
              const tiktokMetadata = prepareTikTokCheckout("Wordly");
              const tiktokCommerce = getTikTokCommerceProperties("Wordly", { value: 30, price: 30 });
              tiktokTrack("AddToCart", tiktokCommerce, `${tiktokMetadata.tiktok_event_id}-cart`);
              return axios
                .post(
                  `${baseUrl}/wordly/subscription/create/`,
                  { portal: portal, qcid: sessionStorage.getItem("cid"), "service_type": "Wordly", ...paramsObjectWordly, ...getCampaignAttributionParams(), ...tiktokMetadata },
                  config
                )
                .then((response) => {
                  tiktokTrack("InitiateCheckout", tiktokCommerce, `${tiktokMetadata.tiktok_event_id}-checkout`);
                  logEvent("begin_checkout",{
                    service_type: "Wordly",
                    currency: "BDT",
                    price: 30,
                  });
                  let data = response.data;
                  if (data?.redirectURL) {
                    console.log(`${data?.redirectURL}`);
                    window.location.replace(`${data?.redirectURL}`);
                  }
                });
            }
          } else {
            setShowLoginModalCampaign2(false);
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
    setShowLoginModalCampaign2(false);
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
      <div className="fixedDivLogin">
        <Modal.Header>
          <Modal.Title style={{fontSize: "17px", color: "#9D9D9D"}}>Enter your mobile number.</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <span className={`inputSpan ${showErrorOutline && "errorOutline"}`}  style={{width: "100%",padding: "5x", border:'2px solid #00CB00'}}>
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
              placeholder="Mobile Number"
              className="inputFieldMobile"
            />{" "}
          </span>
        </Modal.Body>
        <Modal.Footer>
          <button
            type="button"
            className="btn numberSubmit"
            onClick={loginOperation}
            style={{width: "96%",backgroundColor: "#00CB00",color: "#f5f5f5",borderRadius: "10px", fontSize: '20px'}}
          >
            {isLoading ? (
              <Spinner animation="border" variant="light" size="sm" />
            ) : (
              "Continue"
            )}
          </button>
        </Modal.Footer>
      </div>
    </>
  );
};

export default LoginModalCampaign2;
