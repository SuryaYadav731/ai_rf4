import React, { useEffect, useMemo, useState } from 'react';
import LivePanels from './components/LivePanels';
import ControlPanel from './components/ControlPanel';
import ConnectionDialog from './components/ConnectionDialog';
import Diagnostics from './components/Diagnostics';
import {
    clearBackend,
    fetchDeviceStatus,
    fetchDevices,
    fetchHealth,
    fetchStatus,
    pauseBackend,
    resetBackend,
    resumeBackend,
    saveFFT,
    saveIQ,
    saveSpectrogram,
    saveWaterfall,
    setDatasetMode,
    setDemoMode,
    setLiveMode,
    setSource,
    startBackend,
    startRecording,
    stopBackend,
    stopRecording,
    updateAntenna,
    updateBandwidth,
    updateFftSize,
    updateFrequency,
    updateGain,
    updateSampleRate,
    updateWindow,
} from './services/api';

const App: React.FC = () => {
    const [status, setStatus] = useState<any>({ status: 'loading' });
    const [health, setHealth] = useState<any>({});
    const [devices, setDevices] = useState<any>({});
    const [deviceStatus, setDeviceStatus] = useState<any>({});
    const [recording, setRecording] = useState(false);
    const [datasetEnabled, setDatasetEnabled] = useState(false);
    const [datasetLabel, setDatasetLabel] = useState('FM');
    const [mode, setMode] = useState<'demo' | 'live'>('demo');
    const [view, setView] = useState<'dashboard' | 'diagnostics'>('dashboard');
    const [message, setMessage] = useState('Awaiting telemetry');
    const [isStarting, setIsStarting] = useState(false);
    const [isConnectionDialogOpen, setIsConnectionDialogOpen] = useState(false);
    const [control, setControl] = useState({
        source: 'demo' as 'demo' | 'live',
        profile: 'single_tone',
        frequency: 433.92e6,
        sampleRate: 2e6,
        fftSize: 1024,
        window: 'hann',
        gain: 20,
        bandwidth: 'auto',
        antenna: 'Auto',
        running: false,
        paused: false,
    });

    const load = async () => {
        try {
            const [statusData, healthData, devicesData, deviceStatusData] = await Promise.all([fetchStatus(), fetchHealth(), fetchDevices(), fetchDeviceStatus()]);
            setStatus(statusData);
            setHealth(healthData);
            setDevices(devicesData);
            setDeviceStatus(deviceStatusData);
            setMode(deviceStatusData.mode === 'live' ? 'live' : 'demo');
            setControl((existing) => ({ ...existing, frequency: deviceStatusData.frequency || existing.frequency, sampleRate: deviceStatusData.sample_rate || existing.sampleRate, fftSize: deviceStatusData.fft_size || existing.fftSize, gain: deviceStatusData.gain || existing.gain, window: deviceStatusData.window || existing.window, bandwidth: deviceStatusData.bandwidth || existing.bandwidth, antenna: deviceStatusData.antenna || existing.antenna, running: Boolean(deviceStatusData.running), paused: Boolean(deviceStatusData.paused), source: deviceStatusData.mode === 'live' ? 'live' : 'demo' }));
            setRecording(Boolean(healthData.recording));
            if (deviceStatusData.running) {
                setIsStarting(false);
            }
        } catch (error) {
            setStatus({ status: 'error' });
            setMessage('Telemetry unavailable');
        }
    };

    useEffect(() => {
        void load();
        const interval = window.setInterval(() => void load(), 4000);
        return () => window.clearInterval(interval);
    }, []);

    const isConnected = deviceStatus.sdr_connected || deviceStatus.connected || mode === 'demo';
    const receiverStatus = status.status || 'idle';
    const currentSource = devices.source || deviceStatus.source || 'SignalGenerator';
    const connectionState: string = deviceStatus.connection_state || (mode === 'demo' ? 'DEMO_IDLE' : 'DISCONNECTED');

    // START button is enabled when:
    //  - Demo mode (always ready), OR
    //  - Live mode AND USRP is connected (sdr_manager.driver.connected == true)
    const canStart = mode !== 'live' || Boolean(deviceStatus.sdr_connected) || Boolean(deviceStatus.connected);

    const setModeAndRefresh = async (nextMode: 'demo' | 'live') => {
        if (nextMode === 'demo') {
            setMessage(`DEMO mode selected`);
            await setDemoMode();
            setMode('demo');
            setControl((existing) => ({ ...existing, source: 'demo' }));
            await load();
        } else {
            // Open dialog instead of connecting directly
            setIsConnectionDialogOpen(true);
        }
    };
    
    const executeLiveConnection = async (addr: string) => {
        setIsConnectionDialogOpen(false);
        setMessage(`LIVE mode selected: Connecting to ${addr}`);
        setMode('live');
        setControl((existing) => ({ ...existing, source: 'live' }));
        setDeviceStatus((prev: any) => ({ ...prev, connection_state: 'LIVE_CONNECTING' }));
        
        try {
            const api = await import('./services/api');
            
            // 1. Connect
            const connRes = await api.sdrConnect(addr);
            if (!connRes.success) {
                const errStr = (connRes.error || '').toLowerCase();
                if (errStr.includes('modulenotfounderror') || errStr.includes('importerror')) {
                    alert(`MISSING UHD PYTHON BINDINGS\n\nFailed to import 'uhd'.\nMake sure the backend is running under Radioconda, not standard Python.\n\nRaw Error:\n${connRes.error}`);
                } else if (errStr.includes('lookuperror') || errStr.includes('timeout')) {
                    alert(`DEVICE UNREACHABLE / NETWORK ISSUE\n\nThe NI USRP X310 at ${addr} could not be reached over the network or failed discovery.\n\nRaw Error:\n${connRes.error}`);
                } else if (errStr.includes('compat') || errStr.includes('fpga')) {
                    alert(`FPGA INCOMPATIBILITY\n\nThe UHD version on the host does not match the FPGA version on the USRP.\n\nRaw Error:\n${connRes.error}`);
                } else {
                    alert(`SDR CONNECTION FAILED\n\nError: ${connRes.error || 'Unknown Error'}`);
                }
                return;
            }
            
            
            // 2. Do NOT Start Pipeline automatically. Wait for operator to press START.
            // (Removed sdrStart from here to enforce explicit state machine)
            
        } catch (err) {
            alert(`SDR CONNECTION FAILED\n\nNetwork Request Failed: The backend server might be down.`);
        }
        await load();
    };

    const handleControlChange = async (field: string, value: any) => {
        setControl((existing) => ({ ...existing, [field]: value }));
        if (field === 'frequency') {
            await updateFrequency(Number(value));
        } else if (field === 'sampleRate') {
            await updateSampleRate(Number(value));
        } else if (field === 'gain') {
            await updateGain(Number(value));
        } else if (field === 'window') {
            await updateWindow(String(value));
        } else if (field === 'fftSize') {
            await updateFftSize(Number(value));
        } else if (field === 'bandwidth') {
            await updateBandwidth(String(value));
        } else if (field === 'antenna') {
            await updateAntenna(String(value));
        }
        await load();
    };

    const handleModeChange = async (modeValue: 'demo' | 'live') => {
        setControl((existing) => ({ ...existing, source: modeValue }));
        await setModeAndRefresh(modeValue);
    };

    const handleProfileChange = async (profile: string) => {
        setControl((existing) => ({ ...existing, profile }));
        await setSource({ source: mode, profile });
        await load();
    };

    const handleRetryConnection = async () => {
        if (mode === 'live') {
            setDeviceStatus((prev: any) => ({ ...prev, connection_state: 'LIVE_CONNECTING' }));
            try {
                const res = await setLiveMode();
                if (!res.success || !res.connected || !res.streaming) {
                    alert(`Unable to connect to NI USRP X310\nError: ${res.error || 'USRP not found'}`);
                }
            } catch (err) {
                alert(`Unable to connect to NI USRP X310\nNetwork Error`);
            }
            await load();
        }
    };

    const handleCommand = async (action: 'start' | 'stop' | 'pause' | 'resume' | 'clear' | 'reset') => {
        if (action === 'start') {
            console.log("[COMMAND] START issued");
            setIsStarting(true);

            if (mode === 'live') {
                try {
                    const api = await import('./services/api');
                    const startRes = await api.sdrStart();
                    if (!startRes.success) {
                        setIsStarting(false);
                        alert(`RUNTIME STREAMING ERROR\n\nFailed to start the RX stream.\n\nError: ${startRes.error || 'Internal Error'}`);
                    } else {
                        console.log("[COMMAND] sdrStart SUCCESS");
                    }
                } catch (err) {
                    setIsStarting(false);
                    alert(`RUNTIME STREAMING ERROR\n\nNetwork request failed.`);
                }
            } else {
                await startBackend();
            }
        } else if (action === 'stop') {
            setIsStarting(false);
            await stopBackend();
        } else if (action === 'pause') {
            await pauseBackend();
        } else if (action === 'resume') {
            await resumeBackend();
        } else if (action === 'clear') {
            await clearBackend();
        } else if (action === 'reset') {
            setIsStarting(false);
            await resetBackend();
        }
        setMessage(`${action.toUpperCase()} issued`);
        await load();
    };

    const handleRecording = async (next: boolean) => {
        if (next) {
            await startRecording();
            setRecording(true);
            setMessage('Recording started');
        } else {
            await stopRecording();
            setRecording(false);
            setMessage('Recording stopped');
        }
    };

    const handleDatasetRecording = async () => {
        const next = !datasetEnabled;
        import('./services/api').then(api => {
            api.triggerDatasetCapture(datasetLabel);
        });
        setMessage(`Triggered Dataset Capture for ${datasetLabel}`);
    };

    const handleSave = async (kind: 'fft' | 'waterfall' | 'spectrogram' | 'iq') => {
        if (kind === 'fft') {
            await saveFFT();
        } else if (kind === 'waterfall') {
            await saveWaterfall();
        } else if (kind === 'spectrogram') {
            await saveSpectrogram();
        } else {
            await saveIQ();
        }
        setMessage(`${kind.toUpperCase()} saved`);
    };

    return (
        <main style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #03070d 0%, #07131f 100%)', color: '#f2f6ff', fontFamily: 'Inter, sans-serif', padding: 24 }}>
            <header style={{ borderBottom: '1px solid #18324d', paddingBottom: 16, marginBottom: 20 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                        <div style={{ width: 48, height: 48, background: '#10253a', border: '1px solid #23415d', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', fontSize: 18, color: '#6ee7b7' }}>RF</div>
                        <div>
                            <div style={{ color: '#6ee7b7', fontSize: 12, letterSpacing: '0.24em', textTransform: 'uppercase' }}>AI_RF Military Intelligence Platform</div>
                            <h1 style={{ margin: '4px 0 0', fontSize: 24 }}>RF Signal Intelligence Dashboard</h1>
                        </div>
                    </div>
                    <div style={{ display: 'flex', gap: 16, alignItems: 'center', color: '#6ee7b7', fontSize: 14 }}>
                        <div style={{ padding: '6px 12px', background: '#0a1622', borderRadius: 6, border: '1px solid #1c354d' }}>{new Date().toLocaleTimeString()}</div>
                        <button onClick={() => setView(view === 'diagnostics' ? 'dashboard' : 'diagnostics')} style={{ background: view === 'diagnostics' ? '#1f9d68' : 'transparent', border: '1px solid #1c354d', padding: '6px 12px', borderRadius: 6, color: '#fff', cursor: 'pointer', textTransform: 'uppercase' }}>
                            {view === 'diagnostics' ? 'Back to Dashboard' : 'Diagnostics'}
                        </button>
                        <button style={{ background: 'transparent', border: 'none', color: '#6ee7b7', cursor: 'pointer', textTransform: 'uppercase' }}>Theme</button>
                        <button style={{ background: 'transparent', border: 'none', color: '#6ee7b7', cursor: 'pointer', textTransform: 'uppercase' }}>Settings</button>
                        <button style={{ background: 'transparent', border: 'none', color: '#6ee7b7', cursor: 'pointer', textTransform: 'uppercase' }}>User Menu</button>
                    </div>
                </div>
            </header>

            {view === 'diagnostics' ? (
                <Diagnostics />
            ) : (
                <>
                    <section style={{ marginTop: 20, display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center' }}>
                <button onClick={() => void handleRecording(!recording)} style={{ background: recording ? '#b45309' : '#15324b', color: '#fff', border: '1px solid #356685', borderRadius: 8, padding: '10px 14px', cursor: 'pointer' }}>{recording ? 'STOP RECORDING' : 'START RECORDING'}</button>
                <label style={{ display: 'flex', gap: 8, alignItems: 'center', color: '#dceafe' }}>
                    <span>Dataset Label</span>
                    <select value={datasetLabel} onChange={(event) => setDatasetLabel(event.target.value)} style={{ background: '#09121d', color: '#fff', border: '1px solid #23415d', borderRadius: 8, padding: '8px 10px' }}>
                        {['FM', 'Bluetooth', 'WiFi', 'Drone', 'Unknown'].map((value) => <option key={value} value={value}>{value}</option>)}
                    </select>
                </label>
                <button onClick={() => void handleDatasetRecording()} style={{ background: datasetEnabled ? '#1f9d68' : '#10253a', color: '#fff', border: '1px solid #2a6f4f', borderRadius: 8, padding: '10px 14px', cursor: 'pointer' }}>{datasetEnabled ? 'DATASET RECORDING ON' : 'DATASET RECORDING'}</button>
            </section>

            <div style={{ display: 'grid', gridTemplateColumns: '350px 1fr', gap: 16, marginTop: 18 }}>
                <ControlPanel control={control} deviceStatus={deviceStatus} isConnected={isConnected} receiverStatus={receiverStatus} currentSource={currentSource} connectionState={connectionState} onModeChange={handleModeChange} onProfileChange={handleProfileChange} onControlChange={handleControlChange} onCommand={handleCommand} canStart={canStart} />
                <LivePanels isStarting={isStarting} isOffline={status.status === 'error'} pipelineRunning={health.pipeline_running === true || health.rx_stream_active === true} connectionState={connectionState} onRetryConnection={handleRetryConnection} />
            </div>

            <section style={{ marginTop: 18, display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))' }}>
                {['fft', 'waterfall', 'spectrogram', 'iq'].map((kind) => (
                    <button key={kind} onClick={() => void handleSave(kind as any)} style={{ border: '1px solid #23415d', borderRadius: 10, padding: 12, background: '#09121d', color: '#fff', textTransform: 'uppercase' }}>{`Save ${kind}`}</button>
                ))}
            </section>


            <section style={{ marginTop: 24, border: '1px solid #18324d', borderRadius: 16, padding: 18, background: 'rgba(6,12,22,0.94)' }}>
                <div style={{ color: '#6ee7b7', fontSize: 12, letterSpacing: '0.2em', textTransform: 'uppercase' }}>Command Status</div>
                <div style={{ marginTop: 8, color: '#dceafe' }}>{message}</div>
                <div style={{ marginTop: 16, color: '#7da4d7' }}>The dashboard now supports source switching, recording, dataset capture, and save actions while preserving the existing API contracts.</div>
            </section>
            
            <ConnectionDialog 
                isOpen={isConnectionDialogOpen}
                onClose={() => setIsConnectionDialogOpen(false)}
                onConnect={executeLiveConnection}
            />
                </>
            )}
        </main>
    );
};

export default App;
