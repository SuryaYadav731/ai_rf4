import React, { useEffect, useMemo, useState } from 'react';
import Spectrum from './Spectrum';
import Waterfall from './Waterfall';
import Spectrogram from './Spectrogram';
import FFTToolbar from './FFTToolbar';
import DebugPanel from './DebugPanel';
import LiveIQStatus from './LiveIQStatus';
import IQWaveform from './IQWaveform';
import Constellation from './Constellation';

type StreamPayload = {
    type?: string;
    timestamp?: string | null;
    center_frequency?: number | null;
    sample_rate?: number | null;
    fft_size?: number;
    spectrum_db?: number[];
    waterfall_row?: number[];
    spectrogram_frame?: number[];
    peak_frequency?: number;
    peak_power?: number;
    frame_count?: number;
    dropped_frames?: number;
    dropped_iq_buffers?: number;
    rx_overflows?: number;
    rx_timeouts?: number;
    iq_samples_per_sec?: number;
    iq_buffer_size?: number;
    running?: boolean;
    mode?: string;
    state?: string;
    source?: string;
    recording?: boolean;
    queue_sizes?: string;
    receiver_fps?: number;
    fft_fps?: number;
    waterfall_fps?: number;
    spectrogram_fps?: number;
    websocket_fps?: number;
    frontend_fps?: number;
    signal_generator_fps?: number;
    cpu_usage?: number;
    memory_usage?: number;
    processing_time?: number;
    noise_floor?: number;
    average?: number;
    max_hold?: number[];
    connection_state?: string;
    connection?: string;
    device_status?: string;
    current_amplitude?: number;
    rx_throughput_mb_s?: number;
    iq?: { i: number; q: number }[];
    iq_rate?: number;
    frequencies?: number[];
};

function useStream(path: string, shouldConnect: boolean = true) {
    const [payload, setPayload] = useState<StreamPayload | null>(null);
    const [wsStatus, setWsStatus] = useState<'Connecting...' | 'Connected' | 'Disconnected' | 'Waiting'>('Waiting');

    useEffect(() => {
        const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
        const host = window.location.hostname === 'localhost' ? '127.0.0.1' : (window.location.hostname || '127.0.0.1');
        let socket: WebSocket | null = null;
        let retryTimer: number | undefined;
        let closed = false;

        const connect = () => {
            if (closed || !shouldConnect) return;
            setWsStatus('Connecting...');
            socket = new WebSocket(`${protocol}://${host}:8000${path}`);
            socket.onopen = () => {
                setWsStatus('Connected');
                console.log(`Connected ${path}`);
            };
            socket.onmessage = (event) => {
                try {
                    setPayload(JSON.parse(event.data));
                } catch (error) {
                    console.error('WebSocket parse error', error);
                }
            };
            socket.onclose = () => {
                setWsStatus('Disconnected');
                if (!closed) {
                    retryTimer = window.setTimeout(connect, 2000);
                }
            };
            socket.onerror = () => {
                socket?.close();
            };
        };

        if (shouldConnect) {
            connect();
        } else {
            setWsStatus('Waiting');
            if (socket) {
                socket.close();
                socket = null;
            }
            if (retryTimer) window.clearTimeout(retryTimer);
        }

        return () => {
            closed = true;
            if (retryTimer) window.clearTimeout(retryTimer);
            socket?.close();
        };
    }, [path, shouldConnect]);

    return { payload, wsStatus };
}

function useHistoryBuffer(newRow: number[] | undefined, maxSize: number = 500) {
    const [history, setHistory] = useState<number[][]>([]);
    
    useEffect(() => {
        if (newRow && newRow.length > 0) {
            setHistory(prev => [newRow, ...prev].slice(0, maxSize));
        }
    }, [newRow, maxSize]);
    
    // Clear history when clear command runs (optional, but robust)
    useEffect(() => {
        const handleClear = () => setHistory([]);
        window.addEventListener('clear-buffers', handleClear);
        return () => window.removeEventListener('clear-buffers', handleClear);
    }, []);

    return history;
}

function FFTPlot({ payload, palette }: { payload: StreamPayload | null; palette: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet' }) {
    const spectrum = payload?.spectrum_db ?? [];
    const centerFrequency = payload?.center_frequency ?? 433.92e6;
    const sampleRate = payload?.sample_rate ?? 2e6;
    const peakPower = payload?.peak_power ?? 0;
    const peakFrequency = payload?.peak_frequency ?? centerFrequency;
    const noiseFloor = payload?.noise_floor ?? -120;
    const average = payload?.average ?? noiseFloor;

    return (
        <Spectrum
            data={spectrum}
            frequencies={payload?.frequencies ?? []}
            centerFrequency={centerFrequency}
            sampleRate={sampleRate}
            peakFrequency={peakFrequency}
            peakPower={peakPower}
            noiseFloor={noiseFloor}
            average={average}
            maxHold={payload?.max_hold}
        />
    );
}

function WaterfallPanel({ payload, palette }: { payload: StreamPayload | null; palette: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet' }) {
    const waterfallRows = useHistoryBuffer(payload?.waterfall_row, 500);
    return <Waterfall rows={waterfallRows} palette={palette} />;
}

function SpectrogramPanel({ payload, palette }: { payload: StreamPayload | null; palette: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet' }) {
    const spectrogramRows = useHistoryBuffer(payload?.spectrogram_frame, 500);
    return <Spectrogram data={spectrogramRows} palette={palette} />;
}

function PipelineMonitor({ payload, isStarting }: { payload: StreamPayload | null; isStarting?: boolean }) {
    const stats = [
        { label: 'Receiver FPS', value: payload?.receiver_fps ?? 0 },
        { label: 'IQ Samples/sec', value: payload?.iq_samples_per_sec ?? 0 },
        { label: 'FFT FPS', value: payload?.fft_fps ?? 0 },
        { label: 'Waterfall FPS', value: payload?.waterfall_fps ?? 0 },
        { label: 'Spectrogram FPS', value: payload?.spectrogram_fps ?? 0 },
        { label: 'Dropped Frames', value: payload?.dropped_frames ?? 0 },
        { label: 'Dropped IQ Buffers', value: payload?.dropped_iq_buffers ?? 0 },
        { label: 'RX Overflow', value: payload?.rx_overflows ?? 0 },
        { label: 'RX Timeout', value: payload?.rx_timeouts ?? 0 },
        { label: 'Queue Depth', value: payload?.queue_sizes || '0/0/0/0' },
        { label: 'DSP Latency', value: payload?.processing_time !== undefined ? `${payload.processing_time} ms` : '0 ms' },
        { label: 'WebSocket FPS', value: payload?.websocket_fps ?? 0 },
        { label: 'Frontend FPS', value: payload?.frontend_fps ?? 60 },
        { label: 'CPU Usage', value: payload?.cpu_usage !== undefined ? `${payload.cpu_usage}%` : 'n/a' },
        { label: 'Memory Usage', value: payload?.memory_usage !== undefined ? `${payload.memory_usage}%` : 'n/a' },
    ];

    const isRunning = payload?.running;
    const titleText = isRunning ? 'Running' : (isStarting ? 'Pipeline Starting...' : 'Live Pipeline Monitor');

    return (
        <div style={{ marginTop: 20 }}>
            <div style={{ marginBottom: 10, color: '#5eead4', fontWeight: 700 }}>
                {titleText}
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12 }}>
                {stats.map((entry) => (
                    <div key={entry.label} style={{ background: '#07141f', borderRadius: 8, padding: 12, border: '1px solid #1e3a4e' }}>
                        <div style={{ color: '#7198b9', fontSize: 11, textTransform: 'uppercase' }}>{entry.label}</div>
                        <div style={{ marginTop: 6, fontSize: 16, fontWeight: 700 }}>{entry.value}</div>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default function LivePanels({ isStarting, isOffline, pipelineRunning, connectionState, onRetryConnection }: { isStarting?: boolean; isOffline?: boolean; pipelineRunning?: boolean; connectionState?: string; onRetryConnection?: () => void }) {
    // System/status WebSocket always connects so we get telemetry and state updates.
    // Data streams (fft, waterfall, spectrogram, iq) connect once pipeline is running.
    const systemStream = useStream('/ws/system', true);
    const statusStream = useStream('/ws/status', true);
    const fftStream = useStream('/ws/fft', pipelineRunning);
    const waterfallStream = useStream('/ws/waterfall', pipelineRunning);
    const spectrogramStream = useStream('/ws/spectrogram', pipelineRunning);
    const iqStream = useStream('/ws/iq', pipelineRunning);
    
    const fft = fftStream.payload;
    const waterfall = waterfallStream.payload;
    const spectrogram = spectrogramStream.payload;
    const iq = iqStream.payload;

    React.useEffect(() => {
        if (fft?.spectrum_db) {
            console.log(`[STAGE 11 TRACE] FFT Received | Frame ID: ${fft.frame_count || '?'} | Timestamp: ${fft.timestamp || '?'}`);
        }
    }, [fft]);

    React.useEffect(() => {
        if (waterfall?.waterfall_row) {
            console.log(`[STAGE 11 TRACE] Waterfall Received | Frame ID: ${waterfall.frame_count || '?'} | Timestamp: ${waterfall.timestamp || '?'}`);
        }
    }, [waterfall]);

    React.useEffect(() => {
        if (spectrogram?.spectrogram_frame) {
            console.log(`[STAGE 11 TRACE] Spectrogram Received | Frame ID: ${spectrogram.frame_count || '?'} | Timestamp: ${spectrogram.timestamp || '?'}`);
        }
    }, [spectrogram]);
    const status = statusStream.payload;
    const system = systemStream.payload;
    
    const [palette, setPalette] = useState<'turbo' | 'inferno' | 'viridis' | 'military' | 'jet'>('military');

    const combined = useMemo(() => ({
        ...fft,
        ...waterfall,
        ...spectrogram,
        ...status,
        ...system,
    }), [fft, waterfall, spectrogram, status, system]);

    const hasLiveData = Boolean(combined?.spectrum_db?.length || combined?.waterfall_row?.length || combined?.spectrogram_frame?.length);
    const state = connectionState || combined?.connection_state || combined?.state || 'DEMO_IDLE';
    const isConnecting = state === 'LIVE_CONNECTING';
    const isError = state === 'LIVE_ERROR';
    // Only show "waiting" overlay when actually connecting/errored — not when streaming
    const isStreaming = state === 'LIVE_STREAMING' || combined?.running === true;
    const isWaiting = !isStreaming && !hasLiveData && (isConnecting || isError);
    const wsConnected = systemStream.wsStatus === 'Connected';

    return (
        <div style={{ display: 'grid', gap: 16, marginTop: 20 }}>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: -10 }}>
                <div style={{ width: 10, height: 10, borderRadius: '50%', background: wsConnected ? '#10b981' : '#f59e0b' }} />
                <span style={{ fontSize: 13, color: '#dceafe', fontWeight: 600 }}>
                    {isWaiting ? 'Waiting for Device' : systemStream.wsStatus}
                </span>
            </div>
            
            {/* Live IQ Panel Section */}
            {!isError && (
                <div style={{ display: 'grid', gridTemplateColumns: 'minmax(280px, 1fr) minmax(400px, 2fr) minmax(200px, 1fr)', gap: 16, marginBottom: 16 }}>
                    <LiveIQStatus payload={combined} isStarting={isStarting} />
                    <IQWaveform iqData={iq?.iq} />
                    <Constellation iqData={iq?.iq} />
                </div>
            )}
            
            <PipelineMonitor payload={combined} isStarting={isStarting} />
            <DebugPanel payload={combined} />
            <FFTToolbar palette={palette} onPaletteChange={setPalette} />
            
            {(!hasLiveData || isWaiting) && (
                <div style={{ border: '1px solid #1e3a4e', borderRadius: 12, padding: 16, background: '#06101c', color: '#dceafe' }}>
                    <div style={{ fontWeight: 700, color: isError ? '#ef4444' : '#5eead4' }}>
                        {isError ? 'USRP Connection Error' : isConnecting ? 'Connecting to NI USRP X310...' : 'Awaiting Data…'}
                    </div>
                    <div style={{ marginTop: 6, color: '#8fb3cf' }}>
                        {isError ? (
                            <div>
                                <p style={{ color: '#fca5a5' }}>Unable to connect to NI USRP X310 at 192.168.40.2.</p>
                                <button onClick={onRetryConnection} style={{ marginTop: 8, padding: '8px 16px', background: '#991b1b', color: '#fff', border: 'none', borderRadius: 6, cursor: 'pointer' }}>Retry Connection</button>
                            </div>
                        ) : isConnecting ? 'Establishing connection with device at 192.168.40.2. Please wait...' 
                          : 'No IQ data is available yet. Start the pipeline or connect the live device to populate the views.'}
                    </div>
                </div>
            )}
            
            {!isWaiting && !isError && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 24, marginTop: 16 }}>
                <div style={{ minHeight: 400 }}>
                    <FFTPlot payload={combined} palette={palette} />
                </div>
                <div style={{ minHeight: 400 }}>
                    <WaterfallPanel payload={combined} palette={palette} />
                </div>
                <div style={{ minHeight: 400 }}>
                    <SpectrogramPanel payload={combined} palette={palette} />
                </div>
            </div>
            )}
        </div>
    );
}
