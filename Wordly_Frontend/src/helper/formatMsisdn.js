/**
 * Formats a Bangladeshi mobile phone number (MSISDN) with optional masking for privacy
 * @param {string|number} msisdn - The mobile number to format (11 digits starting with '01')
 * @param {boolean} [selfMsisdn=false] - If true, displays full number without masking
 * @returns {string} Formatted phone number
 * @example
 * // Mask someone else's number
 * formatMsisdn('01712345678') // Returns '0171****678'
 * formatMsisdn('01912345678') // Returns '0191****678'
 * 
 * // Show full number for self
 * formatMsisdn('01712345678', true) // Returns '01712345678'
 * formatMsisdn('01912345678', true) // Returns '01912345678'
 * 
 * // Handle 10-digit number (without leading '0')
 * formatMsisdn('1712345678') // Returns '0171****678'
 */
export const formatMsisdn = (msisdn, selfMsisdn = false) => {
  if (!msisdn) return "-";
  
  const msisdnStr = msisdn.toString();
  const length = msisdnStr.length;
  
  // If not viewing own number, mask the middle digits
  if (!selfMsisdn) {
    switch (length) {
      case 10:
        return `0${msisdnStr.slice(0, 3)}****${msisdnStr.slice(-3)}`;
      case 11:
        return `${msisdnStr.slice(0, 4)}****${msisdnStr.slice(-3)}`;
      default:
        return msisdnStr;
    }
  }
  
  // Format own number without masking
  switch (length) {
    case 10:
      return `0${msisdnStr}`;
    case 11:
      return msisdnStr;
    default:
      return msisdnStr;
  }
};