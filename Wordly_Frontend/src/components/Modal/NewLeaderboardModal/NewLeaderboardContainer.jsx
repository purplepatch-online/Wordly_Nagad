import { useContext, useEffect, useState } from 'react';
import { baseUrl, dataContext } from '../../../App';
import handleImageError from '../../../helper/defaultImage';
import CurrentUserCard from './CurrentUserCard';
import styles from './NewLeaderboardContainer.module.css';
export default function NewLeaderboardContainer({setActiveLeaderboardName,activeLeaderboardName,leaderBoardData, rankOneData, rankTwoData, rankThreeData, currentUserData}) {
  // const 
  const { playerData } = useContext(dataContext);
  const [currentUserMsisdn, setCurrentUserMsisdn] = useState(null);
  useEffect(() => {
    if(playerData){
      setCurrentUserMsisdn(playerData?.msisdn);
    }else{
      setCurrentUserMsisdn(null);
    }
  }, [playerData])
  let leaderboardNavigationName={topName:'',subName:[]};
  const isMemoryMatchList = false;
  let isHideScore =['winner_y_memory_easy','winner_y_memory_medium','winner_y_memory_hard',
    'winner_y_sudoku_e','winner_y_sudoku_m','winner_y_sudoku_h','winner_y_sudoku_ex',
    'leaderboard_memory_e','leaderboard_memory_m','leaderboard_memory_h',
    'leaderboard_sudoku_e','leaderboard_sudoku_m','leaderboard_sudoku_h','leaderboard_sudoku_ex',
  ].includes(activeLeaderboardName);
  let isShowDays = ['winner_memory_easy','winner_memory_medium','winner_memory_hard',
    'winner_sudoku_e','winner_sudoku_m','winner_sudoku_h','winner_sudoku_ex',
    'leaderboard_w_memory_e','leaderboard_w_memory_m','leaderboard_w_memory_h',
    'leaderboard_w_sudoku_e','leaderboard_w_sudoku_m','leaderboard_w_sudoku_h','leaderboard_w_sudoku_ex',
    'winner_t_sudoku_e','winner_t_sudoku_m','winner_t_sudoku_h','winner_t_sudoku_ex',
  ].includes(activeLeaderboardName);
  const leaderboardConfigs = {
    memoryMatch: {
      winners: {
        'winner_y_memory_easy': 'গতদিনের উইনার - Easy',
        'winner_y_memory_medium': 'গতদিনের উইনার - Medium',
        'winner_y_memory_hard': 'গতদিনের উইনার - Hard',
        // 'winner_memory_easy': 'গতসপ্তাহের উইনার - Easy',
        // 'winner_memory_medium': 'গতসপ্তাহের উইনার - Medium',
        // 'winner_memory_hard': 'গতসপ্তাহের উইনার - Hard'
      },
      leaderboards: {
        'leaderboard_memory_e': 'Easy',
        'leaderboard_memory_m': 'Medium',
        'leaderboard_memory_h': 'Hard',
        // 'leaderboard_w_memory_e': 'উইকলি স্কোর - Easy',
        // 'leaderboard_w_memory_m': 'উইকলি স্কোর - Medium',
        // 'leaderboard_w_memory_h': 'উইকলি স্কোর - Hard'
      }
    },
    sudoku: {
      leaderboards: {
        'leaderboard_sudoku_e': 'Starter',
        'leaderboard_sudoku_m': 'Advanced',
        'leaderboard_sudoku_h': 'Champion',
        'leaderboard_sudoku_ex': 'Pro',
        // 'leaderboard_w_sudoku_e': 'উইকলি স্কোর - Starter',
        // 'leaderboard_w_sudoku_m': 'উইকলি স্কোর - Advanced',
        // 'leaderboard_w_sudoku_h': 'উইকলি স্কোর - Champion',
        // 'leaderboard_w_sudoku_ex': 'উইকলি স্কোর - Pro',
      },
      winners: {
        'winner_y_sudoku_e': 'Starter',
        'winner_y_sudoku_m': 'Advanced',
        'winner_y_sudoku_h': 'Champion',
        'winner_y_sudoku_ex': 'Pro',
        // 'winner_sudoku_e': 'গতসপ্তাহের উইনার - Easy',
        // 'winner_sudoku_m': 'গতসপ্তাহের উইনার - Medium',
        // 'winner_sudoku_h': 'গতসপ্তাহের উইনার - Hard',
        // 'winner_sudoku_ex': 'গতসপ্তাহের উইনার - Expert',
        // 'winner_t_sudoku_e': 'টুর্নামেন্ট টপ স্কোরার - Starter',
        // 'winner_t_sudoku_m': 'টুর্নামেন্ট টপ স্কোরার - Advanced',
        // 'winner_t_sudoku_h': 'টুর্নামেন্ট টপ স্কোরার - Champion',
        // 'winner_t_sudoku_ex': 'টুর্নামেন্ট টপ স্কোরার - Pro',
      }
    }
  };
  const isMemoryMatchWinnerList = Object.keys(leaderboardConfigs.memoryMatch.winners).includes(activeLeaderboardName);
  const isMemoryMatchLeaderbordList = Object.keys(leaderboardConfigs.memoryMatch.leaderboards).includes(activeLeaderboardName);
  const isSudokuLeaderbordList = Object.keys(leaderboardConfigs.sudoku.leaderboards).includes(activeLeaderboardName);
  const isSudokuWinnerList = Object.keys(leaderboardConfigs.sudoku.winners).includes(activeLeaderboardName);
  switch (activeLeaderboardName) {
    // case 'leaderboard_wordly_bangla':
    //   leaderboardNavigationName = {topName:'Wordly',subName:[{leaderboard_wordly_bangla:'বাংলা'},{leaderboard_wordly_english:'English'},{leaderboard_w_wordly:'উইকলি স্কোর'}]};
    //   break;
    case 'leaderboard_wordly_english':
      leaderboardNavigationName = {topName:'Wordly',subName:[{leaderboard_wordly_english:'ডেইলি স্কোর'},{leaderboard_w_wordly:'উইকলি স্কোর'}]};
      break;
    case 'leaderboard_w_wordly':
      leaderboardNavigationName = {topName:'Wordly',subName:[{leaderboard_wordly_english:'ডেইলি স্কোর'},{leaderboard_w_wordly:'উইকলি স্কোর'}]};
      break;
    case 'leaderboard_spelling':
      leaderboardNavigationName = {topName:'Spelling Bee',subName:[{leaderboard_spelling:'ডেইলি স্কোর'},{leaderboard_w_spelling:'উইকলি স্কোর'}]};
      break;
    case 'leaderboard_w_spelling':
      leaderboardNavigationName = {topName:'Spelling Bee',subName:[{leaderboard_spelling:'ডেইলি স্কোর'},{leaderboard_w_spelling:'উইকলি স্কোর'}]};
      break;
    case 'leaderboard_memory_e':
    case 'leaderboard_memory_m':
    case 'leaderboard_memory_h':
    case 'leaderboard_w_memory_e':
    case 'leaderboard_w_memory_m':
    case 'leaderboard_w_memory_h':
      leaderboardNavigationName = {topName:'Memory Match - ডেইলি স্কোর',subName:Object.entries(leaderboardConfigs.memoryMatch.leaderboards).map(([key, value]) => ({ [key]: value }))};
      break;
    case 'leaderboard_sudoku_e':
    case 'leaderboard_sudoku_m':
    case 'leaderboard_sudoku_h':
    case 'leaderboard_sudoku_ex':
    case 'leaderboard_w_sudoku_e':
    case 'leaderboard_w_sudoku_m':
    case 'leaderboard_w_sudoku_h':
    case 'leaderboard_w_sudoku_ex':
      leaderboardNavigationName = {topName:'Sudoku - ডেইলি স্কোর',subName:Object.entries(leaderboardConfigs.sudoku.leaderboards).map(([key, value]) => ({ [key]: value }))};
      break;

    case 'winner_y_wordly':
        leaderboardNavigationName = {topName:'Wordly',subName:[{winner_y_wordly:'গতদিনের উইনার'},{winner_t_wordly:'টুর্নামেন্ট টপ স্কোরার'}]};
        break;
    case 'winner_t_wordly':
        leaderboardNavigationName = {topName:'Wordly',subName:[{winner_y_wordly:'গতদিনের উইনার'},{winner_t_wordly:'টুর্নামেন্ট টপ স্কোরার'}]};
        break;
    case 'winner_spelling':
      leaderboardNavigationName = {topName:'Spelling Bee',subName:[{winner_y_spelling:'গতদিনের উইনার'},{winner_spelling:'গতসপ্তাহের উইনার'}]};
      break;
    case 'winner_y_spelling':
      leaderboardNavigationName = {topName:'Spelling Bee',subName:[{winner_y_spelling:'গতদিনের উইনার'},{winner_spelling:'গতসপ্তাহের উইনার'}]};
      break;
    case 'winner_memory':
      leaderboardNavigationName = {topName:'Memory Match',subName:[{winner_y_memory:'গতদিনের উইনার'},{winner_memory:'গতসপ্তাহের উইনার'}]};
      break;
    case 'winner_y_memory':
      leaderboardNavigationName = {topName:'Memory Match',subName:[{winner_y_memory:'গতদিনের উইনার'},{winner_memory:'গতসপ্তাহের উইনার'}]};
      break;
    case 'winner_memory_easy':
    case 'winner_y_memory_easy':
    case 'winner_memory_medium':
    case 'winner_y_memory_medium':
    case 'winner_memory_hard':
    case 'winner_y_memory_hard':
      leaderboardNavigationName = {topName:'Memory Match',subName:Object.entries(leaderboardConfigs.memoryMatch.winners).map(([key, value]) => ({ [key]: value }))};
      break;
    case 'winner_y_sudoku_e':
    case 'winner_y_sudoku_m':
    case 'winner_y_sudoku_h':
    case 'winner_y_sudoku_ex':
    // case 'winner_sudoku_e':
    // case 'winner_sudoku_m':
    // case 'winner_sudoku_h':
    // case 'winner_sudoku_ex':
    // case 'winner_t_sudoku_e':
    // case 'winner_t_sudoku_m':
    // case 'winner_t_sudoku_h':
    // case 'winner_t_sudoku_ex':
      leaderboardNavigationName = {topName:'Sudoku - গতদিনের উইনার',subName:Object.entries(leaderboardConfigs.sudoku.winners).map(([key, value]) => ({ [key]: value }))};
      break;
    default:
      leaderboardNavigationName={topName:'',subName:[]}
  }
  return (
    <>
    <div className={styles.container}>
      {/* Top Section - Navigation and Top 3 */}
      <div className={styles.topSection}>
        {/* Main Navigation */}
        <div className={styles.mainNav}>
          <button
            className={`${styles.mainNavButton} ${styles.mainNavActive}`}
          >
            {leaderboardNavigationName.topName}
          </button>
        </div>

        {/* Sub Navigation */}
        
          <div className={styles.subNav}>
              {
              (isMemoryMatchWinnerList)?leaderboardNavigationName.subName.map((subItem, index) => {
                // Create a select dropdown instead of buttons
                if (index === 0) {
                  // Only render the select once, at the first index
                  return (
                    <select
                      key="memory-match-select"
                      className={styles.subNavSelect}
                      value={activeLeaderboardName}
                      onChange={e => setActiveLeaderboardName(e.target.value)}
                    >
                      {leaderboardNavigationName.subName.map((optionItem, optionIdx) => {
                        const optionKey = Object.keys(optionItem)[0];
                        return (
                          <option key={optionKey} value={optionKey}>
                            {optionItem[optionKey]}
                          </option>
                        );
                      })}
                    </select>
                  );
                }
                return null;
              }):leaderboardNavigationName.subName.map((subItem, index) => {
                const key = Object.keys(subItem)[0];
                return (
                  <button
                    key={key}
                    className={`${styles.subNavButton} ${activeLeaderboardName === key ? styles.subNavActive : ''}`}
                    onClick={() => setActiveLeaderboardName(key)}
                  >
                    {subItem[key]}
                  </button>
                );
              })
              }
            
          </div>
      
        

        <div className={styles.topPlayers}>
          {/* Second Place */}
          <div className={styles.playerCard2}>
            <div className={styles.avatarWrapper}>
              <img
                src={
                  rankTwoData?.avatar_img
                    ? `${baseUrl}/media/${rankTwoData?.avatar_img}`
                    : require(`../../../assets/avatar/avatar${rankTwoData?.avatar_id || 1}.png`)
                }
                alt="Second"
                className={styles.avatar2}
                onError={handleImageError}
              />
              <div className={styles.crownNumber2}></div>
            </div>
            <div className={styles.dataWrapper}>
              <div className={styles.msisdn}>
                {rankTwoData?.msisdn ? `0${(rankTwoData.msisdn).toString().slice(0, 3)}****${(rankTwoData.msisdn).toString().slice(-3)}` : ''}
              </div>
              {rankTwoData?.msisdn && <div className={styles.scoreInfo}>
                {isShowDays ? '' : isHideScore  ? <span className={styles.scoreValue}>Time</span> : <span className={styles.scoreValue}>Score: {rankTwoData?.score}</span>}
                {isShowDays &&<span className={styles.scoreValue}>Days: {rankTwoData?.score}</span>}
                <span className={styles.timeValue}>{rankTwoData?.time_taken}s</span>
              </div>}
            </div>
          </div>

          {/* First Place */}
          <div className={styles.playerCard1}>
            <div className={styles.avatarWrapper}>
              <img src="/crown.png" alt="Crown" className={styles.crown} />
              <img
                src={
                  rankOneData?.avatar_img
                    ? `${baseUrl}/media/${rankOneData?.avatar_img}`
                    : require(`../../../assets/avatar/avatar${rankOneData?.avatar_id || 1}.png`)
                }
                alt="First"
                className={styles.avatar1}
                onError={handleImageError}
              />
              <div className={styles.crownNumber}></div>
            </div>
            <div className={styles.dataWrapper} style={{ bottom: '24px' }}>
              <div className={styles.msisdn} style={{ fontSize: '14px', fontWeight: '500' }}>
                {rankOneData?.msisdn ? `0${(rankOneData.msisdn).toString().slice(0, 3)}****${(rankOneData.msisdn).toString().slice(-3)}` : ''}
              </div>
              {rankOneData?.msisdn && <div className={styles.scoreInfo}>
                {isShowDays ? '' : isHideScore  ? <span className={styles.scoreValue} style={{ fontSize: '16px', fontWeight: '700' }}>Time</span> : <span className={styles.scoreValue} style={{ fontSize: '16px', fontWeight: '700' }}>Score: {rankOneData?.score}</span>}
                {isShowDays &&<span className={styles.scoreValue} style={{ fontSize: '16px', fontWeight: '700' }}>Days: {rankOneData?.score}</span>}
                <span className={styles.timeValue} style={{ fontSize: '12px', fontWeight: '500' }}>{rankOneData?.time_taken}s</span>
              </div>}
            </div>
          </div>

          {/* Third Place */}
          <div className={styles.playerCard3}>
            <div className={styles.avatarWrapper}>
              <img
                src={
                  rankThreeData?.avatar_img
                    ? `${baseUrl}/media/${rankThreeData?.avatar_img}`
                    : require(`../../../assets/avatar/avatar${rankThreeData?.avatar_id || 1}.png`)
                }
                alt="Third"
                className={styles.avatar3}
                onError={handleImageError}
              />
              <div className={styles.crownNumber3}></div>
            </div>
            <div className={styles.dataWrapper}>
              <div className={styles.msisdn}>
                {rankThreeData?.msisdn ? `0${(rankThreeData.msisdn).toString().slice(0, 3)}****${(rankThreeData.msisdn).toString().slice(-3)}` : ''}
              </div>
              {rankThreeData?.msisdn && <div className={styles.scoreInfo}>
                {isShowDays ? '' : isHideScore  ? <span className={styles.scoreValue}>Time</span> : <span className={styles.scoreValue}>Score: {rankThreeData?.score}</span>}
                {isShowDays &&<span className={styles.scoreValue}>Days: {rankThreeData?.score}</span>}  
                <span className={styles.timeValue}>{rankThreeData?.time_taken}s</span>
              </div>}
            </div>
          </div>
        </div>
      </div>

      {/* Replace the current user section with the new component */}
      <CurrentUserCard
        currentUserData={currentUserData}
        isMemoryMatchList={isHideScore}
      />

      {/* Bottom Section - Other Users */}
      <div className={styles.otherUsersSection}>
        {leaderBoardData.map((player, index) => (
          <div key={`${activeLeaderboardName}:${player.id ?? player.msisdn ?? "row"}:${index}`} className={styles.userRow} style={{ backgroundColor: (player.msisdn === currentUserMsisdn) ? '#c3aeff' : 'transparent' }}>
            <div className={styles.rank}>{player.User_Rank}</div>
            <img
              src={
                player.avatar_img
                  ? `${baseUrl}/media/${player.avatar_img}`
                  : require(`../../../assets/avatar/avatar${player.avatar_id || 1}.png`)
              }
              alt="Avatar"
              className={styles.userAvatar}
              onError={handleImageError}
            />
            <div className={styles.userInfo}>
              <div className={styles.userMsisdn}>
                {player.msisdn ? `0${(player.msisdn).toString().slice(0, 3)}****${(player.msisdn).toString().slice(-3)}` : ''}
              </div>
              <div className={styles.timeAndScore} style={{justifyContent: isHideScore ? 'flex-end' : 'space-around'}}>
                <span>{player.time_taken}s</span>
                {!isHideScore && <span>{player.score}</span>}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
    </>
  );
}
