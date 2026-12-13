import { useState } from 'react'

export default function ConfigForm({ catalog, busy, onStart, onCancel }) {
  const [length, setLength] = useState(48)
  const [simulations, setSimulations] = useState(1)
  const [backend, setBackend] = useState('fake_manila')
  const [densities, setDensities] = useState([0, 0.5, 1])

  const toggle = (d) =>
    setDensities((list) => (list.includes(d) ? list.filter((x) => x !== d) : [...list, d].sort((a, b) => a - b)))

  const submit = (event) => {
    event.preventDefault()
    onStart({ message_length: Number(length), simulations: Number(simulations), backend, densities })
  }

  return (
    <form className="card" onSubmit={submit}>
      <h2>Configurar</h2>
      <div className="fields">
        <label>Longitud del mensaje (qubits)
          <input type="number" min="2" max="512" required value={length} onChange={(e) => setLength(e.target.value)} />
        </label>
        <label>Repeticiones por densidad
          <input type="number" min="1" max="50" required value={simulations} onChange={(e) => setSimulations(e.target.value)} />
        </label>
        <label>Backend simulado
          <select value={backend} onChange={(e) => setBackend(e.target.value)}>
            {catalog.backends.map((b) => <option key={b.id} value={b.id}>{b.label} ({b.qubits} qubits)</option>)}
          </select>
        </label>
      </div>
      <fieldset>
        <legend>Densidad de interceptación (probabilidad de que Eve mida cada qubit)</legend>
        {catalog.densities.map((d) => (
          <label key={d} className="chip">
            <input type="checkbox" checked={densities.includes(d)} onChange={() => toggle(d)} />{d}
          </label>
        ))}
      </fieldset>
      <p className="hint">Los backends grandes son mucho más lentos (más de 1 s por qubit a partir de 120).</p>
      <button type="submit" disabled={busy || densities.length === 0}>Ejecutar</button>
      {busy && <button type="button" className="secondary" onClick={onCancel}>Cancelar</button>}
    </form>
  )
}
