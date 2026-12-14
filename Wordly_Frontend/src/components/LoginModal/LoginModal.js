import React, { useContext, useEffect, useState } from "react";
import Modal from "react-bootstrap/Modal";
import Spinner from "react-bootstrap/Spinner";
import "../../assets/css/modal.css";
import "./LoginModal.module.css";
import axios from "axios";
import { baseUrl, portal, dataContext } from "../../App";
import activityLogSubmission from "../../helper/activitylog";
import { useNavigate, useSearchParams } from "react-router-dom";
import analyticEvent from "../../helper/gaEvent";
import { pixelLead } from "../../helper/metaPixel";
import { trackTikTokLogin } from "../../helper/tiktokPixel";
import styles from "./LoginModal.module.css";
import { MdErrorOutline } from "react-icons/md";
import xImg from './assets/x.png'
import loginIcon from './assets/login_icon.png'
import { fetchSubscriptionUrl } from "../../services";

const LoginModal = ({
  showLoginModal,
  setShowLoginModal,
  setShowLoadingModal,
  activeBottom = '',
  setActiveBottom = ()=>{},
}) => {
  const { token, setToken, playerData, setPlayerData } =
    useContext(dataContext);
  const [mobileNumber, setMobileNumber] = useState("");
  const [showErrorOutline, setShowErrorOutline] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isMobileNumberOkay, setIsMobileNumberOkay] = useState(false);
  const [searchParams, setSearchParams] = useSearchParams();

  let navigate = useNavigate();
  useEffect(() => {
    analyticEvent('login', 'login-view')
  }, [])
  if (activeBottom === "campaign") {
    localStorage.setItem("AuthToken", "");
    localStorage.setItem("user_msisdn", "");
  }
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
        .post(`${baseUrl}/api/login/${sessionStorage.getItem("promo_code")?'?promo='+sessionStorage.getItem("promo_code"):''}`, {
          msisdn: mobileNumber.toString().slice(-10),
          portal: portal,
          qcid: sessionStorage.getItem("cid")
        })
        .then((response) => {
          let data = response.data;
          let newToken = response.data.token;
          console.log(data, data?.is_verified);
          localStorage.setItem("AuthToken", newToken);
          setToken(newToken);
          localStorage.setItem("user_msisdn", mobileNumber.toString().slice(-10));
          activityLogSubmission(
            "login_submit",
            mobileNumber.toString().slice(-10)
          );
          analyticEvent('login', 'login-success')
          pixelLead({ service_type: sessionStorage.getItem("login_ServiceType") || undefined })
          trackTikTokLogin(data, sessionStorage.getItem("login_ServiceType") || "Wordly");
          setShowLoginModal(false);
          setIsLoading(false);
          let loginServiceType = sessionStorage.getItem("login_ServiceType");
          sessionStorage.removeItem("login_ServiceType")
          if (loginServiceType) {
            let getSubscribed = false;
            if (loginServiceType === 'Wordly') { getSubscribed = (data?.isSubscribeWordly === false) }
            if (loginServiceType === 'SpellingBee') { getSubscribed = (data?.isSubscribeSpellingBee === false) }
            if (loginServiceType === 'MemoryMatch') { getSubscribed = (data?.isSubscribeMemoryMatch === false) }
            if (loginServiceType === 'SudokuEasy') { getSubscribed = (data?.isSubscribeSudokuEasy === false) }
            if (loginServiceType === 'SudokuMedium') { getSubscribed = (data?.isSubscribeSudokuMedium === false) }
            if (loginServiceType === 'SudokuHard') { getSubscribed = (data?.isSubscribeSudokuHard === false) }
            if (loginServiceType === 'SudokuExpert') { getSubscribed = (data?.isSubscribeSudokuExpert === false) }
            if (getSubscribed) {
              sessionStorage.setItem("pixel_service_type", loginServiceType)
              setShowLoadingModal(true)
              return fetchSubscriptionUrl(newToken, loginServiceType)
                .then((res) => {
                  if (res?.redirectURL) {
                    window.location.replace(`${res?.redirectURL}`);
                  } else {
                    console.error('Something went wrong. Redirect URL not found', res);
                    setShowLoadingModal(false)
                  }
                })
            }
          }
        }).catch(() => { setIsLoading(false); });
    } else {
      console.log("error");
      setShowErrorOutline(true);
      analyticEvent('login', 'login-error')
    }
  }

  function hideModalOperation() {
    setShowLoginModal(false);
    sessionStorage.removeItem("login_ServiceType")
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
        show={showLoginModal}
        centered
        dialogClassName={styles.loginModalDialog}
        contentClassName={styles.loginModalContent}
        onHide={hideModalOperation}
        backdrop="static"
        aria-labelledby="login-modal-title"
      >
        <button
          type="button"
          className={styles.xImgBtn}
          aria-label="বন্ধ করুন"
          onClick={() => {
            sessionStorage.removeItem("login_event_id");
            hideModalOperation();
          }}
        >
          <img src={xImg} alt="" className={styles.xImg} />
        </button>
        <Modal.Body className={styles.loginModalBody}>
          <img src={loginIcon} alt="" aria-hidden="true" className={styles.loginIcon} />
          <div className={styles.infoContainer}>
            <span id="login-modal-title" className={styles.infoText}>আপনার মোবাইল নম্বর দিন</span>
            <div className={styles.inputContainer}>
              <label htmlFor="mobileNumber">মোবাইল নম্বর</label>
              <span className={`${styles.inputSpan} ${showErrorOutline ? styles.errorOutline : ''}`}>
                <input
                  type="tel"
                  maxLength={11}
                  onKeyUp={(e) => {
                    setMobileNumber(e.target.value);
                    setIsMobileNumberOkay(checkMobileNumber());
                    if (showErrorOutline) setShowErrorOutline(false);
                  }}
                  onChange={(e) => {
                    setMobileNumber(e.target.value);
                    setIsMobileNumberOkay(checkMobileNumber());
                    if (showErrorOutline) setShowErrorOutline(false);
                  }}
                  onKeyDown={(e) => e.key === 'Enter' && loginOperation()}
                  id="mobileNumber"
                  name="mobileNumber"
                  placeholder="মোবাইল নম্বর দিন"
                  className={styles.inputFieldMobile}
                  aria-invalid={showErrorOutline}
                  aria-describedby={showErrorOutline ? "mobile-error" : undefined}
                />{" "}
              </span>
              {showErrorOutline && (
                <span id="mobile-error" role="alert" className={styles.errorMessage}>
                  <MdErrorOutline aria-hidden="true" /> সঠিক মোবাইল নম্বর দিন
                </span>
              )}
              <button
                type="button"
                className={`btn ${styles.numberSubmit}`}
                onClick={loginOperation}
                disabled={isLoading || !isMobileNumberOkay}
                style={{ backgroundColor: !isMobileNumberOkay ? "#757575" : "#5B1674",color: !isMobileNumberOkay ? "#cecece" : "#fff" }}
              >
                {isLoading ? (
                  <Spinner animation="border" variant="light" size="sm" />
                ) : (
                  "প্রবেশ করুন"
                )}
              </button>
            </div>
          </div>
        </Modal.Body>
      </Modal>
    </>
  );
};

export default LoginModal;
