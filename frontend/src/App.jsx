import { useState } from 'react'
import Footer from './components/Footer'
import Header from './components/Header'
import { currentUserId } from './api'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import AcademicsPage from './pages/AcademicsPage'
import WorkPage from './pages/WorkPage'
import BudgetingPage from './pages/BudgetingPage'

function App() {
  const [page, setPage] = useState('Dashboard')
  const [userId, setUserId] = useState(currentUserId())
  const [loginKey, setLoginKey] = useState(0)

  function handleLogin(user) {
    localStorage.setItem('user_id', user.user_id)
    setUserId(user.user_id)
    setPage('Dashboard')
  }

  function handleLogout() {
    localStorage.removeItem('user_id')
    setUserId(null)
  }

  if (!userId) {
    return (
      <div className="page">
        <Header onLogoClick={() => setLoginKey(loginKey + 1)} />
        <main className="dashboard">
          <LoginPage key={loginKey} onLogin={handleLogin} />
        </main>
        <Footer />
      </div>
    )
  }

  return (
    <div className="page">
      <Header page={page} onNavigate={setPage} onLogout={handleLogout} onLogoClick={() => setPage('Dashboard')} />
      <main className="dashboard">
        {page === 'Dashboard' && <DashboardPage />}
        {page === 'Academics' && <AcademicsPage />}
        {page === 'Work' && <WorkPage />}
        {page === 'Budgeting' && <BudgetingPage />}
      </main>
      <Footer />
    </div>
  )
}

export default App
