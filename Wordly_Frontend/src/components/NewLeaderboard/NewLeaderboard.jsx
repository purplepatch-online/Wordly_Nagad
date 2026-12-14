import React, { useContext, useEffect } from 'react';
import leaderSpellingImg from './cards/leader_spelling.png';
import leaderWordlyImg from './cards/leader_wordly.png';
import leaderMemoryImg from './cards/leader_memory.png';
import leaderSudokuImg from './cards/leader_sudoku.png'

import { dataContext } from '../../App';
import { handlePushNotification } from '../../helper/notificationHandler';

export default function NewLeaderboard({ setShowNewLeaderboardModal }) {
  const { setActiveLeaderboardName } = useContext(dataContext);
  useEffect(()=>{
    // handlePushNotification('referNotification', 'বন্ধুকে রেফার করুন', 'দুজনেই জিতুন ১০ টাকা ক্যাশ ইন!','রেফার করুন', '/?page=referral',false);
  },[])

  return (
    <>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px', padding:'16px' }}>
        <img src={leaderWordlyImg} onClick={()=>{setShowNewLeaderboardModal(true);setActiveLeaderboardName('leaderboard_wordly_english')}} alt="" style={{ width: '100%', maxWidth: '100%',borderRadius:'6px', cursor:'pointer' }} />
        <img src={leaderMemoryImg} onClick={()=>{setShowNewLeaderboardModal(true);setActiveLeaderboardName('leaderboard_memory_e')}} alt="" style={{ width: '100%', maxWidth: '100%',borderRadius:'6px', cursor:'pointer' }} />
        <img src={leaderSpellingImg} onClick={()=>{setShowNewLeaderboardModal(true);setActiveLeaderboardName('leaderboard_spelling')}} alt="" style={{ width: '100%', maxWidth: '100%',borderRadius:'6px', cursor:'pointer' }} />
        <img src={leaderSudokuImg} onClick={()=>{setShowNewLeaderboardModal(true);setActiveLeaderboardName('leaderboard_sudoku_e')}} alt="" style={{ width: '100%', maxWidth: '100%',borderRadius:'6px', cursor:'pointer' }} />
      </div>
    </>
  );
};
