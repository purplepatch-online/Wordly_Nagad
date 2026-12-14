import React from 'react';

export default class GameLoadBoundary extends React.Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    if (this.state.failed) {
      return <div role="alert"><p>খেলা লোড হয়নি। আবার চেষ্টা করতে পেজটি রিফ্রেশ করুন।</p>
        <button type="button" onClick={() => window.location.reload()}>রিফ্রেশ করুন</button></div>;
    }
    return this.props.children;
  }
}
