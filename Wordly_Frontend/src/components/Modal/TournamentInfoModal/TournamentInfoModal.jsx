import React, { useContext, useEffect, useState } from 'react'
import Modal from 'react-bootstrap/Modal';
import '../../../assets/css/modal.css'
import './TournamentInfoModal.css'
import { dataContext } from '../../../App';
import activityLogSubmission from '../../../helper/activitylog';
import analyticEvent from '../../../helper/gaEvent';
import { allServices } from './allservicesData';

const TournamentInfoModal = ({ showTournamentInfoModal, setShowTournamentInfoModal, activeInfoService }) => {
  const { token, setToken, playerData, setPlayerData } = useContext(dataContext);
  const [tournamentInfo, setTournamentInfo] = useState({});

  useEffect(() => {
    setTournamentInfo(allServices.find(service => service.serviceType === activeInfoService))
  }, [activeInfoService])

  function hideModalOperation() {
    setShowTournamentInfoModal(false)
  }

  // useEffect(() => {
  //   let msisdn = null;
  //   if (playerData?.id) {
  //     msisdn = playerData?.msisdn;
  //   }
  //   activityLogSubmission("termsConditions", msisdn);
  //   analyticEvent('termsConditions', 'termsConditions-view')
  // }, [])

  return (
    <>
      <Modal show={showTournamentInfoModal} centered dialogClassName="modal-dialog" contentClassName="modalContentTournamentInfoModal" onHide={hideModalOperation}>
        <Modal.Header closeButton >
          <Modal.Title>{tournamentInfo?.name}</Modal.Title>
        </Modal.Header>
        <Modal.Body style={{ maxHeight: "45vh", maxHeight: '525px', overflow: "scroll", display: 'block', overflowX: 'hidden' }}>
          {tournamentInfo?.details}
        </Modal.Body>
      </Modal>
    </>
  )
}

export default TournamentInfoModal