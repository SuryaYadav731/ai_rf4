import React, { useEffect, useState } from 'react';
import { fetchEnvironment, fetchDiagnostics } from '../services/api';

interface EnvData {
    python: string;
    python_version: string;
    uhd_import: boolean;
    uhd_version: string;
    import_error: string | null;
    platform: string;
    path: string;
    pythonpath: string;
    virtual_env: string;
    radioconda: boolean;
}

interface DiagData {
    probe_success: boolean;
    probe_output: string;
    device_detected: boolean;
}

interface TelemetryData {
    backend_connected: boolean;
    sdr_state: string;
    usrp_connected: boolean;
    rx_stream_active: boolean;
    iq_samples_sec: number;
    frequency: number;
    gain: number;
    sample_rate: number;
    rx_overflows: number;
    iq_queue_size: number;
    fft_queue_size: number;
    cpu_usage: number;
    memory_usage: number;
    frames_processed: number;
}

const Diagnostics: React.FC = () => {
    const [env, setEnv] = useState<EnvData | null>(null);
    const [diag, setDiag] = useState<DiagData | null>(null);
    const [telemetry, setTelemetry] = useState<TelemetryData | null>(null);
    const [loading, setLoading] = useState(true);

    const loadData = async () => {
        try {
            const e = await fetchEnvironment();
            setEnv(e);
            const d = await fetchDiagnostics();
            setDiag(d);
        } catch (err) {
            console.error("Diagnostics load failed", err);
        } finally {
            setLoading(false);
        }
    };

    const loadTelemetry = async () => {
        try {
            const { fetchTelemetry } = await import('../services/api');
            const t = await fetchTelemetry();
            setTelemetry(t);
        } catch (err) {
            // Ignore for frequent polls
        }
    };

    useEffect(() => {
        loadData();
        const interval = setInterval(loadTelemetry, 1000);
        return () => clearInterval(interval);
    }, []);

    if (loading) {
        return <div style={{ color: '#fff', padding: 20 }}>Loading Diagnostics...</div>;
    }

    return (
        <div style={{ padding: 24, color: '#dceafe', fontFamily: 'Inter, sans-serif' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
                <h2 style={{ margin: 0, color: '#f2f6ff' }}>System Diagnostics</h2>
                <button 
                    onClick={loadData}
                    style={{ background: '#1c354d', color: '#fff', border: 'none', padding: '8px 16px', borderRadius: 4, cursor: 'pointer' }}
                >
                    Refresh
                </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
                {/* Environment Panel */}
                <div style={{ background: '#09121d', padding: 20, borderRadius: 8, border: '1px solid #1c354d' }}>
                    <h3 style={{ color: '#6ee7b7', margin: '0 0 16px 0', borderBottom: '1px solid #1c354d', paddingBottom: 8 }}>Python Environment</h3>
                    
                    <div style={{ display: 'grid', gridTemplateColumns: '140px 1fr', gap: '8px 12px', fontSize: 13, wordBreak: 'break-all' }}>
                        <div style={{ color: '#7da4d7' }}>Python Executable</div>
                        <div>{env?.python}</div>
                        
                        <div style={{ color: '#7da4d7' }}>Python Version</div>
                        <div>{env?.python_version}</div>

                        <div style={{ color: '#7da4d7' }}>Virtual Env</div>
                        <div>{env?.virtual_env || 'None'}</div>

                        <div style={{ color: '#7da4d7' }}>Radioconda</div>
                        <div>
                            {env?.radioconda 
                                ? <span style={{ color: '#6ee7b7' }}>Detected</span>
                                : <span style={{ color: '#f87171' }}>Not Detected (UHD Bindings likely missing)</span>
                            }
                        </div>

                        <div style={{ color: '#7da4d7' }}>UHD Module</div>
                        <div>
                            {env?.uhd_import 
                                ? <span style={{ color: '#6ee7b7' }}>Imported OK (v{env?.uhd_version})</span>
                                : <span style={{ color: '#f87171' }}>Import Failed</span>
                            }
                        </div>
                    </div>

                    {env?.import_error && (
                        <div style={{ marginTop: 16, background: '#3a0c0c', padding: 12, borderRadius: 4, border: '1px solid #6b1818' }}>
                            <div style={{ color: '#f87171', fontWeight: 'bold', marginBottom: 8, fontSize: 13 }}>UHD ImportError Traceback:</div>
                            <pre style={{ margin: 0, fontSize: 11, color: '#ffb3b3', whiteSpace: 'pre-wrap' }}>
                                {env.import_error}
                            </pre>
                        </div>
                    )}
                </div>

                {/* Hardware Panel */}
                <div style={{ background: '#09121d', padding: 20, borderRadius: 8, border: '1px solid #1c354d' }}>
                    <h3 style={{ color: '#6ee7b7', margin: '0 0 16px 0', borderBottom: '1px solid #1c354d', paddingBottom: 8 }}>Hardware Probe (Subprocess)</h3>
                    
                    <div style={{ marginBottom: 16 }}>
                        <div style={{ fontSize: 13, color: '#7da4d7', marginBottom: 4 }}>USRP Device (X310/UBX)</div>
                        <div>
                            {diag?.device_detected 
                                ? <span style={{ color: '#6ee7b7', fontWeight: 'bold' }}>Detected on Network</span>
                                : <span style={{ color: '#f87171', fontWeight: 'bold' }}>Not Found / Timeout</span>
                            }
                        </div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d', height: '300px', overflowY: 'auto' }}>
                        <pre style={{ margin: 0, fontSize: 11, color: '#a5b4fc', whiteSpace: 'pre-wrap' }}>
                            {diag?.probe_output}
                        </pre>
                    </div>
                </div>
            </div>

            {/* Telemetry Panel */}
            <div style={{ marginTop: 24, background: '#09121d', padding: 20, borderRadius: 8, border: '1px solid #1c354d' }}>
                <h3 style={{ color: '#6ee7b7', margin: '0 0 16px 0', borderBottom: '1px solid #1c354d', paddingBottom: 8 }}>Live Pipeline Telemetry</h3>
                
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16 }}>
                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>State</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: telemetry?.sdr_state === 'STREAMING' ? '#6ee7b7' : '#a5b4fc' }}>{telemetry?.sdr_state || 'UNKNOWN'}</div>
                    </div>
                    
                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>RX Stream Active</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: telemetry?.rx_stream_active ? '#6ee7b7' : '#f87171' }}>{telemetry?.rx_stream_active ? 'YES' : 'NO'}</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>IQ Samples/Sec</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: (telemetry?.iq_samples_sec || 0) > 0 ? '#6ee7b7' : '#f87171' }}>
                            {(telemetry?.iq_samples_sec || 0).toLocaleString()}
                        </div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>Frames Dispatched</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{(telemetry?.frames_processed || 0).toLocaleString()}</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>Frequency</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{((telemetry?.frequency || 0) / 1e6).toFixed(2)} MHz</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>Sample Rate</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{((telemetry?.sample_rate || 0) / 1e6).toFixed(2)} MHz</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>Gain</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{telemetry?.gain || 0} dB</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>RX Overflows</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: (telemetry?.rx_overflows || 0) > 0 ? '#fbbf24' : '#6ee7b7' }}>{telemetry?.rx_overflows || 0}</div>
                    </div>
                    
                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>IQ Queue</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{telemetry?.iq_queue_size || 0} / 50</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>FFT Queue</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{telemetry?.fft_queue_size || 0} / 50</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>CPU Usage</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{telemetry?.cpu_usage || 0}%</div>
                    </div>

                    <div style={{ background: '#000', padding: 12, borderRadius: 4, border: '1px solid #1c354d' }}>
                        <div style={{ fontSize: 11, color: '#7da4d7', textTransform: 'uppercase' }}>Memory Usage</div>
                        <div style={{ fontSize: 18, fontWeight: 'bold', color: '#a5b4fc' }}>{telemetry?.memory_usage || 0}%</div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Diagnostics;
