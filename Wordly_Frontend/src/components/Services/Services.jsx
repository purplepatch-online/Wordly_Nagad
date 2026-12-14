import { useContext, useState } from 'react'
import { dataContext } from '../../App'
import { fetchSubscriptionUrl } from '../../services'
import { useNavigate } from 'react-router-dom'
import TournamentInfoModal from '../Modal/TournamentInfoModal/TournamentInfoModal'
import cardStyles from '../BannerPart3/GameCards.module.css'
import { AiOutlineInfoCircle } from 'react-icons/ai'
import { LuClock3 } from 'react-icons/lu'
import { GrCircleQuestion } from 'react-icons/gr'
import { MdOutlineLayers } from 'react-icons/md'
import wordlyImg from '../BannerPart3/img/updated_img/wordly.jpg'
import spellingBeeImg from '../BannerPart3/img/updated_img/spellingBee.jpg'
import memoryMatchImg from '../BannerPart3/img/updated_img/memoryMatch.jpg'
import sudokuImg from '../BannerPart3/img/updated_img/sudoku.jpg'

const Services = ({ props }) => {
  const { playerData, token } = useContext(dataContext);
  const [activeInfoService, setActiveInfoService] = useState('Wordly');
  const [showTournamentInfoModal, setShowTournamentInfoModal] = useState(false);
  const navigate = useNavigate();
  const { quizClickHandlerInLogin, setShowLoginModal, setShowLoadingModal, setShowGameSelectionModal, setShowDifficultyModal } = props;

  function handleSubscriptionClick(service_type) {
    if (!playerData?.id) {
      sessionStorage.setItem("login_ServiceType", service_type)
      setShowLoginModal(true)
      return
    }
    setShowLoadingModal(true)
    fetchSubscriptionUrl(token, service_type)
      .then((res) => {
        if (res?.redirectURL) {
          window.location.replace(`${res?.redirectURL}`);
        } else {
          console.error('Something went wrong. Redirect URL not found', res);
          setShowLoadingModal(false)
        }
      }).catch(() => setShowLoadingModal(false))
  }

  function openInfoModal(e, serviceType) {
    e.stopPropagation();
    setActiveInfoService(serviceType);
    setShowTournamentInfoModal(true);
  }

  function handleWordlyClick() {
    if (!playerData?.id) { setShowLoginModal(true); return; }
    if (!playerData?.isSubscribeWordly) { handleSubscriptionClick('Wordly'); return; }
    setShowGameSelectionModal(true);
  }

  function handleMemoryMatchClick() {
    if (!playerData?.id) { setShowLoginModal(true); return; }
    if (!playerData?.isSubscribeMemoryMatch) { handleSubscriptionClick('MemoryMatch'); return; }
    setShowDifficultyModal(true);
  }

  function handleSudokuClick() {
    if (!playerData?.id) { setShowLoginModal(true); return; }
    navigate('/sudoku-play');
  }

  const games = [
    { img: wordlyImg,      title: 'ওয়ার্ডলি পাজল',   serviceType: 'Wordly',         onClick: handleWordlyClick,                             TimeIcon: LuClock3, QuestionIcon: GrCircleQuestion, timeText: '১৮০ সেকেন্ড',      questionText: '৬০ টি শব্দ' },
    { img: spellingBeeImg, title: 'স্পেলিং বি',       serviceType: 'SpellingBee',    onClick: () => quizClickHandlerInLogin(134, playerData), TimeIcon: LuClock3, QuestionIcon: GrCircleQuestion, timeText: '১৮০ সেকেন্ড',      questionText: 'আনলিমিটেড ওয়ার্ড' },
    { img: memoryMatchImg, title: 'মেমোরি ম্যাচ',     serviceType: 'MemoryMatch',    onClick: handleMemoryMatchClick,                        TimeIcon: LuClock3, QuestionIcon: MdOutlineLayers,  timeText: 'আনলিমিটেড রাউন্ড', questionText: 'তিনটি লেভেল' },
    { img: sudokuImg,      title: 'সুডোকু চ্যালেঞ্জ', serviceType: 'allSudokuLevel', onClick: handleSudokuClick,                             TimeIcon: LuClock3, QuestionIcon: MdOutlineLayers,  timeText: 'আনলিমিটেড রাউন্ড', questionText: 'চারটি লেভেল' },
  ];

  return (
    <>
      {/* Gives the four <h3> game titles a parent level — see BannerPart3.js */}
      <h2 className="sr-only">গেমসমূহ</h2>
      <div className={cardStyles.gameList}>
        {games.map(game => (
          <div
            key={game.serviceType}
            className={cardStyles.gameCard}
            onClick={() => game.onClick()}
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
                  <button
                    className={cardStyles.playButton}
                    onClick={(e) => { e.stopPropagation(); game.onClick(); }}
                  >
                    খেলুন →
                  </button>
                </div>
              </div>
            </div>
          </div>
        ))}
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
}

export default Services
