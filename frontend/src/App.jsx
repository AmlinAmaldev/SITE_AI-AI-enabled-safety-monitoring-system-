import { useState } from "react";

import Navbar from "./components/Navbar";
import Dashboard from "./pages/Dashboard";
import LiveObserve from "./pages/LiveObserve";
import VideoObserve from "./pages/VideoObserve";

import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("dashboard");

  const renderPage = () => {
    switch (activePage) {
      case "live":
        return <LiveObserve />;

      case "video":
        return <VideoObserve />;

      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="app">
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-content">
        {renderPage()}
      </main>
    </div>
  );
}

export default App;