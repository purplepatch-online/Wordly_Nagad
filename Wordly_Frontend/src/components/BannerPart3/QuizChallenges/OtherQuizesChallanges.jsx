import React, { useEffect, useState, Suspense } from 'react';
import styles from './OtherQuiz.module.css';
import activityLogSubmission from '../../../helper/activitylog';
import { carouselBanners } from '../../../assets/fakeData/carouselBanner';

const OtherQuizesRealSwiper = React.lazy(() => import('./OtherQuizesRealSwiper'));

const OtherQuizesChallanges = ({ donotShowSwiper }) => {
  const [loadSwiper, setLoadSwiper] = useState(false);

  useEffect(() => {
    let triggered = false;
    let timer;
    const triggerLoad = () => {
      if (!triggered) {
        triggered = true;
        setLoadSwiper(true);
        ['scroll', 'touchstart', 'mousemove', 'keydown', 'click'].forEach(e =>
          window.removeEventListener(e, triggerLoad)
        );
      }
    };

    ['scroll', 'touchstart', 'mousemove', 'keydown', 'click'].forEach(e =>
      window.addEventListener(e, triggerLoad, { passive: true, once: true })
    );

    timer = setTimeout(triggerLoad, 3000);

    return () => {
      clearTimeout(timer);
      ['scroll', 'touchstart', 'mousemove', 'keydown', 'click'].forEach(e =>
        window.removeEventListener(e, triggerLoad)
      );
    };
  }, []);

  // An <a> rather than a div+window.open: these navigate to third-party sites,
  // so a link is both the correct semantic and keyboard-operable for free.
  // Keep this markup in sync with OtherQuizesRealSwiper.jsx, which repeats it.
  const renderSingleCard = (event, eager = false) => (
    <a
      key={event.id}
      href={event.landing_url}
      target="_blank"
      rel="noopener noreferrer"
      className={styles.quizCard}
      onClick={() => activityLogSubmission(`wordly-carousel-clicked-${event.id}`)}
    >
      <img
        src={event.image_src}
        alt=""
        className={styles.bannerImage}
        loading={eager ? "eager" : "lazy"}
        fetchpriority={eager ? "high" : "auto"}
      />
      <span className="sr-only">{event.card_name} — নতুন ট্যাবে খুলবে</span>
    </a>
  );

  return (
    <div className={donotShowSwiper ? styles.quizChallengesCategory : styles.quizChallenges}>
      <div className={styles.header} style={{ padding: donotShowSwiper ? '0px 0px' : '0px 16px', marginBottom: donotShowSwiper ? '0px' : '16px' }}>
        <h2 className={styles.title}>অন্যান্য সার্ভিস সমূহ</h2>
      </div>

      {!donotShowSwiper && carouselBanners?.length > 0 && (
        <>
          {(!loadSwiper || carouselBanners.length === 1) && (
            <div style={{ padding: '0 16px', marginBottom: carouselBanners.length > 1 ? '16px' : '0', width: '86%' }}>
              {renderSingleCard(carouselBanners[0], true)}
            </div>
          )}
          {carouselBanners?.length > 1 && loadSwiper && (
            <Suspense fallback={
              <div style={{ padding: '0 16px', marginBottom: '16px', width: '86%' }}>
                {renderSingleCard(carouselBanners[0], true)}
              </div>
            }>
              <OtherQuizesRealSwiper carouselBanners={carouselBanners} activityLogSubmission={activityLogSubmission} />
            </Suspense>
          )}
        </>
      )}

      {(donotShowSwiper === true) && (
        <div style={{ padding: '0 16px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {carouselBanners?.map((event) => renderSingleCard(event))}
        </div>
      )}
    </div>
  );
};

export default OtherQuizesChallanges;