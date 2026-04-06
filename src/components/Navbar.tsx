export default function Navbar() {
  const navLinks = ['Story', 'Investing', 'Building', 'Advisory']

  return (
    <nav className="absolute top-0 left-0 right-0 z-20 px-6 pt-5">
      <div className="navbar-glass rounded-xl px-6 py-3 flex items-center justify-between max-w-screen-xl mx-auto">
        {/* Logo */}
        <span className="text-2xl font-semibold tracking-tight text-white select-none">
          VEX
        </span>

        {/* Nav links */}
        <ul className="hidden md:flex items-center gap-8">
          {navLinks.map((link) => (
            <li key={link}>
              <a
                href="#"
                className="text-sm text-white/80 hover:text-white transition-colors duration-200"
              >
                {link}
              </a>
            </li>
          ))}
        </ul>

        {/* CTA */}
        <button className="bg-white text-black text-sm font-medium rounded-lg px-4 py-2 hover:bg-white/90 transition-colors duration-200">
          Start a Chat
        </button>
      </div>
    </nav>
  )
}
