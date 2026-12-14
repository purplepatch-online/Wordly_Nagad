import React from 'react';
import { Swiper, SwiperSlide } from 'swiper/react';
import { Pagination, Autoplay } from 'swiper/modules';
import 'swiper/css';
import 'swiper/css/pagination';
import 'swiper/css/autoplay';
import styles from './OtherQuiz.module.css';

const OtherQuizesRealSwiper = ({ carouselBanners, activityLogSubmission }) => {
  return (
    <>
      <Swiper
        modules={[Pagination, Autoplay]}
        spaceBetween={20}
        slidesPerView={1.2}
        speed={2000}
        loop={carouselBanners?.length > 1}
        // autoplay={carouselBanners?.length > 1 ? {
        //   delay: 1000,
        //   disableOnInteraction: false,
        // } : false}
        autoplay={false}
        pagination={{
          clickable: true,
          el: `.${styles.pagination}`,
        }}
        breakpoints={{
          320: {
            slidesPerView: 1.2,
            spaceBetween: 16,
          }
        }}
      >
        {carouselBanners?.map((event, index) => (
          <SwiperSlide key={event.id}>
            {/* Mirrors renderSingleCard in OtherQuizesChallanges.jsx — change both */}
            <a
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
                loading={index === 0 ? "eager" : "lazy"}
                fetchpriority={index === 0 ? "high" : "auto"}
              />
              <span className="sr-only">{event.card_name} — নতুন ট্যাবে খুলবে</span>
            </a>
          </SwiperSlide>
        ))}
      </Swiper>
      <div className={styles.pagination} />
    </>
  );
};

export default OtherQuizesRealSwiper;
