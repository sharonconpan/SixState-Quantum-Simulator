import { useState } from 'react'
import ConfigForm from './components/ConfigForm.jsx'
import QberChart from './components/QberChart.jsx'
import RunDetail, { percent } from './components/RunDetail.jsx'
import { useCatalog, useSimulation } from './useSimulation.js'

const STATUS = { loading: 'Cargando Qiskit…', running: 'Ejecutando…', completed: 'Terminado', cancelled: 'Cancelado', failed: 'Falló' }
const RESULT = { delivered: 'Entregado', aborted: 'Abortado', corrupted: 'Distinto', error: 'Error' }

export default function App() {
  const { catalog, error } = useCatalog()
  const simulation = useSimulation()
  const [selected, setSelected] = useState(null) // null = seguir la ejecución más reciente
  const { runs, status, total } = simulation
  const busy = status === 'loading' || status === 'running'
  const run = runs[selected ?? runs.length - 1]

  const start = (config) => {
    setSelected(null)
    simulation.start(config)
  }

  return (
    <main>
      <h1>Simulador Six-State QKD</h1>
      {error && <p className="badge bad">✖ {error}</p>}
      {!catalog && !error && <p>Cargando la lista de backends (el primer arranque puede tardar un minuto)…</p>}
      {catalog && <ConfigForm catalog={catalog} busy={busy} onStart={start} onCancel={simulation.cancel} />}

      {status !== 'idle' && (
        <p role="status">{STATUS[status]} · {runs.filter((r) => r.end).length} de {total} ejecuciones</p>
      )}
      {simulation.error && <pre className="badge bad">{simulation.error}</pre>}

      {run && <RunDetail run={run} />}

      {runs.length > 0 && (
        <section className="card">
          <h2>Resultados</h2>
          <QberChart runs={runs} />
          <div className="scroll">
            <table>
              <thead>
                <tr><th>Densidad</th><th>Rep.</th><th>Resultado</th><th>QBER muestra</th><th>QBER total</th><th>p estimada</th><th>Segundos</th><th /></tr>
              </thead>
              <tbody>
                {runs.map((r) => (
                  <tr key={r.run} className={r === run ? 'kept' : ''}>
                    <td>{r.density}</td><td>{r.simulation}</td>
                    <td>{r.end ? RESULT[r.end.outcome] : 'En curso'}</td>
                    <td>{percent(r.evaluation?.sample_ber)}</td><td>{percent(r.evaluation?.full_ber)}</td>
                    <td>{r.evaluation?.estimated_density?.toFixed(2) ?? '—'}</td>
                    <td>{r.end?.seconds ?? '…'}</td>
                    <td><button type="button" className="secondary" onClick={() => setSelected(r.run)}>Ver</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p><a href="/api/excel">Descargar el Excel acumulado</a></p>
          <p className="hint">Notas del simulador: la densidad estimada usa QBER / 0.33 con ruido de canal fijado en 0 y puede superar 1;
            el protocolo aborta ante una sola diferencia en la muestra.</p>
        </section>
      )}
    </main>
  )
}
