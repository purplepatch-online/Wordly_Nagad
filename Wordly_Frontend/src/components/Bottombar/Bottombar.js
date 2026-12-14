import React, { useContext } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import styles from './Bottombar.module.css';
import { dataContext } from '../../App';
import { activityLogSubmission } from '../../helper';

import homeImg       from './assets/home.png';
import leaderImg     from './assets/leaderboard.png';
import profileImg    from './assets/profile.png';
import winnerImg     from './assets/winner.png';
import tournamentsImg from './assets/tournaments.png';

const NAV_ITEMS = [
  { id: 'home',        label: 'হোম',       icon: homeImg },
  { id: 'tournaments', label: 'টুর্নামেন্টস', icon: tournamentsImg },
  { id: 'leader',      label: 'স্কোরবোর্ড', icon: leaderImg },
  { id: 'winner',      label: 'উইনারস',    icon: winnerImg },
  { id: 'profile',     label: 'প্রোফাইল',  icon: profileImg, requiresAuth: true },
];

const NavItem = ({ item, isActive, onClick }) => (
  <button
    type="button"
    className={`${styles.nav_item} ${isActive ? styles.active : ''}`}
    onClick={onClick}
    aria-current={isActive ? 'page' : undefined}
  >
    {/* alt="" — the visible label below already names the button */}
    <img src={item.icon} alt="" />
    {item.label && <span style={{ marginTop: '2px' }}>{item.label}</span>}
  </button>
);

const Bottombar = ({ activeBottom, setActiveBottom, setShowLoginModal, setShowShobDekho, setShowQuizSelectModal }) => {
  const { playerData } = useContext(dataContext);
  const navigate  = useNavigate();
  const location  = useLocation();

  const handleNavClick = (item) => {
    if (item.id === 'tournaments') {
      setShowQuizSelectModal(true);
      return;
    }
    if (item.requiresAuth && !playerData?.id) {
      setShowLoginModal(true);
      return;
    }
    setActiveBottom(item.id);
    // Navigate to home route if currently on a game detail page
    if (location.pathname !== '/') {
      navigate('/');
    }
  };

  return (
    <nav className={styles.ppm_bottom_bar} aria-label="প্রধান নেভিগেশন">
      <div className={styles.bottom_nav}>
        {NAV_ITEMS.map((item) => (
          <NavItem
            key={item.id}
            item={item}
            isActive={activeBottom === item.id}
            onClick={() => handleNavClick(item)}
          />
        ))}
      </div>
    </nav>
  );
};

export default Bottombar;
