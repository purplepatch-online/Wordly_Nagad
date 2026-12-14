export const validateMobileNumber = (number) => {
  const mobilePattern = /^(?:\+88|88)?(01[3-9]\d{8})$/;
  return mobilePattern.test(number);
};