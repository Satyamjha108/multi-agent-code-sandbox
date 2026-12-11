import { useState } from 'react';

interface TraceEvent {
  node: string;
  status: string;
  detail: string;
  attempt: number;
}

export default function App() {
  const [task, setTask] = useState('Write a Python function to compute the 10th Fibonacci number and assert it equals 55.');
  const [requireApproval, setRequireApproval] = useState(false);
  const [events, setEvents] = useState<TraceEvent[]>([]);
  const [code, setCode] = useState('');
  const [running, setRunning] = useState(false);

  async function handleRun() {
    setRunning(true);
    setEvents([]);
    setCode('');
    try {
      const resp = await fetch('http://127.0.0.1:8000/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task, require_approval: requireApproval, approved: !requireApproval })
      });
      const data = await resp.json();
      setEvents(data.trace ?? []);
      setCode(data.code ?? '');
    } finally {
      setRunning(false);
    }
  }

  return (
    <main style={{ maxWidth: 880, margin: '2rem auto', fontFamily: 'system-ui, sans-serif', padding: '0 1rem' }}>
      <h1>Multi-Agent Code Sandbox</h1>
      <p>LangGraph Planner → Coder → Verifier with isolated execution &amp; stderr self-correction.</p>
      <textarea rows={3} style={{ width: '100%', padding: 10 }} value={task} onChange={(e) => setTask(e.target.value)} />
      <div style={{ display: 'flex', gap: 16, alignItems: 'center', margin: '12px 0' }}>
        <label>
          <input type="checkbox" checked={requireApproval} onChange={(e) => setRequireApproval(e.target.checked)} />
          {' '}Require Human Approval Gate
        </label>
        <button onClick={handleRun} disabled={running}>{running ? 'Running...' : 'Run Sandbox'}</button>
      </div>
      <h2>Agent Trace</h2>
      <ul>
        {events.map((ev, i) => (
          <li key={i}><strong>[{ev.node}]</strong> ({ev.status}) — {ev.detail}</li>
        ))}
      </ul>
      {code && (
        <>
          <h2>Generated Python</h2>
          <pre style={{ background: '#111827', color: '#e5e7eb', padding: 14, borderRadius: 8 }}>{code}</pre>
        </>
      )}
    </main>
  );
}
