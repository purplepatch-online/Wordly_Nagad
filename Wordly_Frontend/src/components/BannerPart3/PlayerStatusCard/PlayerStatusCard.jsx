import React, { useContext, useEffect, useState } from 'react'
import styles from './PlayerStatusCard.module.css'
import { baseUrl, dataContext } from '../../../App';
import { convertToBengaliNumber } from '../helper';
import axios from 'axios';
import { fetchProfileExtraData } from '../../../services';
import handleImageError from '../../../helper/defaultImage';

const PlayerStatusCard = ({data}) => {
  const {token,extraData, setExtraData} = useContext(dataContext);
  let subscribedAtleastOne   = data.isSubscribe || data.isSubscribeSpellingBee || data.isSubscribeMemoryMatch || data.isSubscribeSudokuEasy || data.isSubscribeSudokuMedium || data.isSubscribeSudokuHard || data.isSubscribeSudokuExpert;
  useEffect(() => {
    if(!token) return;
    fetchProfileExtraData(token).then((res) => {
      console.log(res);
      setExtraData(res);
    });
  }, [token,data]);
  if(!data?.id) return <></>;
  return (<div className={styles.playerStatusCardContainer}>
    <div className={styles.playerStatusCard}>
      <div className={styles.header}>
        <div className={styles.userInfo}>
          <img src={data?.avatar_img
                    ? `${baseUrl}${data?.avatar_img}`
                    : require(`../../../assets/avatar/avatar${data?.avatar_id || 1}.png`)} alt="avatar"
                     className={styles.avatar} onError={handleImageError} />
          <div className={styles.nameContainer}>
            {/* The player's own name is a data label, not a section heading —
                as an <h3> it showed up in the document outline as a page
                section. Styling moved to `.nameContainer p` unchanged. */}
            <p className={styles.playerName}>{data?.name || `0${data?.msisdn}`} 🔥</p>
            <p>শব্দ মিলাও পুরস্কার জিতো</p>
          </div>
        </div>
        <div 
          className={`${styles.subscriptionBadge} ${(!subscribedAtleastOne) ? styles.unsubscribed : ''}`}
        >
          {subscribedAtleastOne ? 'সাবস্ক্রাইবড' : 'আনসাবস্ক্রাইবড'}
        </div>
      </div>
      
    </div></div>
  )
}

export default PlayerStatusCard