const PAGES = ['Dashboard', 'Academics', 'Work', 'Budgeting']

function Header({ page, onNavigate, onLogout }) {
  return (
    <header className="header">
      <div className="logo">Student<span className="logo-sync">Sync</span></div>
      {onLogout && (
        <nav>
          {PAGES.map((name) => (
            <button
              key={name}
              type="button"
              className={name === page ? 'active' : ''}
              onClick={() => onNavigate(name)}
            >
              {name}
            </button>
          ))}
          <button type="button" onClick={onLogout}>Log out</button>
        </nav>
      )}
    </header>
  )
}

export default Header
