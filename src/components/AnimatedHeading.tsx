import { useMemo } from 'react'

const HEADING = ['Shaping tomorrow', 'with vision and action.']

interface CharProps {
  char: string
  index: number
}

function AnimatedChar({ char, index }: CharProps) {
  const delay = 200 + index * 30

  if (char === ' ') {
    return (
      <span
        className="char-animate inline-block"
        style={{ animationDelay: `${delay}ms`, width: '0.3em' }}
        aria-hidden="true"
      >
        &nbsp;
      </span>
    )
  }

  return (
    <span
      className="char-animate"
      style={{ animationDelay: `${delay}ms` }}
    >
      {char}
    </span>
  )
}

export default function AnimatedHeading() {
  const chars = useMemo(() => {
    const result: { char: string; isBreak: boolean }[] = []
    HEADING.forEach((line, lineIdx) => {
      line.split('').forEach((char) => result.push({ char, isBreak: false }))
      if (lineIdx < HEADING.length - 1) {
        result.push({ char: '\n', isBreak: true })
      }
    })
    return result
  }, [])

  let charIndex = 0

  return (
    <h1
      className="text-4xl sm:text-5xl lg:text-6xl xl:text-7xl font-semibold text-white leading-tight"
      style={{ letterSpacing: '-0.04em' }}
    >
      {chars.map((item, i) => {
        if (item.isBreak) {
          return <br key={`br-${i}`} />
        }
        const idx = charIndex++
        return <AnimatedChar key={i} char={item.char} index={idx} />
      })}
    </h1>
  )
}
