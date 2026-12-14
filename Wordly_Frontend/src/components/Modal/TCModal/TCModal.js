import React, { useContext, useEffect } from 'react'
import Modal from 'react-bootstrap/Modal';
import Accordion from 'react-bootstrap/Accordion';
import './TCModal.css'
import styles from './TCModal.module.css'
import { dataContext } from '../../../App';
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
import { pushCleverTapEvent } from '../../../helper/clevertapFunction';
import { FaPhone, FaFacebook, FaGlobe } from 'react-icons/fa';

const TCModal = ({ showTCModal, setShowTCModal, setShowRefundModal }) => {
  const { token, setToken, playerData, setPlayerData } = useContext(dataContext);

  function hideModalOperation() {
    setShowTCModal(false)
  }

  useEffect(() => {
    let msisdn = null;
    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("termsConditions", msisdn);
    analyticEvent('termsConditions', 'termsConditions-view')
    pushCleverTapEvent('CheckIn-TC');
  }, [])

  return (
    <>
      <div className={styles.tcModal}>
        <div className={styles.tcModalHeader}>
          <div className="headerTitle" style={{ marginBottom: '8px' }}>
            <img src={require('./tc.png')} className={styles.tcModalIcon} alt="terms" />
            <span className={styles.tcModalTitle}>নিয়ম ও শর্তাবলী</span>
          </div>
          <p className={styles.tcModalDescription}>
            Wordly তে আপনাকে স্বাগতম! WORDLY একটি সামাজিক গেমিং প্লাটফর্ম । Wordly তে বাংলা ও ইংরেজি শব্দ মেলানোর মজার গেম খেলে নিজের শব্দ দক্ষতা যাচাই করুন আর দৈনিক আকর্ষণীয় পুরষ্কার জিতে নিন ।
          </p>
          <p className={styles.tcModalDescription}>
            খেলা শুরু করার আগে, অনুগ্রহ করে আপনি নিচের নিয়ম ও শর্তাবলী মনোযোগ সহকারে পড়ুন এবং বুঝুন । এই গেম খেলায় অংশগ্রহণ করে, আপনি নিম্নলিখিত শর্তাবলী মেনে চলতে সম্মত হোন ।
          </p>
        </div>

        <div className={styles.tcModalContent}>
          <Accordion className={styles.accordion}>
            <Accordion.Item eventKey="0" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>খেলার যোগ্যতা</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                Wordly গেমটি সকল বয়সের এবং জাতীয়তার বাক্তিদের জন্য উন্মুক্ত । কিন্তু, যে কোনো ধরনের প্রতারণা, বাহ্যিক সাহায্যের ব্যবহার, বা Wordly প্ল্যাটফর্মের সাথে হেরফের করার প্রচেষ্টা অবিলম্বে অযোগ্যতার কারণ হবে। অযোগ্য অংশগ্রহণকারীরা কোনো পুরস্কার বা পুরস্কারের জন্য যোগ্য হবে না। আয়োজক সত্তার কর্মচারী এবং পরিবারের সদস্যরা অংশগ্রহণের যোগ্য নন।
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="1" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>লিংক</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <a href="https://wordly.quizard.live" target="_blank" rel="noopener noreferrer">https://wordly.quizard.live</a>
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="2" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>কীভাবে যোগদান করবেন</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                নগদ পেমেন্ট এর মাধ্যমে সাবস্ক্রিপশন করতে পারবেন Wordly তে সবগুলো সেগমেন্ট এ-
                <ul>
                  <li>Memory Match – সাপ্তাহিক ৳৩০</li>
                  <li>Wordly – সাপ্তাহিক ৳৩০</li>
                  <li>Spelling Bee – সাপ্তাহিক ৳৪০</li>
                </ul>
                Sudoku – Difficulty অনুযায়ী সাপ্তাহিক সাবস্ক্রিপশন চার্জ
                <ul>
                  <li>স্টার্টার (Starter): ৳২০ / সপ্তাহ</li>
                  <li>অ্যাডভান্সড (Advanced): ৳২৫ / সপ্তাহ</li>
                  <li>চ্যাম্পিয়ন (Champion): ৳৩০ / সপ্তাহ</li>
                  <li>প্রো (Pro): ৳৩৫ / সপ্তাহ</li>
                </ul>
                ***একটি নগদ নম্বরের বিপরীতে একাধিক সেগমেন্ট এ সাবস্ক্রিপশন নেওয়া যাবে।
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="3" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>WORDLY খেলার নিয়ম</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <ul>
                  <li>বাংলা ও ইংরেজি সেগমেন্টে WORDLY তে শব্দ মিল খেলার সুযোগ থাকবে এবং দৈনিক সর্বোচ্চ ২ বার খেলা যাবে ।</li>
                  <li>এলোমেলো কিছু অক্ষর থাকবে, এদের সাজিয়ে একটি অর্থপূর্ণ শব্দ পাওয়া যাবে । কোনো অক্ষর তার সঠিক স্থানে থাকলে সবুজ রেখা দ্বারা সেটি অংশগ্রহণকারীর দৃষ্টিগোচর হবে ।</li>
                  <li>অংশগ্রহণকারীরা প্রতিটি সঠিক শব্দের জন্য ১ পয়েন্ট অর্জন করবে। প্রতি রাউন্ড এর সময় সীমা ১৮০ সেকেন্ড ।</li>
                  <li>প্রতি রাউন্ড এ অংশগ্রহণকারী গণ নির্দিষ্ট সময়ে যে কয়টি সঠিক শব্দ মিল করবে, সেটিই হবে তার ঐ রাউন্ড এর টোটাল স্কোর ।</li>
                  <li>দুটি রাউন্ড এর মধ্যে যে রাউন্ড এর স্কোর বেশি হবে, সেটিই ফাইনাল স্কোর হিসেবে গণনা করা হবে ।</li>
                  <li>Wordly তে উইনার হতে হলে মিনিমাম ৩০ স্কোর করতে হবে</li>
                </ul>
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="4" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>Spelling Bee খেলার নিয়ম</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <ul>
                  <li>স্পেলিং বি সেগমেন্টে ইংরেজিতে ৭ টি লেটার  দেয়া থাকবে। এখান থেকে শব্দ মিল করার সুযোগ থাকবে এবং দৈনিক সর্বোচ্চ ২ বার খেলা যাবে।</li>
                  <li>অংশগ্রহণকারীরা প্রতিটি সঠিক শব্দের জন্য ১ পয়েন্ট অর্জন করবে। প্রতি রাউন্ড এর সময় সীমা ১৮০ সেকেন্ড।</li>
                  <li>দুটি রাউন্ড এর মধ্যে যে রাউন্ড এর স্কোর বেশি হবে, সেটিই ফাইনাল স্কোর হিসেবে গণনা করা হবে ।</li>
                  <li>Spelling Bee তে উইনার হতে হলে মিনিমাম ৩০ স্কোর করতে হবে</li>
                </ul>
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="5" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>Memory Match খেলার নিয়ম</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <b>কার্ড সাজানো:</b><br />
                সমস্ত কার্ড (সাধারণত জোড়া সংখ্যক) খেলার মাঠে গ্রিড আকারে মুখ নিচে সাজানো হয়।<br />
                প্রতিটি কার্ডের সাথে একটি নির্দিষ্ট চিত্র বা চিহ্ন মেলে, যার জোড়া খেলায় বিদ্যমান।<br />
                <b>খেলোয়াড়ের পালা:</b><br />
                প্রতিবার খেলোয়াড় দুটি কার্ড উল্টবেন।<br />
                যদি উল্টানো দুই কার্ডের চিত্র বা চিহ্ন একই হয়, তাহলে সেগুলি মিল হয় এবং স্থায়ীভাবে উন্মুক্ত থাকবে।<br />
                যদি মিল না হয়, নির্দিষ্ট কিছু সময় (উদাঃ ২-৩ সেকেন্ড) পর কার্ডগুলি আবার মুখ নিচে ফিরিয়ে দেওয়া হবে।<br />
                <b>মনে রাখা কৌশল:</b><br />
                খেলার সময় পূর্বে উল্টানো কার্ডগুলির অবস্থান মনে রাখা অত্যন্ত জরুরি, যাতে পরবর্তীতে দ্রুত মিল খুঁজে পাওয়া যায়।<br />
                <b>সময় গণনা:</b><br />
                খেলার শুরু থেকে শেষ পর্যন্ত সময় মাপা হবে।<br />
                যিনি সব কার্ডের জোড়া মিলিয়ে খেলা সম্পূর্ণ করবেন, তার মোট সময় ধরে নেওয়া হবে।<br />
                বিজয়ী হবে সেই খেলোয়াড় যিনি সর্বনিম্ন সময়ে খেলা শেষ করেন।
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="6" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>Sudoku খেলার নিয়ম</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                Sudoku একটি জনপ্রিয় ধাঁধা খেলা যেখানে আপনাকে ৯x৯ গ্রিডের প্রতিটি সারি (row), কলাম (column) এবং ৩x৩ বক্সে ১ থেকে ৯ পর্যন্ত সংখ্যা বসাতে হবে, যাতে কোনো সংখ্যা একাধিকবার পুনরাবৃত্তি না হয়।
                <br />
                <br />
                <b>খেলার নিয়ম:</b>
                <ul>
                  <li>পুরো গ্রিডটি ৯টি সারি ও ৯টি কলামে বিভক্ত থাকে।</li>
                  <li>আরও ভাগ করা থাকে ৯টি ছোট ৩x৩ ঘরের বক্সে।</li>
                  <li>প্রতিটি সারি, কলাম এবং ৩x৩ বক্সে ১ থেকে ৯ পর্যন্ত সব সংখ্যা থাকবে – কিন্তু একটি মাত্র বার করে।</li>
                  <li>কিছু সংখ্যা আগে থেকেই গ্রিডে দেওয়া থাকবে, সেগুলো পরিবর্তন করা যাবে না।</li>
                  <li>আপনাকে বাকি ঘরগুলোতে সঠিক সংখ্যা বসিয়ে ধাঁধাটি সমাধান করতে হবে।</li>
                </ul>
                <b>কৌশল:</b>
                <ul>
                  <li>প্রতিটি সংখ্যা কোথায় বসানো যায়, তা বুঝতে পর্যবেক্ষণ ও যুক্তি ব্যবহার করুন।</li>
                  <li>সহজ থেকে শুরু করে ধীরে ধীরে জটিল ধাঁধার সমাধান করুন।</li>
                </ul>
                <b>আপনার লক্ষ্য:</b>
                <ul>
                  <li>সময়মতো Sudoku সমাধান করে সর্বোচ্চ স্কোর অর্জন করুন! প্রতিদিন খেলুন, লিডারবোর্ডে শীর্ষে উঠুন এবং পুরস্কার জিতুন।</li>
                </ul>
                <b>টাইব্রেক নিয়ম:</b>
                <ul>
                  <li>সময় সমান হলে আগে সাবমিট করা খেলোয়াড়কে অগ্রাধিকার দেওয়া হবে।</li>
                </ul>
                <b>ভুল সংখ্যা সাবমিশন এর প্রভাব:</b>
                <ul>
                  <li>প্রতিটি ভুল সংখ্যা সাবমিশনের জন্য মোট সময়ের সাথে  ১০ সেকেন্ড করে যোগ হতে থাকবে।</li>
                </ul>
                ***Sudoku আপনি দিনে আনলিমিটেড বার খেলতে পারবেন। প্রতিদিনের জন্য আপনার সবচেয়ে কম সময়ে সাবমিট করা পাজলটাই লিডারবোর্ডে গণনা করা হবে।
              </Accordion.Body>
            </Accordion.Item>
            
            <Accordion.Item eventKey="13" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>Sudoku লেভেল আপগ্রেড পদ্ধতি</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <b>প্রশ্ন ১: Starter থেকে Advanced লেভেলে কীভাবে উঠব?</b><br />
                উত্তর: ৬টি Starter পাজল সম্পূর্ণ করলে অথবা টানা ২ দিন টপ ৩০-এর মধ্যে থাকলে pop-up দেখাবে।<br />
                আপগ্রেড ফি ২৫ টাকা।<br /><br />
                
                <b>প্রশ্ন ২: Advanced থেকে Champion লেভেলে যাওয়ার শর্ত কী?</b><br />
                উত্তর: ৫টি Advanced পাজল + টানা ২ দিন টপ ৩০-এর মধ্যে থাকতে হবে। আপগ্রেড ফি ৩০ টাকা।<br /><br />
                
                <b>প্রশ্ন ৩: Champion থেকে Pro লেভেলে যেতে কী করতে হবে?</b><br />
                উত্তর: সপ্তাহে ৪ দিন সক্রিয় অথবা একবার টপ ২০-এ থাকতে হবে। আপগ্রেড ফি ৩৫ টাকা।<br /><br />
                
                <b>প্রশ্ন ৪: লেভেল আপগ্রেডে কী কী ব্যাজ পাওয়া যায়?</b><br />
                <div className={styles.tableContainer}>
                  <table className={styles.rewardsTable}>
                    <thead>
                      <tr>
                        <th>লেভেল</th>
                        <th>ব্যাজ</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        <td>Starter</td>
                        <td>Rising Star ⭐</td>
                      </tr>
                      <tr>
                        <td>Advanced</td>
                        <td>Skilled Challenger 🔥</td>
                      </tr>
                      <tr>
                        <td>Champion</td>
                        <td>Elite Champion 🏆</td>
                      </tr>
                      <tr>
                        <td>Pro</td>
                        <td>Sudoku Legend 👑</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <br />
                
                <b>প্রশ্ন ৫: আপগ্রেড করতে পুরনো সাবস্ক্রিপশন বাতিল করতে হবে?</b><br />
                উত্তর: না।
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="11" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>বিজয়ীদের পুরস্কার</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <b>বিশেষ দ্রষ্টব্য:</b> একটি নির্দিষ্ট Nagad নম্বর দিয়েই Wordly -এর ৪ টি দারুন সেগমেন্টে সাবস্ক্রিপশন করতে পারবেন <br />
                <b>Wordly | Spelling Bee | Memory Match | Sudoku</b> <br />
                তবে মনে রাখবেন, ওই Nagad নম্বরের সাবস্ক্রিপশনগুলো থেকে প্রতি সেগমেন্টে শুধু একটি নম্বরই উইনার। <br /> <br />
                প্রতিটি তারিখের ফলাফল অনুযায়ী আলাদাভাবে দৈনিক বিজয়ী নির্ধারণ ও যাচাই করে পুরস্কার দেওয়া হবে।<br />
                <b>Memory Match পুরস্কার:</b>
                <ul>
                  <li>Starter Zone (Easy): প্রতিদিন Top 10 – ১০ টাকা করে নগদ ক্যাশ ইন প্রাইজ।</li>
                  <li>Pro Arena (Medium): প্রতিদিন Top 10 – ১৫ টাকা করে নগদ ক্যাশ ইন প্রাইজ।</li>
                  <li>Master Challenge (Hard): প্রতিদিন Top 10 – ২০ টাকা করে নগদ ক্যাশ ইন প্রাইজ।</li>
                </ul>
                <b>***প্রতি সপ্তাহের ডেইলি প্রাইজ প্রতি সপ্তাহের সোমবার দেয়া হয়ে থাকে।</b><br /><br />
                <b>WORDLY পুরস্কার:</b>
                <ul>
                  <li>দৈনিক পুরস্কার- Top 40 – জনপ্রতি ১০ টাকা ক্যাশ ইন প্রাইজ।</li>
                </ul>
                <b>***প্রতি সপ্তাহের ডেইলি প্রাইজ প্রতি সপ্তাহের সোমবার দেয়া হয়ে থাকে।</b><br /><br />
                <b>Spelling Bee পুরস্কার:</b>
                <ul>
                  <li>দৈনিক পুরস্কার- Top 30 – জনপ্রতি ১০ টাকা ক্যাশ ইন প্রাইজ।</li>
                </ul>
                <b>***প্রতি সপ্তাহের ডেইলি প্রাইজ প্রতি সপ্তাহের সোমবার দেয়া হয়ে থাকে।</b>
                <br />
                <b>Sudoku পুরস্কার:</b><br />
                
                <br />
                ডেইলি নগদ ক্যাশ ইন প্রাইজ :<br />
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

                ** আয়োজক সত্তা তার বিবেচনার ভিত্তিতে পুরস্কার পরিবর্তন বা প্রতিস্থাপন করার অধিকার সংরক্ষণ করে।
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="7" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>বিজয়ী হবার নিয়মাবলী</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <ul>
                  <li>নির্দিষ্ট সময় সীমার মধ্যে সর্বাধিক সঠিক শব্দ বা সংখ্যা প্রদানকারী দের মেধাক্রম অনুসারে পুরস্কৃত করা হবে ।</li>
                  <li>বিজয়ী হওয়ার জন্য অংশগ্রহণকারীকে পেইড সাবস্ক্রাইবার হতে হবে ।</li>
                  <li>ক্যাম্পেইন চলাকালীন সময় WORDLY থেকে আনসাবস্ক্রাইব করতে পারবে না । অন্যথায় সর্বোচ্চ স্কোর থাকলেও অযোগ্য হিসেবে ধরা হবে এবং কোনো পুরস্কারের জন্য যোগ্য বিবেচিত হবে না।</li>
                </ul>
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="8" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>রেফার কোড ব্যাবহারের নিয়ম</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                Wordly এর মেন্যু বার থেকে Refer (রেফার) অপশনে গেলে আপনার রেফার কোড টি পেয়ে যাবেন ।<br />
                <ul>
                  <li>আপনার রেফারেল কোডটি শেয়ার করুন । আপনার রেফার কোড ব্যাবহার করে কেউ যদি সাবস্ক্রিপশন করে, তাহলে প্রতি সফল সাবস্ক্রিপশনে আপনি পেয়ে যাবেন ১০ টাকা ক্যাশ ইন।</li>
                  <li>কারো শেয়ারকৃত রেফার কোড ব্যাবহার করে সাবস্ক্রিপশন করলে, ১ম সাবস্ক্রিপশনে আপনি পেয়ে যাবেন ১০ টাকার ক্যাশ ব্যাক ।</li>
                  <li>ঐ রেফার কৃত নাম্বারটির প্রথম রিনিউয়ালে আপনি  পাবেন ১০ টাকা ক্যাশ ব্যাক।</li>
                  <li>পরের সপ্তাহে আবার রিনিউয়ালে পাবেন ১০ টাকা ক্যাশ ব্যাক।</li>
                </ul>
                <br />
                *  মোট ৩০ টাকা ক্যাশ ব্যাক প্রাইজ পাচ্ছেন রেফারাল এ।
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="9" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>সাপ্তাহিক ক্যাম্পেইন এর সময়সীমা</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <ul>
                  <li>প্রতি বৃহস্পতিবার থেকে বুধবার পর্যন্ত (Wordly, Spelling Bee এবং Memory Match)</li>
                  <li>প্রতি রবিবার  থেকে শনিবার পর্যন্ত (Sudoku)</li>
                </ul>
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="10" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>টুর্নামেন্ট এর সময়সীমা</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                <ul>
                  <li>১লা জুলাই ২০২৬ থেকে ৩১শে ডিসেম্বর ২০২৬</li>
                </ul>
              </Accordion.Body>
            </Accordion.Item>

            <Accordion.Item eventKey="12" className={styles.accordionItem}>
              <Accordion.Header className={styles.accordionButton}>গোপনীয়তা</Accordion.Header>
              <Accordion.Body className={styles.accordionBody}>
                গেমটি খেলার সময় সংগৃহীত অংশগ্রহণকারীদের তথ্য শুধুমাত্র খেলা পরিচালনার উদ্দেশ্যে এবং প্রযোজ্য হলে পুরস্কার প্রদানের উদ্দেশ্যে ব্যবহার করা হবে। ব্যক্তিগত তথ্য পূর্ব সম্মতি ছাড়া তৃতীয় পক্ষের সাথে ভাগ করা হবে না।
              </Accordion.Body>
            </Accordion.Item>

            {((playerData?.isSubscribe) || (playerData?.isSubscribeMemoryMatch) || (playerData?.isSubscribeSpellingBee) || (playerData?.isSubscribeSudokuEasy) || (playerData?.isSubscribeSudokuMedium) || (playerData?.isSubscribeSudokuHard) || (playerData?.isSubscribeSudokuExpert)) && <Accordion.Item eventKey="14">
              <Accordion.Header>কিভাবে আন্সাবস্ক্রাইব করবেন</Accordion.Header>
              <Accordion.Body>
                আন্সাবস্ক্রাইব করতে ক্লিক করুন <span style={{ textDecoration: 'underline', cursor: 'pointer' }} onClick={() => { setShowRefundModal(true); setShowTCModal(false); }}>এখানে</span>
              </Accordion.Body>
            </Accordion.Item>}
          </Accordion>
                  <div className={styles.contactBlock}>
          <div className={styles.contactBlockTitle}>যোগাযোগ করুন</div>
          <div className={styles.contactItem}>
            <FaPhone className={styles.contactIcon} />
            <div>
              <div className={styles.contactLabel}>হেল্পলাইন</div>
              <a href="tel:+8801988117755" className={styles.contactValue}>8801988117755</a>
            </div>
          </div>
          <div className={styles.contactItem}>
            <FaFacebook className={styles.contactIcon} />
            <div>
              <div className={styles.contactLabel}>ফেসবুক</div>
              <a href="https://www.facebook.com/wordly.quizard.live" target="_blank" rel="noopener noreferrer" className={styles.contactValue}>@wordly.quizard.live</a>
            </div>
          </div>
          <a href="https://wordly.quizard.live/" target="_blank" rel="noopener noreferrer" className={styles.portalButton}>
            ওয়ার্ডলি ভিজিট করুন
          </a>
        </div>
        </div>
      </div>
    </>
  )
}

export default TCModal