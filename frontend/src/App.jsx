import { BrowserRouter, Route, Routes } from 'react-router-dom';
import Header from './components/Header';
import { AuthProvider } from './context/AuthContext';
import AdminDashboard from './pages/AdminDashboard';
import AdminLogin from './pages/AdminLogin';
import History from './pages/History';
import Home from './pages/Home';
import Landing from './pages/Landing';
import Login from './pages/Login';
import MyReminders from './pages/MyReminders';
import Profile from './pages/Profile';
import Results from './pages/Results';
import SchemeDetail from './pages/SchemeDetail';
import Signup from './pages/Signup';
import Wizard from './pages/Wizard';

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Header />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/wizard/:code" element={<Wizard />} />
            <Route path="/results" element={<Results />} />
            <Route path="/results/:code" element={<Results />} />
            <Route path="/schemes/:id" element={<SchemeDetail />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Signup />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/history" element={<History />} />
            <Route path="/reminders" element={<MyReminders />} />
            <Route path="/health-status" element={<Home />} />
            <Route path="/admin/login" element={<AdminLogin />} />
            <Route path="/admin" element={<AdminDashboard />} />
          </Routes>
        </main>
      </BrowserRouter>
    </AuthProvider>
  );
}
