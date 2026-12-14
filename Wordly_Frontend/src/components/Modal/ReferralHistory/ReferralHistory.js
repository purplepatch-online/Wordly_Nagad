import React, { useContext, useEffect, useState } from 'react'
import Modal from 'react-bootstrap/Modal';
import './ReferralHistory.css'
import '../../../assets/css/modal.css'
import { baseUrl, dataContext, portal } from '../../../App';
import axios from "axios";
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
const ReferralHistory = ({ showReferralHistory, setShowReferralHistory, setShowLoginModal }) => {
  const { token, setToken, playerData, setPlayerData } = useContext(dataContext);
  const [totalRedeem, setTotalRedeem] = useState([]);


  function hideModalOperation() {
    setShowReferralHistory(false)
  }

  useEffect(() => {
    const config = {
      headers: { Authorization: `Token ${token}` },
    };
    axios
      .get(
        `${baseUrl}/api/redeemedCode/redeem_details/?portal=${portal}`,
        config
      ).then(res => {
        console.log(res.data)
        setTotalRedeem(res?.data)
      })
      .catch(res => {
        // console.log(res.response.status === 401)
        localStorage.setItem("AuthToken", "");
        setPlayerData({});
        setShowLoginModal(true);
        setShowReferralHistory(false)
        setToken(null);
      });
  }, [])


  return (
    <>
      <Modal show={showReferralHistory} centered dialogClassName="modal-dialog" contentClassName="modalContent" onHide={hideModalOperation}>
        <Modal.Header closeButton>
          <Modal.Title>Referral History</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <div className="table-striped">
            <table className="table" style={{ color: '#461081' }}>
              <thead>
                <tr>
                  <th scope="col">Mobile Number</th>
                  <th scope="col">Date</th>
                </tr>
              </thead>
              <tbody>
                {
                  totalRedeem.reverse().map((singleRedeem, index) => {
                    return (<tr key={index}>
                      <td>0{singleRedeem?.referral_username}</td>
                      <td>{singleRedeem?.created_at.slice(0,10)}</td>
                    </tr>)
                  })
                }
              </tbody>
            </table>
          </div>
        </Modal.Body>
      </Modal>
    </>
  )
}

export default ReferralHistory