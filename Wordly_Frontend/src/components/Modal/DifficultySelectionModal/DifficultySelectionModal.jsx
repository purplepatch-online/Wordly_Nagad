import { useState, useEffect, useContext } from "react";
import Modal from "react-bootstrap/Modal";
import styles from "./DifficultySelectionModal.module.css";
import { dataContext } from "../../../App";
import { fetchUserPlayingHistory } from "../../../services";

const LEVEL_CONFIG = [
  {
    id: "beginner",
    tierIndex: 1,
    name: "Starter Zone",
    grid: "4×4",
    badge: "Match Starter 🧩",
    completionKey: "easy",
    threshold: 3,
    unlockRequirement: null,
  },
  {
    id: "intermediate",
    tierIndex: 2,
    name: "Pro Arena",
    grid: "6×4",
    badge: "Memory Pro ⚡",
    completionKey: "medium",
    threshold: 3,
    unlockRequirement: "Starter Zone-এ ৩টি বোর্ড সম্পূর্ণ করুন",
  },
  {
    id: "advanced",
    tierIndex: 3,
    name: "Master Challenge",
    grid: "8×4",
    badge: "Memory Legend 👑",
    completionKey: "hard",
    threshold: 3,
    unlockRequirement: "Pro Arena-এ ৩টি বোর্ড সম্পূর্ণ করুন",
  },
];

const DifficultySelectionModal = ({
  showModal,
  setShowModal,
  onDifficultySelect,
}) => {
  const { token } = useContext(dataContext);
  const [loading, setLoading] = useState(false);
  const [completions, setCompletions] = useState({ easy: 0, medium: 0, hard: 0 });
  const [unlockedUpTo, setUnlockedUpTo] = useState(1);

  useEffect(() => {
    if (!showModal || !token) return;
    setLoading(true);
    fetchUserPlayingHistory(token)
      .then((data) => {
        const history = (data?.memorymatch_history || []).filter(
          (h) => h.time_taken > 0
        );
        const easy = history.filter((h) => h.category === "easy").length;
        const medium = history.filter((h) => h.category === "medium").length;
        const hard = history.filter((h) => h.category === "hard").length;
        setCompletions({ easy, medium, hard });
        let unlocked = 1;
        if (easy >= 3) unlocked = 2;
        if (medium >= 3) unlocked = 3;
        setUnlockedUpTo(unlocked);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [showModal, token]);

  return (
    <Modal
      show={showModal}
      centered
      dialogClassName={styles.difficultyModalDialog}
      contentClassName={styles.difficultyModalContent}
      onHide={() => setShowModal(false)}
    >
      <Modal.Body className={styles.difficultyModalBody}>
        <button
          className={styles.closeButton}
          onClick={() => setShowModal(false)}
        >
          ✕
        </button>
        <div className={styles.infoContainer}>
          <span className={styles.infoText}>লেভেল নির্বাচন করুন</span>
        </div>
        <div className={styles.difficultyContainer}>
          {loading ? (
            <div className={styles.loadingState}>লোড হচ্ছে...</div>
          ) : (
            LEVEL_CONFIG.map((level) => {
              const unlocked = unlockedUpTo >= level.tierIndex;
              const count = completions[level.completionKey];
              const completed = count >= level.threshold;
              const progress = Math.min(count, level.threshold);

              return (
                <div
                  key={level.id}
                  className={`${styles.difficultyItem} ${!unlocked ? styles.difficultyItemLocked : ""}`}
                  onClick={() => {
                    if (!unlocked) return;
                    onDifficultySelect(level.id);
                    setShowModal(false);
                  }}
                >
                  <div className={styles.levelInfo}>
                    <div className={styles.levelTop}>
                      {!unlocked && <span className={styles.lockIcon}>🔒</span>}
                      <span className={styles.levelName}>{level.name}</span>
                      <span className={styles.levelGrid}>{level.grid}</span>
                    </div>
                    {unlocked && (
                      <div className={styles.levelBottom}>
                        {completed ? (
                          <span className={styles.levelBadge}>{level.badge}</span>
                        ) : (
                          <>
                            <div className={styles.progressBar}>
                              <div
                                className={styles.progressFill}
                                style={{ width: `${(progress / level.threshold) * 100}%` }}
                              />
                            </div>
                            <span className={styles.levelProgress}>{progress}/{level.threshold}</span>
                          </>
                        )}
                      </div>
                    )}
                    {!unlocked && level.unlockRequirement && (
                      <div className={styles.lockRequirement}>{level.unlockRequirement}</div>
                    )}
                  </div>
                  {unlocked && <span className={styles.arrowText}>→</span>}
                </div>
              );
            })
          )}
        </div>
      </Modal.Body>
    </Modal>
  );
};

export default DifficultySelectionModal;
