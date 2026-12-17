import { BrowserRouter, Route, Routes } from 'react-router-dom';
import Header from './components/Header';
import Home from './pages/Home';
import Landing from './pages/Landing';
import Results from './pages/Results';
import SchemeDetail from './pages/SchemeDetail';
import Wizard from './pages/Wizard';

export default function App() {
  return (
    <BrowserRouter>
      <Header />
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/wizard/:code" element={<Wizard />} />
          <Route path="/results/:code" element={<Results />} />
          <Route path="/schemes/:id" element={<SchemeDetail />} />
          <Route path="/health-status" element={<Home />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
