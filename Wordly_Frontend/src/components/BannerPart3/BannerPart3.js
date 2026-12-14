import React, { useContext, useEffect, useState } from "react";

import styles from "./BannerPage.module.css";
import cardStyles from "./GameCards.module.css";
import "./BannerPart3.css";
import { baseUrl, dataContext, portal } from "../../App";
import { useNavigate } from "react-router-dom";
import activityLogSubmission from "../../helper/activitylog";
import analyticEvent from "../../helper/gaEvent";
import { AiOutlineInfoCircle } from "react-icons/ai";
import { LuClock3 } from "react-icons/lu";
import { GrCircleQuestion } from "react-icons/gr";
import { MdOutlineLayers } from "react-icons/md";
import PromotionalBanner from "./PromotionalBanner/PromotionalBanner";
import PlayerStatusCard from "./PlayerStatusCard/PlayerStatusCard";
import PlayingHistory from "./PlayingHistory/PlayingHistory";
import OtherQuizesChallanges from "./QuizChallenges/OtherQuizesChallanges";
import TournamentInfoModal from "../Modal/TournamentInfoModal/TournamentInfoModal";
import wordlyImg from "./img/v2/wordly.jpeg";
import spellingBeeImg from "./img/v2/spellingBee.jpeg";
import memoryMatchImg from "./img/v2/memoryMatch.jpeg";
import sudokuImg from "./img/v2/sudoku.jpeg";

const BannerPart3 = ({ props }) => {
  const navigate = useNavigate();
  const {
    playerData,
    events,
  } = useContext(dataContext);
  const {
    quizClickHandlerInLogin,
    setActiveBottom,
    setShowGameSelectionModal,
    setShowSpellingInfoModal,
    setShowLoginModal,
    handleSubscriptionById,
    setShowDifficultyModal
  } = props;

  const [showTournamentInfoModal, setShowTournamentInfoModal] = useState(false);
  const [activeInfoService, setActiveInfoService] = useState(null);

  useEffect(() => {
    let msisdn = null;

    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("home", msisdn);
    analyticEvent("home", "home-view");
  }, []);


  function handleWordlyBannerClick() {
    if (!playerData?.id) { setShowLoginModal(true); return; }
    if (!playerData?.isSubscribe) { handleSubscriptionById(67); return; }
    setShowGameSelectionModal(true)
  }
  function handleMemoryMatchBannerClick() {
    if (!playerData?.id) { setShowLoginModal(true); return; }
    if (!playerData?.isSubscribeMemoryMatch) { handleSubscriptionById(151); return; }
    setShowDifficultyModal(true)
  }
  function handleSudokuBannerClick() {
    if (!playerData?.id) { setShowLoginModal(true); return; }
    navigate('/sudoku-play')
  }

  function openInfoModal(e, serviceType) {
    e.stopPropagation();
    setActiveInfoService(serviceType);
    setShowTournamentInfoModal(true);
  }

  const games = [
    { img: wordlyImg,      title: 'ওয়ার্ডলি পাজল',   serviceType: 'Wordly',      onClick: handleWordlyBannerClick,                       log: 'wordly_banner_clicked',       TimeIcon: LuClock3,    QuestionIcon: GrCircleQuestion, timeText: '১৮০ সেকেন্ড',        questionText: '৬০ টি শব্দ' },
    { img: spellingBeeImg, title: 'স্পেলিং বি',       serviceType: 'SpellingBee', onClick: () => quizClickHandlerInLogin(134, playerData), log: 'spellingBee_banner_clicked',  TimeIcon: LuClock3,    QuestionIcon: GrCircleQuestion, timeText: '১৮০ সেকেন্ড',        questionText: 'আনলিমিটেড ওয়ার্ড' },
    { img: memoryMatchImg, title: 'মেমোরি ম্যাচ',     serviceType: 'MemoryMatch', onClick: handleMemoryMatchBannerClick,                  log: 'memoryMatch_banner_clicked',  TimeIcon: LuClock3,    QuestionIcon: MdOutlineLayers,  timeText: 'আনলিমিটেড রাউন্ড',     questionText: 'তিনটি লেভেল' },
    { img: sudokuImg,      title: 'সুডোকু চ্যালেঞ্জ', serviceType: 'allSudokuLevel', onClick: handleSudokuBannerClick,                       log: 'sudoku_banner_clicked',       TimeIcon: LuClock3,    QuestionIcon: MdOutlineLayers,  timeText: 'আনলিমিটেড রাউন্ড',     questionText: 'চারটি লেভেল' },
  ];

  return (
    <>
      <div className={styles.bannerPageBody}>
        <PlayerStatusCard data={playerData} />
        {/* Gives the four <h3> game titles a parent level. Without it the page
            jumps h1 -> h3, which reads as a missing section to a screen reader. */}
        <h2 className="sr-only">গেমসমূহ</h2>
        <div className={cardStyles.gameList}>
          {games.map(game => (
            <div
              key={game.serviceType}
              className={cardStyles.gameCard}
              onClick={() => { game.onClick(); activityLogSubmission(game.log, playerData?.msisdn); }}
            >
              {/* alt="" — the <h3> directly below already announces the game name */}
              <img src={game.img} className={cardStyles.bannerImage} alt="" loading="lazy" />
              <div className={cardStyles.gameInfo}>
                <h3 className={cardStyles.gameTitle}>{game.title}</h3>
                <div className={cardStyles.metaRow}>
                  <div className={cardStyles.metaStack}>
                    <div className={cardStyles.metaItem}>
                      <game.TimeIcon className={cardStyles.metaIcon} />
                      <span>{game.timeText}</span>
                    </div>
                    <div className={cardStyles.metaItem}>
                      <game.QuestionIcon className={cardStyles.metaIcon} />
                      <span>{game.questionText}</span>
                    </div>
                  </div>
                  <div className={cardStyles.metaButtons}>
                    <button
                      className={cardStyles.infoButton}
                      onClick={(e) => openInfoModal(e, game.serviceType)}
                    >
                      <AiOutlineInfoCircle className={cardStyles.infoIcon} />
                      ইনফো
                    </button>
                    <button className={cardStyles.playButton}>খেলুন →</button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        <PromotionalBanner
          bannerSrc={`/banners/promo/refer_v2.webp`}
          label="রেফার করে পুরস্কার জিতুন"
          handleClick={() => { setActiveBottom('referral'); activityLogSubmission('wordly_banner_1'); }}
        />

        <OtherQuizesChallanges />

        <PlayingHistory events={events} playerData={playerData} quizClickHandler={quizClickHandlerInLogin} />
      </div>

      {showTournamentInfoModal && (
        <TournamentInfoModal
          showTournamentInfoModal={showTournamentInfoModal}
          setShowTournamentInfoModal={setShowTournamentInfoModal}
          activeInfoService={activeInfoService}
        />
      )}
    </>
  );
};

export default BannerPart3;
