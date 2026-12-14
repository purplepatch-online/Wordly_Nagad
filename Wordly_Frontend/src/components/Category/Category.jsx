import React from 'react'
import styles from './Category.module.css'
import { carouselBanners } from '../../assets/fakeData/carouselBanner';
const Category = () => {
  return (
    <div className={styles.category}>
      <div className={styles.categoryTitle}>অন্যান্য সার্ভিস</div>
      <div className={styles.cardGrid}>
        {carouselBanners.map((banner) => (
          <div key={banner.id} className={styles.card}>
            <a href={banner.landing_url} target="_blank" rel="noopener noreferrer">
              <img src={banner.image_src} alt={banner.card_name} className={styles.cardImage} />
              <p className={styles.cardTitle}>{banner.card_name}</p>
            </a>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Category