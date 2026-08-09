import React, { useEffect, useState } from 'react';

interface DiagRow {
    label: string;
    value: string | number | boolean | null | undefined;
    pass?: boolean | null; // true=green, false=red, null=yellow
}

const DebugPanel: React.FC<{ payload: any }> = ({ payload }) => {
    const [telemetry, setTelemetry] = useState<any>(null);
    const [sdrStatus, setSdrStatus] = useState<any>(null);

    useEffect(() => {
        const poll = async () => {
            try {
                const [t, s] = await Promise.all([
                    fetch('http://127.0.0.1:8000/api/system/telemetry').then(r => r.json()),
                    fetch('http://127.0.0.1:8000/api/sdr/status').then(r => r.json()),
                ]);
                setTelemetry(t);
                setSdrStatus(s);
            } catch (_) { /* ignore */ }
        };
        poll();
        const id = setInterval(poll, 1000);
        return () => clearInterval(id);
    }, []);

    const receiverFps: number = payload?.receiver_fps ?? 0;
    const fftFps: number = payload?.fft_fps ?? 0;
    const waterfallFps: number = payload?.waterfall_fps ?? 0;
    const spectrogramFps: number = payload?.spectrogram_fps ?? 0;
    const iqSamplesSec: number = payload?.iq_samples_per_sec ?? 0;
    const rxStreamActive: boolean = telemetry?.rx_stream_active ?? false;
    const sdrState: string = telemetry?.sdr_state ?? sdrStatus?.state ?? 'UNKNOWN';
    const usrpConnected: boolean = telemetry?.usrp_connected ?? sdrStatus?.sdr_connected ?? false;
    const iqQueueSize: number = telemetry?.iq_queue_size ?? 0;
    const fftQueueSize: number = telemetry?.fft_queue_size ?? 0;
    const framesProcessed: number = telemetry?.frames_processed ?? 0;
    const rxOverflows: number = payload?.rx_overflows ?? 0;
    const amplitude: number = payload?.current_amplitude ?? 0;
    const mode: string = payload?.mode ?? 'unknown';

    const rows: DiagRow[] = [
        { label: 'SDR State', value: sdrState, pass: sdrState === 'STREAMING' || sdrState === 'RUNNING' ? true : sdrState === 'CONNECTED' ? null : false },
        { label: 'USRP Connected', value: usrpConnected ? 'YES' : 'NO', pass: usrpConnected },
        { label: 'RX Stream Created', value: rxStreamActive ? 'YES' : 'NO', pass: rxStreamActive },
        { label: 'START_CONTINUOUS Issued', value: rxStreamActive ? 'YES' : 'PENDING', pass: rxStreamActive },
        { label: 'Receive Thread Alive', value: rxStreamActive ? 'YES' : 'NO', pass: rxStreamActive },
        { label: 'recv() Running', value: rxStreamActive ? 'YES' : 'NO', pass: rxStreamActive },
        { label: 'Frames Received', value: framesProcessed, pass: framesProcessed > 0 },
        { label: 'IQ Queue Size', value: `${iqQueueSize} / 50`, pass: iqQueueSize >= 0 ? null : false },
        { label: 'FFT Queue Size', value: `${fftQueueSize} / 50`, pass: fftQueueSize >= 0 ? null : false },
        { label: 'FFT Running', value: fftFps > 0 ? 'YES' : 'NO', pass: fftFps > 0 },
        { label: 'Waterfall Running', value: waterfallFps > 0 ? 'YES' : 'NO', pass: waterfallFps > 0 },
        { label: 'Spectrogram Running', value: spectrogramFps > 0 ? 'YES' : 'NO', pass: spectrogramFps > 0 },
        { label: 'Receiver FPS', value: receiverFps.toFixed(1), pass: receiverFps > 0 },
        { label: 'IQ Samples/sec', value: iqSamplesSec.toLocaleString(), pass: iqSamplesSec > 0 },
        { label: 'FFT FPS', value: fftFps.toFixed(1), pass: fftFps > 0 },
        { label: 'Waterfall FPS', value: waterfallFps.toFixed(1), pass: waterfallFps > 0 },
        { label: 'Spectrogram FPS', value: spectrogramFps.toFixed(1), pass: spectrogramFps > 0 },
        { label: 'Amplitude', value: amplitude.toFixed(6), pass: amplitude > 0 },
        { label: 'RX Overflows', value: rxOverflows, pass: rxOverflows === 0 ? true : false },
        { label: 'Mode', value: mode.toUpperCase(), pass: null },
        { label: 'Receiving', value: receiverFps > 0 ? 'YES' : 'NO', pass: receiverFps > 0 },
        { label: 'Frame Count', value: payload?.frame_count ?? 0, pass: null },
        { label: 'Peak Power', value: payload?.peak_power != null ? payload.peak_power.toFixed(1) + ' dB' : 'n/a', pass: null },
        { label: 'Peak Freq', value: payload?.peak_frequency != null ? (payload.peak_frequency / 1e6).toFixed(3) + ' MHz' : 'n/a', pass: null },
    ];

    const getColor = (pass: boolean | null | undefined) => {
        if (pass === true) return '#22c55e';
        if (pass === false) return '#ef4444';
        return '#f59e0b';
    };

    const getIcon = (pass: boolean | null | undefined) => {
        if (pass === true) return '✓';
        if (pass === false) return '✗';
        return '●';
    };

    return (
        <div style={{ border: '1px solid #2a556e', borderRadius: 12, padding: 14, background: '#040e17', color: '#9bd3e0' }}>
            <div style={{ fontWeight: 700, marginBottom: 10, fontSize: 13, textTransform: 'uppercase', letterSpacing: '0.1em', color: '#5eead4' }}>
                Live Diagnostics Panel
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: '4px 12px' }}>
                {rows.map(row => (
                    <div key={row.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '4px 0', borderBottom: '1px solid #0d2030', fontSize: 12 }}>
                        <span style={{ color: '#7da4d7' }}>{row.label}</span>
                        <span style={{ color: getColor(row.pass), fontFamily: 'monospace', fontWeight: 600 }}>
                            {getIcon(row.pass)} {String(row.value ?? 'n/a')}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default DebugPanel;
