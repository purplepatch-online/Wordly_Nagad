import React, { useContext, useEffect, useState } from 'react';
import { FaEdit } from 'react-icons/fa';
import styles from './ProfileUpper.module.css';
import handleImageError from '../../../helper/defaultImage';
import { baseUrl, dataContext } from '../../../App';
import { convertToBengaliNumber } from '../../BannerPart3/helper';
const ProfileUpper = ({ playerData,setShowProfileEditModal }) => {
  const {extraData, setExtraData} = useContext(dataContext);
  const [totalRank, setTotalRank] = useState(0);
  const [grandTotal, setGrandTotal] = useState(null);
  let subscribedAtleastOne   = playerData?.isSubscribe || playerData?.isSubscribeSpellingBee || playerData?.isSubscribeMemoryMatch || playerData?.isSubscribeSudokuEasy || playerData?.isSubscribeSudokuMedium || playerData?.isSubscribeSudokuHard || playerData?.isSubscribeSudokuExpert;
  useEffect(() => {
    setTotalRank(playerData?.winner?.[0]?.User_Rank);
  }, [playerData]);

  useEffect(() => {
    if (!playerData?.msisdn) return;
    fetch(`${baseUrl}/money/user/wordly/win-amount/?msisdn=${playerData.msisdn}`)
      .then(res => res.json())
      .then(data => setGrandTotal(data?.summary?.grand_total ?? 0))
      .catch(() => setGrandTotal(0));
  }, [playerData?.msisdn]);
  return (
    <div className={styles.profileUpper}>
      {/* Profile Header */}
      <div className={styles.profileHeader}>
        <div className={styles.profileInfo}>
          <img 
            src={playerData?.avatar_img
              ? `${baseUrl}/media/${playerData?.avatar_img}`
              : require(`../../../assets/avatar/avatar${playerData?.avatar_id || 1}.png`)} 
            alt="profile" 
            className={styles.profileAvatar}
            onError={handleImageError}
          />
          <div className={styles.profileName}>
            <h2>{(playerData?.name ? playerData?.name : `0${playerData?.msisdn}`)}</h2>
            <span className={`${styles.subscriberBadge} ${(!subscribedAtleastOne) ? styles.unsubscribed : ''}`}>
              {subscribedAtleastOne ? 'সাবস্ক্রাইবড' : 'আনসাবস্ক্রাইবড'}</span>
          </div>
        </div>
        <button className={styles.editButton} onClick={() => setShowProfileEditModal(true)}>
          <FaEdit />
        </button>
      </div>

      {/* Score Section */}
      <div className={styles.scoreSection}>
        <div className={styles.averageScore}>
          <div>অ্যাভারেজ পাজল স্কোর</div>
          <div>{extraData?.AverageQuizScore ? convertToBengaliNumber(Math.round(extraData?.AverageQuizScore)) : '০'}/৬০</div>
        </div>
        <div className={styles.progressBar}>
          <div 
            className={styles.progress} 
            style={{width: `${((extraData?.AverageQuizScore ?? 0)/60) * 100}%`}}
          ></div>
        </div>
      </div>

      <div className={styles.totalEarnings}>
        <span>টোটাল আয়</span>
        <span>{grandTotal !== null ? convertToBengaliNumber(grandTotal) : '...'} টাকা</span>
      </div>

    </div>
  );
};

export default ProfileUpper;
