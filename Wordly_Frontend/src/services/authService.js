import axios from 'axios';
import { baseUrl, portal } from '../App';
import { activityLogSubmission, analyticEvent } from '../helper';
import { trackTikTokLogin } from '../helper/tiktokPixel';


export const loginUser = async (mobileNumber,qcid=null) => {
  const formattedNumber = mobileNumber.toString().slice(-10);
  let calculatedQcid = qcid || sessionStorage.getItem('cid');
  const response = await axios.post(`${baseUrl}/api/login/`, {
    msisdn: formattedNumber,
    portal,
    qcid: calculatedQcid
  });

  const token = response.data.token;
  
  // Update local storage
  localStorage.setItem("AuthToken", token);
  localStorage.setItem("user_msisdn", formattedNumber);
  
  // Log activity
  activityLogSubmission("login_submit", formattedNumber);
  analyticEvent('login', 'login-success');
  trackTikTokLogin(response.data, "Wordly");
  
  return { token, formattedNumber };
};
