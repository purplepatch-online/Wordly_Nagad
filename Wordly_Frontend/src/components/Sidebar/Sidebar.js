import React, { useContext, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import './Sidebar.css'
import { motion } from "framer-motion"
import axios from "axios"
import { MdArrowForward, MdOutlinePrivacyTip } from "react-icons/md"
import { FaArrowLeft } from "react-icons/fa6"

// Import contexts and helpers
import { baseUrl, dataContext } from '../../App'
import handleImageError from '../../helper/defaultImage'

// Import assets
import sidebarClose from '../../assets/img/v2/x.png'
import {
  home, homeSelected,
  profile, profileSelected,
  rewards, rewardsSelected,
  referral, referralSelected,
  subscription, subscriptionSelected,
  help, helpSelected,
  tc, tcSelected,
  otherService, otherServiceSelected
} from './assets'

const menuItems = [
  { id: 'home', label: 'হোম', icon: home, selectedIcon: homeSelected, requiresAuth: false },
  { id: 'profile', label: 'প্রোফাইল', icon: profile, selectedIcon: profileSelected, requiresAuth: true },
  { id: 'rewards', label: 'প্রাইজ', icon: rewards, selectedIcon: rewardsSelected, requiresAuth: false },
  { id: 'referral', label: 'রেফার', icon: referral, selectedIcon: referralSelected, requiresAuth: false },
  { id: 'subscription', label: 'সাবস্ক্রিপশন', icon: subscription, selectedIcon: subscriptionSelected, requiresAuth: false },
  { id: 'help', label: 'হেল্প', icon: help, selectedIcon: helpSelected, requiresAuth: false },
  { id: 'tc', label: 'শর্তাবলী', icon: tc, selectedIcon: tcSelected, requiresAuth: false },
  { id: 'category', label: 'অন্যান্য সার্ভিস', icon: otherService, selectedIcon: otherServiceSelected, requiresAuth: false },
  { id: 'privacy', label: 'প্রাইভেসি পলিসি', iconComponent: MdOutlinePrivacyTip, path: '/privacy-policy/', requiresAuth: false },
]

const MenuItem = ({ item, isActive, onClick }) => {
  const IconComponent = item.iconComponent
  return (
    <button
      type="button"
      className="singleMenu"
      onClick={onClick}
      aria-current={isActive ? 'page' : undefined}
      style={isActive ? { color: '#5B1674' } : {}}
    >
      {IconComponent ? (
        <IconComponent style={{ width: '20px', height: '20px' }} aria-hidden="true" />
      ) : (
        <img
          src={isActive ? item.selectedIcon : item.icon}
          style={{ width: '20px', height: '20px' }}
          alt=""
        />
      )}
      &nbsp; {item.label}
    </button>
  )
}

// Focusable descendants of the drawer, in DOM order
const FOCUSABLE_SELECTOR =
  'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

const Sidebar = ({ props }) => {
  const navigate = useNavigate()
  const { token, setToken, playerData, setPlayerData } = useContext(dataContext)
  const { 
    showSidebar, 
    setShowSidebar, 
    showLoginModal, 
    setShowLoginModal, 
    activeBottom, 
    setActiveBottom
  } = props

  const sidebarRef     = useRef(null)
  const closeBtnRef    = useRef(null)
  const lastFocusedRef = useRef(null)

  // Focus management while the drawer is open: move focus in, trap Tab
  // inside it, close on Escape, and return focus to whatever opened it.
  useEffect(() => {
    if (!showSidebar) return

    lastFocusedRef.current = document.activeElement
    closeBtnRef.current?.focus()

    const handleKeyDown = (e) => {
      if (e.key === 'Escape') {
        e.preventDefault()
        setShowSidebar(false)
        return
      }

      if (e.key !== 'Tab') return

      const focusable = sidebarRef.current
        ? Array.from(sidebarRef.current.querySelectorAll(FOCUSABLE_SELECTOR))
        : []
      if (focusable.length === 0) return

      const first = focusable[0]
      const last  = focusable[focusable.length - 1]

      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault()
        last.focus()
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault()
        first.focus()
      } else if (!sidebarRef.current?.contains(document.activeElement)) {
        // focus escaped the drawer (e.g. it started on the page body)
        e.preventDefault()
        first.focus()
      }
    }

    document.addEventListener('keydown', handleKeyDown)
    return () => {
      document.removeEventListener('keydown', handleKeyDown)
      lastFocusedRef.current?.focus?.()
    }
  }, [showSidebar, setShowSidebar])

  const handleLogout = async () => {
    const lastToken = token
    
    // Clear user data
    setToken(null)
    setPlayerData({})
    localStorage.setItem('AuthToken', '')
    localStorage.setItem("user_msisdn", "")
    
    // Update UI state
    setShowSidebar(false)
    setActiveBottom("home")

    // Make logout API call
    try {
      await axios.post(
        `${baseUrl}/api/logout/`,
        { empty: '' },
        { headers: { Authorization: `Token ${lastToken}` } }
      )
    } catch (error) {
      console.error('Logout error:', error)
    }
  }

  const handleMenuClick = (menuItem) => {
    if (menuItem.requiresAuth && !playerData?.id) {
      setShowLoginModal(true)
    } else if (menuItem.path) {
      navigate(menuItem.path)
      setActiveBottom(menuItem.id)
    } else {
      setActiveBottom(menuItem.id)
    }
    setShowSidebar(false)
  }

  const getAvatarSrc = () => {
    if (playerData?.avatar_img) {
      return `${baseUrl}${playerData.avatar_img}`
    }
    return require(`../../assets/avatar/avatar${playerData?.avatar_id || 1}.png`)
  }

  return (
    <>
      <motion.div
        id="app-sidebar"
        ref={sidebarRef}
        className="ppm_side_bar"
        role="dialog"
        aria-modal="true"
        aria-label="মেনু"
        aria-hidden={!showSidebar}
        animate={showSidebar
          ? { x: '100%', opacity: 1, visibility: 'visible' }
          : { x: '0%', opacity: 0, transitionEnd: { visibility: 'hidden' } }}
        transition={{ duration: 0.3 }}
      >
        <button
          type="button"
          ref={closeBtnRef}
          className="sidebarCloseBtn"
          onClick={() => setShowSidebar(false)}
          aria-label="সাইডবার বন্ধ করুন"
        >
          <img src={sidebarClose} className="sidebarClose" alt="" />
        </button>

        <div className="headerPart">
          {playerData?.id ? (
            <>
              <img 
                src={getAvatarSrc()} 
                onError={handleImageError} 
                className="sidebarAvatar" 
                alt="User avatar" 
              />
              <div className="detailBox">
                <div className="detailName">
                  {playerData?.name || `Player-${playerData?.id || ''}`}
                </div>
                <div className="detailMobile">
                  {playerData?.id ? `0${(playerData.msisdn).toString().slice(-10)}` : "-"}
                </div>
              </div>
            </>
          ) : (
            <button
              type="button"
              className="loginBtn"
              onClick={() => {
                setShowLoginModal(true)
                setShowSidebar(false)
              }}
            >
              লগইন করুন <MdArrowForward aria-hidden="true" />
            </button>
          )}
        </div>

        <nav className="menuPart" aria-label="সাইডবার মেনু">
          {menuItems.map(item => (
            <MenuItem
              key={item.id}
              item={item}
              isActive={activeBottom === item.id}
              onClick={() => handleMenuClick(item)}
            />
          ))}
        </nav>

        {playerData?.id && (
          <div className="sideBarLogout">
            <button type="button" className="logoutBtn" onClick={handleLogout}>
              <FaArrowLeft aria-hidden="true" /> &nbsp; লগ আউট
            </button>
          </div>
        )}
      </motion.div>

      {showSidebar && (
        <div
          className="ppm_close_bar"
          onClick={() => setShowSidebar(false)}
          aria-hidden="true"
        />
      )}
    </>
  )
}

export default Sidebar