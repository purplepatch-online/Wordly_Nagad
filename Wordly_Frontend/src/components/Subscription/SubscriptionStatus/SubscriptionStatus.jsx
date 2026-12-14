import React, { useContext } from 'react';
import styles from './SubscriptionStatus.module.css';
import { fetchSubscriptionUrl } from '../../../services';
import { dataContext } from '../../../App';

const SubscriptionBox = ({ plan, handleSubscriptionClick }) => (
  <div className={styles.subscriptionBox}>
    <div className={styles.header}>
      <span className={styles.type} style={{ background: plan.background }}>{plan.type}</span>
      {plan.isSubscribed && <span className={styles.badge}>সাবস্ক্রাইবড</span>}
    </div>
    <div className={styles.price}>
      <span className={styles.amount}>{plan.amount}</span>
      <span className={styles.duration}>{plan.duration}</span>
    </div>
    <div className={styles.features}>
      {plan.features.map((feature, index) => (
        <div key={index} className={styles.feature}>{feature}</div>
      ))}
    </div>
    {!plan.isSubscribed && (
      <button className={styles.subscribeButton} onClick={() => handleSubscriptionClick(plan.serviceType)}>
        সাবস্ক্রাইব করুন
      </button>
    )}
  </div>
);

const SubscriptionStatus = () => {
  const { token,playerData,setShowLoadingModal } = useContext(dataContext);


  const subscriptionPlans = [
    {
      type: 'WORDLY সাবস্ক্রিপশন',
      background: '#12793C',
      isSubscribed: playerData?.isSubscribe,
      amount: '৳৩০',
      duration: '৭ দিনের জন্য',
      features: ['প্রতিদিন ২ রাউন্ড WORDLY.'],
      serviceType: 'Wordly'
    },
    {
      type: 'MEMORY MATCH সাবস্ক্রিপশন',
      background: '#ff6646',
      isSubscribed: playerData?.isSubscribeMemoryMatch,
      amount: '৳৩০',
      duration: '৭ দিনের জন্য',
      features: ['আনলিমিটেড MEMORY MATCH রাউন্ড'],
      serviceType: 'MemoryMatch'
    },
    {
      type: 'SPELLING BEE সাবস্ক্রিপশন',
      background: '#8700d9',
      isSubscribed: playerData?.isSubscribeSpellingBee,
      amount: '৳৪০',
      duration: '৭ দিনের জন্য',
      features: ['প্রতিদিন ২ রাউন্ড WORDLY.'],
      serviceType: 'SpellingBee'
    },
    {
      type: 'Sudoku Starter সাবস্ক্রিপশন',
      background: '#03a18cff',
      isSubscribed: playerData?.isSubscribeSudokuEasy,
      amount: '৳২০',
      duration: '৭ দিনের জন্য',
      features: ['আনলিমিটেড SUDOKU STARTER রাউন্ড'],
      serviceType: 'SudokuEasy'
    },
    {
      type: 'Sudoku Advanced সাবস্ক্রিপশন',
      background: '#3492fdff',
      isSubscribed: playerData?.isSubscribeSudokuMedium,
      amount: '৳২৫',
      duration: '৭ দিনের জন্য',
      features: ['আনলিমিটেড SUDOKU ADVANCED রাউন্ড'],
      serviceType: 'SudokuMedium'
    },
    {
      type: 'Sudoku Champion সাবস্ক্রিপশন',
      background: '#c031ddff',
      isSubscribed: playerData?.isSubscribeSudokuHard,
      amount: '৳৩০',
      duration: '৭ দিনের জন্য',
      features: ['আনলিমিটেড SUDOKU CHAMPION রাউন্ড'],
      serviceType: 'SudokuHard'
    },
    {
      type: 'Sudoku Pro সাবস্ক্রিপশন',
      background: '#6e0583ff',
      isSubscribed: playerData?.isSubscribeSudokuExpert,
      amount: '৳৩৫',
      duration: '৭ দিনের জন্য',
      features: ['আনলিমিটেড SUDOKU PRO রাউন্ড'],
      serviceType: 'SudokuExpert'
    },
  ];

  function handleSubscriptionClick(service_type){
    setShowLoadingModal(true)
    fetchSubscriptionUrl(token,service_type)
    .then((res)=>{
      if(res?.redirectURL){
        window.location.replace(`${res?.redirectURL}`);
      }else{
        console.error('Something went wrong. Redirect URL not found',res);
        setShowLoadingModal(false)
      }
    }).catch(() => setShowLoadingModal(false))
  }
  return (
    <div className={styles.subscriptionContainer}>
      <h2 className={styles.title}>সাবস্ক্রিপশন</h2>
      
      {subscriptionPlans.map((plan, index) => (
        <SubscriptionBox key={index} plan={plan} handleSubscriptionClick={handleSubscriptionClick} />
      ))}

    </div>
  );
};

export default SubscriptionStatus;
