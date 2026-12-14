import React from 'react'
import './ProgressBar.css'
const ProgressBar = ({ ProgressBarValue }) => {
  return (
    <>
      <div class="wave-wrapper" >
        <div class="progress-title">{ProgressBarValue}%</div>
        <div class="wave" style={{top:`${-36 + (ProgressBarValue * (-1.44))}%`}}></div>
      </div>
    </>
  )
}

export default ProgressBar