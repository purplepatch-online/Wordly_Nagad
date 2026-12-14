import React from 'react'

const SliderBanner = ({ props }) => {
  const { events, quizClickHandler } = props;
  return (
    <div className='sliderWrapper' style={{width:'100%'}}>
      <div style={{display:'flex',justifyContent:'center'}}>
        <img src={events[0]?.banner_url} style={{width:"90%"}} alt="" srcSet="" onClick={()=>{quizClickHandler(events[0].id)}} />
      </div>
    </div>
  )
}

export default SliderBanner