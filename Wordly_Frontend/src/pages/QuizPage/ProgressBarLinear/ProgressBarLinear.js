import React from 'react'

const ProgressBarLinear = ({progressWidth}) => {
  let progressStyle = {
    outerDiv: {
      width: '100%',
      height: '100%',
      borderRadius:'10px',
      overflow:'hidden',
      border: '2px solid white',
    },
    timerBox:{
      width: '100%',
      height: '100%',
      background:'#fff',
      borderRadius:'15px',
    }
  }
  return (
    <>
    <div style={progressStyle.outerDiv}>
    <div style={{...progressStyle.timerBox,width: `${progressWidth}%`}}>
    </div>
    </div>
  </>
  )
}

export default ProgressBarLinear