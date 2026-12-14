import React from 'react';
import Modal from 'react-bootstrap/Modal';
import { GiBrain } from 'react-icons/gi';
import { MdOutlineExtension, MdOutlineSpellcheck, MdGridOn } from 'react-icons/md';
import { useNavigate } from 'react-router-dom';
import activityLogSubmission from '../../../helper/activitylog';
import './QuizSelectModal.css';
import styles from './QuizSelectModal.module.css';

const GAMES = [
  { key: 'wordly',      slug: 'wordly',        label: 'ওয়ার্ডলি পাজল',   Icon: MdOutlineExtension,  color: '#e11d48' },
  { key: 'spellingBee', slug: 'spelling-bee',  label: 'স্পেলিং বি',       Icon: MdOutlineSpellcheck, color: '#f97316' },
  { key: 'memoryMatch', slug: 'memory-match',  label: 'মেমোরি ম্যাচ',     Icon: GiBrain,             color: '#a855f7' },
  { key: 'sudoku',      slug: 'sudoku',        label: 'সুডোকু চ্যালেঞ্জ', Icon: MdGridOn,            color: '#0ea5e9' },
];

const QuizSelectModal = ({ setShowQuizSelectModal }) => {
  const navigate = useNavigate();

  const handleSelect = (game) => {
    setShowQuizSelectModal(false);
    activityLogSubmission(`quiz-select-modal-${game.key}`);
    navigate(`/game/${game.slug}`);
  };

  return (
    <Modal
      show={true}
      centered
      dialogClassName="modal-dialog"
      contentClassName="modalContentQuizSelectModal"
      onHide={() => setShowQuizSelectModal(false)}
    >
      <Modal.Body style={{ padding: '20px', borderRadius: '16px', backgroundColor: '#fff' }}>
        <div className={styles.header}>
          <h3 className={styles.title}>গেম সিলেক্ট করুন</h3>
          <button className={styles.closeBtn} onClick={() => setShowQuizSelectModal(false)}>×</button>
        </div>
        <div className={styles.list}>
          {GAMES.map((game) => {
            const { Icon, color } = game;
            return (
              <div key={game.key} className={styles.item} onClick={() => handleSelect(game)}>
                <div className={styles.iconBadge} style={{ background: color + '22', color }}>
                  <Icon size={22} />
                </div>
                <span className={styles.label}>{game.label}</span>
              </div>
            );
          })}
        </div>
      </Modal.Body>
    </Modal>
  );
};

export default QuizSelectModal;
