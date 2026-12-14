import React from 'react'
import styles from './Navbar.module.css';
import menuImg from './assets/hambard.png'
import logoImg from './assets/logo.png'
import bellImg from './assets/BellSimple.svg'
const Navbar = ({ showSidebar, setShowSidebar }) => {

  return (<>
    <header className={styles.ppm_navbar}>
      <button
        type="button"
        className={styles.toggleBtnWrap}
        onClick={() => { setShowSidebar(true) }}
        aria-label="মেনু খুলুন"
        aria-expanded={!!showSidebar}
        aria-controls="app-sidebar"
      >
        <img src={menuImg} className={styles.toggleBtn} alt="" srcSet="" />
      </button>
      <img src={logoImg} className={styles.ppm_logo} alt="Wordly Games" srcSet="" />
      <img src={bellImg} className={styles.bell} alt="" srcSet="" aria-hidden="true" style={{opacity: 0}} />
    </header>
  </>
  )
}

export default Navbar