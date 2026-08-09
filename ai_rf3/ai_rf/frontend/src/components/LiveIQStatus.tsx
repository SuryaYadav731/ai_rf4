import React from 'react';
import { StreamPayload } from '../types';

interface LiveIQStatusProps {
    payload: StreamPayload | null;
    isStarting?: boolean;
}

const LiveIQStatus: React.FC<LiveIQStatusProps> = ({ payload, isStarting }) => {
    // Check if we have data coming in
    const isReceiving = (payload?.receiver_fps || 0) > 0;
    const isConnected = payload?.state?.includes('LIVE') || payload?.state === 'CONNECTED' || payload?.state === 'STREAMING';

    const renderMetric = (label: string, value: string | number, highlight: boolean = false) => (
        <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid #1c354d' }}>
            <span style={{ color: '#7da4d7', fontSize: 13 }}>{label}</span>
            <span style={{ 
                color: highlight ? '#6ee7b7' : '#fff', 
                fontWeight: highlight ? 'bold' : 'normal',
                fontFamily: 'monospace',
                fontSize: 14
            }}>
                {value}
            </span>
        </div>
    );

    return (
        <div style={{ 
            background: 'rgba(6, 12, 22, 0.94)', 
            border: '1px solid #18324d', 
            borderRadius: 12, 
            padding: 16,
            height: '100%',
            display: 'flex',
            flexDirection: 'column'
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 16 }}>
                <div style={{ 
                    width: 12, 
                    height: 12, 
                    borderRadius: '50%', 
                    background: isReceiving ? '#22c55e' : (isConnected ? '#f59e0b' : '#ef4444'),
                    boxShadow: isReceiving ? '0 0 10px rgba(34, 197, 94, 0.5)' : 'none'
                }} />
                <h3 style={{ margin: 0, fontSize: 16, color: '#f2f6ff', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                    LIVE IQ STATUS
                </h3>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                {renderMetric("Device", payload?.source || "NI USRP X310")}
                {renderMetric("Receiving", isReceiving ? "YES" : (isStarting ? "STARTING..." : "NO"), isReceiving)}
                {renderMetric("Frame", payload?.iq_rate ? (payload?.dropped_frames || 0) + (payload?.iq_rate * 10) : 0)} 
                {renderMetric("IQ Samples/sec", (payload?.iq_rate || 0) * 4096)}
                {renderMetric("RX Throughput", `${payload?.rx_throughput_mb_s?.toFixed(2) || 0} MB/s`)}
                {renderMetric("Amplitude", payload?.current_amplitude?.toFixed(4) || "0.0000")}
                
                <div style={{ marginTop: 12 }}>
                    {renderMetric("DSP Engine", isReceiving ? "Running" : "Idle")}
                    {renderMetric("FFT Engine", (payload?.fft_fps || 0) > 0 ? "Running" : "Idle")}
                    {renderMetric("Waterfall", (payload?.waterfall_fps || 0) > 0 ? "Running" : "Idle")}
                    {renderMetric("Spectrogram", (payload?.spectrogram_fps || 0) > 0 ? "Running" : "Idle")}
                </div>
            </div>
        </div>
    );
};

export default LiveIQStatus;
