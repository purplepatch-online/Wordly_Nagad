import React from 'react'
import styles from './PromotionalBanner.module.css'

// `label` is the accessible name for the banner — the caller knows where the
// click leads, so it supplies the wording. The image is alt="" because the
// button already carries the name; both would announce it twice.
const PromotionalBanner = ({ bannerSrc, handleClick, label }) => {
  return (
    <div className={styles.promotionalBanner}>
      <button
        type="button"
        className={styles.bannerButton}
        onClick={handleClick}
        aria-label={label}
      >
        <img src={bannerSrc} alt="" />
      </button>
    </div>
  )
}

export default PromotionalBanner
