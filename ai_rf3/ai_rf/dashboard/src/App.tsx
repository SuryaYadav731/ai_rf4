import React from 'react';

const App: React.FC = () => {
    return (
        <main style={{ minHeight: '100vh', background: '#05070c', color: '#f5f7ff', fontFamily: 'Inter, sans-serif', padding: 24 }}>
            <h1 style={{ fontSize: 32, marginBottom: 12 }}>AI_RF Military Dashboard</h1>
            <p style={{ color: '#8aa0c6', maxWidth: 900 }}>
                Live spectrum, waterfall, spectrogram, recording controls, and AI classification will stream here from the FastAPI backend.
            </p>
            <section style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 16, marginTop: 24 }}>
                {['Spectrum Analyzer', 'Waterfall', 'Spectrogram', 'Constellation', 'Signal List', 'Threat Panel'].map((panel) => (
                    <div key={panel} style={{ border: '1px solid #20304d', borderRadius: 12, padding: 16, background: '#0f1626' }}>
                        <strong>{panel}</strong>
                        <div style={{ color: '#8aa0c6', marginTop: 8 }}>Ready for live telemetry.</div>
                    </div>
                ))}
            </section>
        </main>
    );
};

export default App;
