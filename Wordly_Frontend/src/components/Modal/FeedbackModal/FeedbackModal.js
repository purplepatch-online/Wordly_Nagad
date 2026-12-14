import React, { useContext, useEffect, useState } from 'react'
import Modal from "react-bootstrap/Modal";
import "../../../assets/css/modal.css";
import styles from "./FeedbackModal.module.css";
import xImg from "./assets/x.png";
import { dataContext } from '../../../App';
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
import { FaStar, FaChevronDown } from "react-icons/fa";

const FeedbackModal = ({
  showFeedbackModal,
  setShowFeedbackModal,
}) => {

  const { playerData } = useContext(dataContext);

  const [rating, setRating] = useState(0);
  const [hoverRating, setHoverRating] = useState(0);
  const [feedback, setFeedback] = useState("");
  const [feedbackType, setFeedbackType] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = React.useRef(null);
  let eventId = sessionStorage.getItem('quizPlay_eventId');
  let sourceList = {
    '151': 'Memory Match',
    '134': 'Spelling Bee',
    '79': 'Wordly Bangla',
    '67': 'Wordly English',
    '152': 'Sudoku Easy',
    '153': 'Sudoku Medium',
    '154': 'Sudoku Hard',
    '155': 'Sudoku Expert',
  }


  // let source = 
  const feedbackOptions = [
    "বাংলা পাজল খেলতে ভাল লেগেছে",
    "ইংরেজি পাজল খেলতে ভাল লেগেছে",
    "গেমটি কঠিন মনে হচ্ছে",
    "গেমটি সহজ মনে হয়েছে",
    "লেভেল/ডিফিকাল্টি উন্নত করা দরকার",
    "শব্দ/পাজল আরও ভালো দরকার",
    "Sudoku আরও লেভেল চাই",
    "Spelling Bee শব্দ কঠিন",
    "Memory Match সময় কম",
    "টেকনিক্যাল সমস্যা আছে",
    "আইডিয়া দিন, ক্যাশব্যাক জিতুন",
    "অন্যান্য"
  ];

  useEffect(() => {
    let msisdn = null;

    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("feedback-modal-view", msisdn);
    analyticEvent('feedback', 'feedback-view')

    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsDropdownOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (rating === 0 && feedbackType !== 'আইডিয়া দিন,ক্যাশব্যাক জিতুন') {
      alert("Please provide a rating.");
      return;
    }

    if (!feedbackType) {
      alert("অনুগ্রহ করে একটি বিষয় নির্বাচন করুন।");
      return;
    }

    setIsSubmitting(true);

    const formUrl = "https://docs.google.com/forms/u/0/d/e/1FAIpQLSckqo3K4149xbMxlpKTx6yrP1CbfZr7oE7NrfXWv9BbAnGUjQ/formResponse";
    const formData = new FormData();

    formData.append("entry.421594502", "Wordly");
    formData.append("entry.1977365583", playerData?.msisdn || "Anonymous");
    formData.append("entry.128970577", rating);
    formData.append("entry.1641694471", feedbackType);
    formData.append("entry.1796519877", feedback);
    formData.append("entry.1987765361", eventId ? sourceList[eventId] : "HOME");

    try {
      await fetch(formUrl, {
        method: "POST",
        mode: "no-cors",
        body: formData
      });
      setSubmitted(true);
      setRating(0);
      setFeedbackType("");
      setFeedback("");
    } catch (error) {
      console.error("Error submitting feedback:", error);
      alert("Something went wrong. Please try again later.");
    } finally {
      setIsSubmitting(false);
    }
  };

  function hideModalOperation() {
    setShowFeedbackModal(false);
  }
  return (
    <>
      <Modal
        show={showFeedbackModal}
        centered
        dialogClassName={styles.feedbackModalDialog}
        contentClassName={styles.feedbackModalContent}
        onHide={hideModalOperation}
        backdrop="static"
      >
        <img
          src={xImg}
          alt="logo"
          className={styles.xImg}
          onClick={() => {
            hideModalOperation();
            sessionStorage.removeItem('redirect');
          }}
        />
        <Modal.Body className={styles.feedbackModalBody}>
          <div className={styles.faqItem}>
            <div className={styles.question}>আপনার মতামত দিন</div>
            <div className={styles.answer}>
              {submitted ? (
                <div className={styles.successMessage}>মতামত প্রদানের জন্য ধন্যবাদ!</div>
              ) : (
                <form onSubmit={handleSubmit} className={styles.feedbackForm}>
                  <div className={styles.ratingContainer}>
                    {[1, 2, 3, 4, 5].map((star) => (
                      <FaStar
                        key={star}
                        className={styles.star}
                        color={(hoverRating || rating) >= star ? "#ffc107" : "#e4e5e9"}
                        onMouseEnter={() => setHoverRating(star)}
                        onMouseLeave={() => setHoverRating(0)}
                        onClick={() => setRating(star)}
                      />
                    ))}
                    <span className={styles.ratingText}>{rating > 0 ? `${rating} / 5` : "রেটিং দিন"}</span>
                  </div>

                  <div className={styles.customDropdown} ref={dropdownRef}>
                    <div
                      className={`${styles.dropdownHeader} ${isDropdownOpen ? styles.open : ""}`}
                      onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                    >
                      <span>{feedbackType || "মতামতের বিষয় নির্বাচন করুন"}</span>
                      <FaChevronDown className={styles.chevron} />
                    </div>
                    {isDropdownOpen && (
                      <div className={styles.dropdownList}>
                        {feedbackOptions.map((option, index) => (
                          <div
                            key={index}
                            className={`${styles.dropdownOption} ${feedbackType === option ? styles.selected : ""}`}
                            onClick={() => {
                              setFeedbackType(option);
                              setIsDropdownOpen(false);
                            }}
                          >
                            {option}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                  <textarea
                    className={styles.feedbackTextarea}
                    placeholder="বিস্তারিত লিখুন..."
                    value={feedback}
                    onChange={(e) => setFeedback(e.target.value)}
                    required={(feedbackType === "আইডিয়া দিন,ক্যাশব্যাক জিতুন") || (feedbackType === "টেকনিক্যাল সমস্যা আছে") || (feedbackType === "অন্যান্য")}
                  />
                  <button
                    type="submit"
                    className={styles.submitBtn}
                    disabled={isSubmitting}
                  >
                    {isSubmitting ? "পাঠানো হচ্ছে..." : "জমা দিন"}
                  </button>
                </form>
              )}
            </div>
          </div>
        </Modal.Body>
      </Modal>
    </>
  );
};

export default FeedbackModal;
