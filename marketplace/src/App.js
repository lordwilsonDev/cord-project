import React from 'react';
import { Routes, Route } from 'react-router-dom';
import './App.css';
import Header from './components/Header';
import HomePage from './pages/HomePage';
import AgentsPage from './pages/AgentsPage';
import ProtocolsPage from './pages/ProtocolsPage';
import SwarmsPage from './pages/SwarmsPage';
import DetailPage from './pages/DetailPage';
import PublishPage from './pages/PublishPage';

function App() {
  return (
    <div className="app">
      <Header />
      <main className="main-content">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/agents" element={<AgentsPage />} />
          <Route path="/protocols" element={<ProtocolsPage />} />
          <Route path="/swarms" element={<SwarmsPage />} />
          <Route path="/item/:type/:id" element={<DetailPage />} />
          <Route path="/publish" element={<PublishPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
