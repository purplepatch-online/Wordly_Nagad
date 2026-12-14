import React, { useContext, useEffect } from 'react'
import Modal from 'react-bootstrap/Modal';
import Accordion from 'react-bootstrap/Accordion';
import '../../../assets/css/modal.css'
import './TCModalTournament.css'
import { dataContext } from '../../../App';
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
import tcImage from './tc.png'

const TCModalTournament = ({ showTCModalTournament, setShowTCModalTournament }) => {
  const { token, setToken, playerData, setPlayerData } = useContext(dataContext);

  function hideModalOperation() {
    setShowTCModalTournament(false)
  }

  useEffect(() => {
    let msisdn = null;
    if (playerData?.id) {
      msisdn = playerData?.msisdn;
    }
    activityLogSubmission("termsConditions", msisdn);
    analyticEvent('termsConditions', 'termsConditions-view')
  }, [])

  return (
    <>
      <Modal show={showTCModalTournament} centered dialogClassName="modal-dialog" contentClassName="modalContentTcModalTournament" onHide={hideModalOperation}>
        <Modal.Header closeButton >
          <Modal.Title>শর্তাবলী</Modal.Title>
        </Modal.Header>
        <Modal.Body
          style={{
            maxHeight: "45vh",
            maxHeight: "525px",
            overflow: "scroll",
            display: "block",
            overflowX: "hidden",
          }}
        >
          <div className="quizard-rules-container">
            {/* ============================
        JOINING INSTRUCTIONS
    ============================== */}
            <h4 className="rules-heading">কীভাবে যোগদান করবেনঃ</h4>
            <p className="rules-paragraph">
              নগদ পেমেন্ট এর মাধ্যমে সাবস্ক্রিপশন করতে পারবেন Wordly এর সবগুলো
              সেগমেন্টে:
              <br />
              • Memory Match – সাপ্তাহিক ৳৩০
              <br />
              • Wordly – সাপ্তাহিক ৳৩০
              <br />
              • Spelling Bee – সাপ্তাহিক ৳৪০
              <br />
              <br />
              <strong>Sudoku – Difficulty অনুযায়ী সাপ্তাহিক সাবস্ক্রিপশন চার্জ:</strong>
              <br />
              • স্টার্টার (Starter): ৳২০ / সপ্তাহ
              <br />
              • অ্যাডভান্সড (Advanced): ৳২৫ / সপ্তাহ
              <br />
              • চ্যাম্পিয়ন (Champion): ৳৩০ / সপ্তাহ
              <br />
              • প্রো (Pro): ৳৩৫ / সপ্তাহ
              <br />
              <br />
              ***একটি নগদ নম্বরের বিপরীতে একাধিক সেগমেন্ট এ সাবস্ক্রিপশন নেওয়া যাবে।
            </p>

            {/* ============================
        TIME PERIODS
    ============================== */}
            <h5 className="sub-heading">টুর্নামেন্ট এর সময়সীমা :</h5>
            <ul className="rules-list">
              <li>১লা জুলাই ২০২৬ থেকে ৩১শে ডিসেম্বর ২০২৬ (Wordly, Spelling Bee, Memory Match)</li>
              <li>১লা জুলাই ২০২৬ থেকে ৩১শে ডিসেম্বর ২০২৬ (Sudoku)</li>
            </ul>

            <h5 className="sub-heading">সাপ্তাহিক ক্যাম্পেইন এর সময়সীমা :</h5>
            <ul className="rules-list">
              <li>প্রতি বৃহস্পতিবার থেকে বুধবার পর্যন্ত (Wordly, Spelling Bee, Memory Match)</li>
              <li>প্রতি রবিবার থেকে শনিবার পর্যন্ত (Sudoku)</li>
            </ul>

            {/* ============================
        MEMORY MATCH RULES
    ============================== */}
            <h5 className="sub-heading">Memory Match খেলার নিয়ম:</h5>
            <ul className="rules-list">
              <li>
                <strong>কার্ড সাজানো:</strong> সমস্ত কার্ড গ্রিড আকারে মুখ নিচে সাজানো
                হয়। প্রতিটি কার্ডের সাথে একটি চিহ্ন যুক্ত থাকে যার একটি জোড়া থাকে।
              </li>
              <li>
                <strong>খেলোয়াড়ের পালা:</strong> প্রতিবার দুটি কার্ড উল্টাতে হবে। মিললে
                কার্ড স্থায়ীভাবে উন্মুক্ত থাকবে। না মিললে ২-৩ সেকেন্ড পর আবার মুখ নিচে
                ফিরবে।
              </li>
              <li>
                <strong>মনে রাখা কৌশল:</strong> পূর্বে দেখা কার্ডের অবস্থান মনে রাখা খুবই
                গুরুত্বপূর্ণ।
              </li>
              <li>
                <strong>সময় গণনা:</strong> সব জোড়া মিলাতে যত কম সময়, তত বেশি সুযোগ।
              </li>
            </ul>

            {/* ============================
        WORDLY RULES
    ============================== */}
            <h5 className="sub-heading">WORDLY খেলার নিয়ম :</h5>
            <ul className="rules-list">
              <li>বাংলা ও ইংরেজি সেগমেন্টে দৈনিক সর্বোচ্চ ২ বার খেলা যাবে।</li>
              <li>এলোমেলো অক্ষর সাজিয়ে একটি অর্থপূর্ণ শব্দ বানাতে হবে।</li>
              <li>সঠিক অক্ষর সঠিক স্থানে থাকলে সবুজ রেখা দেখা যাবে।</li>
              <li>প্রতিটি সঠিক শব্দ = ১ পয়েন্ট। সময় সীমা: ১৮০ সেকেন্ড।</li>
              <li>২ রাউন্ডের মধ্যে বেশি স্কোরই ফাইনাল স্কোর।</li>
            </ul>

            {/* ============================
        SUDOKU RULES
    ============================== */}
            <h5 className="sub-heading">Sudoku টুর্নামেন্ট সময়কাল:</h5>
            <p className="rules-paragraph">
              ১ জুলাই ২০২৬ থেকে ৩১ ডিসেম্বর ২০২৬ পর্যন্ত।
              <br />
              সাপ্তাহিক ক্যাম্পেইন: প্রতি রবিবার থেকে শনিবার।
            </p>

            <h5 className="sub-heading">Sudoku খেলার নিয়ম:</h5>
            <ul className="rules-list">
              <li>
                Sudoku হলো ৯x৯ গ্রিড, যাতে প্রতিটি সারি, কলাম এবং ৩x৩ বক্সে ১–৯ পর্যন্ত
                সংখ্যা একবার করে বসাতে হবে।
              </li>
              <li>কিছু সংখ্যা আগে থেকেই দেওয়া থাকে, সেগুলো পরিবর্তন করা যাবে না।</li>
              <li>বাকি ঘরগুলোতে যুক্তি ও পর্যবেক্ষণ ব্যবহার করে সংখ্যা বসাতে হবে।</li>
              <li>
                লক্ষ্য: সর্বনিম্ন সময়ে Sudoku সমাধান করা ও লিডারবোর্ডে শীর্ষে ওঠা।
              </li>
              <li>
                <strong>টাইব্রেক:</strong> কম সময় → কম ভুল → আগে সাবমিশন।
              </li>
              <li>প্রতিটি ভুল সংখ্যা = মোট সময়ে +১০ সেকেন্ড যোগ হবে।</li>
              <li>
                ***Sudoku দিনে আনলিমিটেড বার খেলতে পারবেন। প্রতিদিনের জন্য সবচেয়ে কম সময়ের ফলাফল লিডারবোর্ডে গণনা হবে।
              </li>
            </ul>

            {/* ============================
        SPELLING BEE RULES
    ============================== */}
            <h5 className="sub-heading">Spelling Bee খেলার নিয়ম :</h5>
            <ul className="rules-list">
              <li>ইংরেজিতে ৭ টি লেটার থেকে শব্দ বানাতে হবে।</li>
              <li>দৈনিক সর্বোচ্চ ২ বার খেলা যাবে।</li>
              <li>প্রতিটি সঠিক শব্দ = ১ পয়েন্ট। সময় সীমা ১৮০ সেকেন্ড।</li>
              <li>২ রাউন্ডের মধ্যে বেশি স্কোরই ফাইনাল স্কোর।</li>
            </ul>

            {/* ============================
        PRIZES
    ============================== */}
            <h5 className="sub-heading">বিজয়ীদের পুরস্কার :</h5>
            <p className="rules-paragraph">
              Wordly কর্তৃপক্ষ প্রতিটি তারিখের ফলাফল অনুযায়ী দৈনিক পুরস্কার প্রদান করে থাকে।
            </p>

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
                <li>১ম - ২য় পুরস্কার: ১৫ টাকা ক্যাশ</li>
                <li>৩য় - ৫ম পুরস্কার: ১২ টাকা ক্যাশ</li>
                <li>৬ষ্ঠ - ২০তম পুরস্কার: ১০ টাকা ক্যাশ</li>
              </ul>
              <ul>
                <li><b>চ্যাম্পিয়ন লেভেল এর-</b></li>
                <li>১ম - ৫ম পুরস্কার: ১৫ টাকা ক্যাশ</li>
                <li>৬ষ্ঠ - ২০তম পুরস্কার: ১০ টাকা ক্যাশ</li>
              </ul>
              <ul>
                <li><b>প্রো লেভেল এর-</b></li>
                <li>১ম–৩য় পুরস্কার: ২০ টাকা ক্যাশ</li>
                <li>৪র্থ–৫ম পুরস্কার: ১৫ টাকা ক্যাশ</li>
                <li>৬ষ্ঠ - ২০তম পুরস্কারঃ ১০ টাকা ক্যাশ</li>
              </ul>

            ** আয়োজক সত্তা তার বিবেচনার ভিত্তিতে পুরস্কার পরিবর্তন বা প্রতিস্থাপন করার অধিকার সংরক্ষণ করে।
          </div>
        </Modal.Body>

      </Modal>
    </>
  )
}

export default TCModalTournament