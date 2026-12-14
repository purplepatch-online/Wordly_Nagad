import React, { useContext, useEffect } from 'react'
import Modal from 'react-bootstrap/Modal';
import './RewardsModal.module.css'
import Accordion from 'react-bootstrap/Accordion';
import { dataContext } from '../../../App';
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
import { pushCleverTapEvent } from '../../../helper/clevertapFunction';
import styles from './RewardsModal.module.css'
import './RewardsModal.css'

const RewardsModal = ({ showRewardsModal, setShowRewardsModal }) => {
  const { playerData } = useContext(dataContext);

  function hideModalOperation() {
    setShowRewardsModal(false)
  }

  useEffect(() => {
    let msisdn = null;
    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("rewards", msisdn);
    analyticEvent('rewards', 'rewards-view')
    pushCleverTapEvent('CheckIn-Prize');
  }, [])

  return (
    <>
      <div className={styles.rewardsModal}>
        <div className={styles.rewardsModalHeader}>
          <img src={require('./rewards.png')} className={styles.rewardsModalIcon} alt="medal" />
          <span className={styles.rewardsModalTitle}>প্রাইজের তালিকা</span>
        </div>
        <div style={{ textAlign: 'justify' }}>
          <b>বিশেষ দ্রষ্টব্য:</b> একটি নির্দিষ্ট Nagad নম্বর দিয়েই Wordly -এর ৪ টি দারুন সেগমেন্টে সাবস্ক্রিপশন করতে পারবেন &nbsp;
          <b>Wordly | Spelling Bee | Memory Match | Sudoku </b> <br /> তবে মনে রাখবেন, ওই Nagad নম্বরের সাবস্ক্রিপশনগুলো থেকে প্রতি সেগমেন্টে শুধু একটি নম্বরই উইনার।
          <br />
          <ul>
            <li>প্রতিটি তারিখের স্কোর ও সময় অনুযায়ী আলাদাভাবে দৈনিক বিজয়ী নির্ধারণ ও যাচাই করে পুরস্কার দেওয়া হবে।</li>
          </ul>
        </div>
        <Accordion className={styles.accordion}>
          <Accordion.Item eventKey="0" className={styles.accordionItem}>
            <Accordion.Header className={styles.accordionButton}>Memory Match পুরস্কার</Accordion.Header>
            <Accordion.Body className={styles.accordionBody}>
              <ul>
                <li>Starter Zone (Easy): প্রতিদিন Top 10 – ১০ টাকা করে নগদ ক্যাশ ইন প্রাইজ।</li>
                <li>Pro Arena (Medium): প্রতিদিন Top 10 – ১৫ টাকা করে নগদ ক্যাশ ইন প্রাইজ।</li>
                <li>Master Challenge (Hard): প্রতিদিন Top 10 – ২০ টাকা করে নগদ ক্যাশ ইন প্রাইজ।</li>
              </ul>
              <b>***প্রতি সপ্তাহের ডেইলি প্রাইজ প্রতি সপ্তাহের সোমবার দেয়া হয়ে থাকে।</b>
            </Accordion.Body>
          </Accordion.Item>

          <Accordion.Item eventKey="1" className={styles.accordionItem}>
            <Accordion.Header className={styles.accordionButton}>Wordly পুরস্কার</Accordion.Header>
            <Accordion.Body className={styles.accordionBody}>
              <ul>
                <li>দৈনিক পুরস্কার- Top 40 – জনপ্রতি ১০ টাকা ক্যাশ ইন প্রাইজ।</li>
              </ul>
              <b>***প্রতি সপ্তাহের ডেইলি প্রাইজ প্রতি সপ্তাহের সোমবার দেয়া হয়ে থাকে।</b>
            </Accordion.Body>
          </Accordion.Item>

          <Accordion.Item eventKey="2" className={styles.accordionItem}>
            <Accordion.Header className={styles.accordionButton}>Spelling Bee পুরস্কার</Accordion.Header>
            <Accordion.Body className={styles.accordionBody}>
              <ul>
                <li>দৈনিক পুরস্কার- Top 30 – জনপ্রতি ১০ টাকা ক্যাশ ইন প্রাইজ।</li>
              </ul>
              <b>***প্রতি সপ্তাহের ডেইলি প্রাইজ প্রতি সপ্তাহের সোমবার দেয়া হয়ে থাকে।</b>
            </Accordion.Body>
          </Accordion.Item>


          <Accordion.Item eventKey="3" className={styles.accordionItem}>
            <Accordion.Header className={styles.accordionButton}>Sudoku পুরস্কার</Accordion.Header>
            <Accordion.Body className={styles.accordionBody}>
              
              <b>ডেইলি নগদ ক্যাশ ইন প্রাইজ :</b><br />
              <ul>
                <li>স্টার্টার লেভেল- এর শীর্ষ ২০ জন পাবেন ১০ টাকা করে ক্যাশ ইন প্রাইজ।</li>
              </ul>
              <ul>
                <li><b>এডভান্সড লেভেল এর-</b></li>
                <li className={styles.noIcon}>১ম - ২য় পুরস্কার: ১৫ টাকা ক্যাশ</li>
                <li className={styles.noIcon}>৩য় - ৫ম পুরস্কার: ১২ টাকা ক্যাশ</li>
                <li className={styles.noIcon}>৬ষ্ঠ - ২০তম পুরস্কার: ১০ টাকা ক্যাশ</li>
              </ul>
              <ul>
                <li><b>চ্যাম্পিয়ন লেভেল এর-</b></li>
                <li className={styles.noIcon}>১ম - ৫ম পুরস্কার: ১৫ টাকা ক্যাশ</li>
                <li className={styles.noIcon}>৬ষ্ঠ - ২০তম পুরস্কার: ১০ টাকা ক্যাশ</li>
              </ul>
              <ul>
                <li><b>প্রো লেভেল এর-</b></li>
                <li className={styles.noIcon}>১ম–৩য় পুরস্কার: ২০ টাকা ক্যাশ</li>
                <li className={styles.noIcon}>৪র্থ–৫ম পুরস্কার: ১৫ টাকা ক্যাশ</li>
                <li className={styles.noIcon}>৬ষ্ঠ - ২০তম পুরস্কারঃ ১০ টাকা ক্যাশ</li>
              </ul>
              <b>***প্রতি সপ্তাহের সোমবার প্রাইজ দেয়া হয়ে থাকে।</b>
            </Accordion.Body>
          </Accordion.Item>


          <Accordion.Item eventKey="4" className={styles.accordionItem}>
            <Accordion.Header className={styles.accordionButton}>৩০ টাকা ক্যাশ ব্যাক প্রাইজ রেফার কোড শেয়ারে!</Accordion.Header>
            <Accordion.Body className={styles.accordionBody}>
              আপনার রেফার কোড দিয়ে-
              <br />
              👉 বন্ধু নতুন সাবস্ক্রিপশন করলে → ১০ টাকা
              <br />
              👉 বন্ধু প্রথম রিনিউয়ালে → ১০ টাকা
              <br />
              👉 পরের সপ্তাহে আবার রিনিউয়ালে → ১০ টাকা
              <br />
              <br />
              মোট ৩০ টাকা ক্যাশ ব্যাক প্রাইজ রেফারাল এ।
              <br />
              <br />
              * যিনি আপনার রেফার কোড ব্যবহার করে সাবস্ক্রিপশন করবেন, তিনিও পাবেন ১০ টাকা ক্যাশ ইন।
            </Accordion.Body>
          </Accordion.Item>
        </Accordion>
      </div>
    </>
  )
}

export default RewardsModal