import { useSwipeable } from "react-swipeable";

const LeaderBoardSelection = ({ events, activeBoard, setActiveBoard, winnerList, activeWinnerList, setActiveWinnerList }) => {
  const handlers = useSwipeable({
    onSwiped: (eventData) => updateSwipeActiveBoard(eventData.deltaX),
    delta: 10,
    preventScrollOnSwipe: false,
    trackTouch: true,
    trackMouse: true,
    rotationAngle: 0,
    swipeDuration: Infinity,
    touchEventOptions: { passive: true },
  });
  function updateSwipeActiveBoard(changeInX) {
    if (events?.length < 2) {
      return;
    }
    let setPosition = null;
    events.forEach((event, index) => {
      if (event?.id === activeBoard) setPosition = index;
    });
    if (changeInX < 5) {
      if (setPosition > 0) {
        setActiveBoard(events[--setPosition]?.id)
      }
    }
    if (changeInX > -5) {
      if (setPosition < (events.length - 1)) {
        setActiveBoard(events[++setPosition]?.id)
      }
    }
  }
  if (winnerList) {
    return (<>
      <div className="leaderBoardSelection" {...handlers}>
        <div className={`leaderboardBtn ${activeWinnerList === 'daily' ? "activeLeader" : ""
          }`}
          onClick={() => {
            setActiveWinnerList('daily');
          }}
        >
          Daily Winner
        </div>
        <div className={`leaderboardBtn ${activeWinnerList === 'weekly' ? "activeLeader" : ""
          }`}
          onClick={() => {
            setActiveWinnerList('weekly');
          }}
        >
          Weekly Winner
        </div>
      </div>
    </>)
  }
  return (<>
    <div className="leaderBoardSelection" {...handlers}>
      {events.map((singleEvent) => {
        return (
          <div
            key={singleEvent.id}
            className={`leaderboardBtn ${activeBoard === singleEvent?.id ? "activeLeader" : ""
              }`}
            onClick={() => {
              setActiveBoard(singleEvent?.id);
            }}
          >
            {singleEvent?.events}
          </div>
        );
      })}
    </div>
  </>)
}

export { LeaderBoardSelection }