const BASES = ['Z', 'X', 'Y'] // códigos 0, 1 y 2 del simulador
const STEPS = [
  ['alice', 'Alice prepara'], ['eve', 'Eve intercepta'], ['bob', 'Bob mide'], ['sifting', 'Comparan bases'],
  ['evaluation', 'Calculan QBER'], ['otp', 'Clave final'], ['communication', 'Mensaje cifrado'],
]
const OUTCOMES = {
  delivered: ['ok', '✔ Mensaje entregado sin errores'],
  aborted: ['bad', '✖ Abortado: hay diferencias en la muestra'],
  corrupted: ['warn', '⚠ La muestra pasó, pero el mensaje llegó distinto'],
  error: ['bad', '✖ Error'],
}

export const percent = (x) => (x == null ? '—' : `${(100 * x).toFixed(1)} %`)

function QubitTable({ run }) {
  if (!run.alice) return <p className="hint">Esperando a Alice…</p>
  const { bits, bases } = run.alice
  const bob = run.bases.bob
  const rows = [
    ['Alice: bit', (i) => bits[i]],
    ['Alice: base', (i) => BASES[bases[i]]],
    ['Eve: base', (i) => (run.eve[i] === -1 ? '·' : BASES[run.bases.eve?.[i]])],
    ['Eve: resultado', (i) => (run.eve[i] === -1 ? '·' : run.eve[i])],
    ['Bob: base', (i) => BASES[bob?.[i]]],
    ['Bob: resultado', (i) => run.bob[i]],
  ]
  return (
    <div className="scroll" tabIndex="0">
      <table className="qubits">
        <thead>
          <tr><th>Qubit</th>{bits.map((_, i) => <th key={i}>{i + 1}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map(([name, cell]) => (
            <tr key={name}>
              <th>{name}</th>
              {bits.map((_, i) => {
                const kept = bob && bases[i] === bob[i]
                const wrong = name === 'Bob: resultado' && kept && run.bob[i] != null && run.bob[i] !== bits[i]
                return <td key={i} className={wrong ? 'wrong' : kept ? 'kept' : ''}>{cell(i) ?? ''}</td>
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function RunDetail({ run }) {
  const current = run.stage === 'done' ? STEPS.length : STEPS.findIndex(([id]) => id === run.stage)
  const { evaluation, otp, communication, sifting, end } = run
  const [tone, label] = end ? OUTCOMES[end.outcome] : []
  return (
    <section className="card">
      <h2>Proceso del protocolo · densidad {run.density}, repetición {run.simulation}</h2>
      <ol className="steps">
        {STEPS.map(([id, name], i) => {
          const reached = run[id] !== undefined && (id !== 'eve' && id !== 'bob' ? true : i <= current)
          const state = i === current ? 'now' : reached ? 'done' : ''
          return <li key={id} className={state}>{name}</li>
        })}
      </ol>
      {end && <p className={`badge ${tone}`}>{label}{end.error ? `: ${end.error}` : ''}</p>}
      <QubitTable run={run} />
      <p className="hint">Fondo azul: bases de Alice y Bob iguales (se conservan). Rojo: Bob obtuvo un bit distinto. “·”: Eve no interceptó.
        Eve muestra el resultado que registra el código, que no siempre es el estado que reenvía.</p>

      {sifting && (
        <dl className="keys">
          <dt>Clave filtrada de Alice</dt><dd>{sifting.alice_key.join('')}</dd>
          <dt>Clave filtrada de Bob</dt><dd>{sifting.bob_key.join('')}</dd>
          {otp && <><dt>Clave final (Alice / Bob)</dt><dd>{otp.alice_key.join('')} / {otp.bob_key.join('')}</dd></>}
          {communication && (
            <>
              <dt>Mensaje</dt><dd>{communication.message}</dd>
              <dt>Cifrado</dt><dd>{JSON.stringify(communication.encoded)}</dd>
              <dt>Descifrado</dt><dd>{JSON.stringify(communication.decoded)}</dd>
            </>
          )}
        </dl>
      )}
      {evaluation && (
        <div className="tiles">
          <div><span>QBER de la muestra</span><strong>{percent(evaluation.sample_ber)}</strong>
            <small>{evaluation.sample_differences} de {evaluation.sample_length} bits</small></div>
          <div><span>QBER de toda la clave</span><strong>{percent(evaluation.full_ber)}</strong>
            <small>{evaluation.full_differences} de {evaluation.full_length} bits (solo visible al simular)</small></div>
          <div><span>Densidad estimada</span><strong>{evaluation.estimated_density?.toFixed(2) ?? '—'}</strong>
            <small>real: {run.density}</small></div>
          <div><span>Tiempo</span><strong>{end ? `${end.seconds} s` : '…'}</strong></div>
        </div>
      )}
    </section>
  )
}
