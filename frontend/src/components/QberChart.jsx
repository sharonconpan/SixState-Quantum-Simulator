import { useState } from 'react'
import { percent } from './RunDetail.jsx'

const W = 640, H = 300, M = { left: 48, right: 12, top: 12, bottom: 40 }

export default function QberChart({ runs }) {
  const [hover, setHover] = useState(null)
  const done = runs.filter((r) => r.evaluation)
  if (!done.length) return null
  const top = Math.max(0.5, ...done.flatMap((r) => [r.evaluation.sample_ber, r.evaluation.full_ber]))
  const x = (d) => M.left + d * (W - M.left - M.right)
  const y = (v) => H - M.bottom - (v / top) * (H - M.top - M.bottom)
  const series = [['sample_ber', 'Muestra', 'var(--series-1)'], ['full_ber', 'Toda la clave', 'var(--series-2)']]

  return (
    <figure>
      <figcaption>
        {series.map(([key, name, color]) => <span key={key}><i style={{ background: color }} />{name}</span>)}
        <span><i className="line" />Referencia p/3 (sin ruido)</span>
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="QBER según la densidad de interceptación">
        {[0, top / 2, top].map((v) => (
          <g key={v}>
            <line x1={M.left} x2={W - M.right} y1={y(v)} y2={y(v)} className="grid" />
            <text x={M.left - 6} y={y(v) + 4} textAnchor="end">{Math.round(v * 100)} %</text>
          </g>
        ))}
        {[0, 0.2, 0.4, 0.6, 0.8, 1].map((d) => <text key={d} x={x(d)} y={H - 22} textAnchor="middle">{d}</text>)}
        <text x={x(0.5)} y={H - 4} textAnchor="middle">Densidad de interceptación</text>
        <line x1={x(0)} y1={y(0)} x2={x(1)} y2={y(1 / 3)} className="reference" />
        {done.map((r) => series.map(([key, name, color], s) => (
          // Pequeño desplazamiento horizontal para que las dos series no se tapen.
          <circle key={`${r.run}${key}`} cx={x(r.density) + (s ? 4 : -4)} cy={y(r.evaluation[key])} r="5" fill={color}
            tabIndex="0" onMouseEnter={() => setHover({ r, name, key })} onFocus={() => setHover({ r, name, key })}
            onMouseLeave={() => setHover(null)} onBlur={() => setHover(null)} />
        )))}
      </svg>
      <p className="hint" aria-live="polite">
        {hover ? `${hover.name}: densidad ${hover.r.density}, repetición ${hover.r.simulation}, QBER ${percent(hover.r.evaluation[hover.key])}`
          : 'Pasa el cursor por un punto para ver su valor. La tabla inferior tiene todos los datos.'}
      </p>
    </figure>
  )
}
