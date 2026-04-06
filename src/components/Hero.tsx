import Navbar from './Navbar'
import AnimatedHeading from './AnimatedHeading'

const VIDEO_URL =
  'https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260403_050628_c4e32401-fab4-4a27-b7a8-6e9291cd5959.mp4'

export default function Hero() {
  return (
    <section className="relative w-full h-screen overflow-hidden bg-black">
      {/* Video background */}
      <video
        className="absolute inset-0 w-full h-full object-cover"
        src={VIDEO_URL}
        autoPlay
        loop
        muted
        playsInline
      />

      {/* Overlay to darken video */}
      <div className="absolute inset-0 bg-black/40" />

      {/* Navbar */}
      <Navbar />

      {/* Hero content */}
      <div className="relative z-10 h-full flex flex-col justify-end pb-16 px-6 sm:px-10 lg:px-16">
        <div className="max-w-screen-xl mx-auto w-full grid grid-cols-1 lg:grid-cols-2 gap-10 items-end">
          {/* Left column */}
          <div className="flex flex-col gap-6">
            <AnimatedHeading />

            {/* Subheading */}
            <p
              className="fade-in text-gray-300 text-base lg:text-lg max-w-md leading-relaxed"
              style={{ animationDelay: '800ms', animationDuration: '1000ms' }}
            >
              We back visionaries and craft ventures that define what comes next.
            </p>

            {/* Action buttons */}
            <div
              className="fade-in flex items-center gap-3"
              style={{ animationDelay: '1200ms', animationDuration: '1000ms' }}
            >
              <button className="bg-white text-black font-medium text-sm rounded-lg px-5 py-2.5 hover:bg-white/90 transition-colors duration-200">
                Start a Chat
              </button>
              <button className="liquid-glass text-white font-medium text-sm rounded-lg px-5 py-2.5 border border-white/20 hover:bg-white/10 transition-colors duration-200">
                Explore Now
              </button>
            </div>
          </div>

          {/* Right column — tag aligned bottom-right */}
          <div className="flex justify-end items-end">
            <div
              className="fade-in liquid-glass border border-white/20 rounded-xl px-5 py-3"
              style={{ animationDelay: '1400ms', animationDuration: '1000ms' }}
            >
              <span className="text-white font-light text-lg xl:text-2xl">
                Investing. Building. Advisory.
              </span>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
