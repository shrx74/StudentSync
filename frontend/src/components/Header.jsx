const PAGES = ['Dashboard', 'Academics', 'Work', 'Budgeting']

function Header({ page, onNavigate, onLogout, onLogoClick }) {
  return (
    <header className="header">
      <button type="button" className="logo" onClick={onLogoClick}>
        Student<span className="logo-sync">Sync</span>
      </button>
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
