import React from 'react';

type ControlPanelProps = {
    control: {
        source: 'demo' | 'live';
        profile: string;
        frequency: number;
        sampleRate: number;
        fftSize: number;
        window: string;
        gain: number;
        bandwidth: string;
        antenna: string;
        running: boolean;
        paused: boolean;
    };
    deviceStatus: any;
    onModeChange: (mode: 'demo' | 'live') => void;
    onProfileChange: (profile: string) => void;
    onControlChange: (field: string, value: any) => void;
    onCommand: (action: 'start' | 'stop' | 'pause' | 'resume' | 'clear' | 'reset') => void;
    canStart: boolean;
    isConnected?: boolean;
    receiverStatus?: string;
    currentSource?: string;
    connectionState?: string;
};

const ControlPanel: React.FC<ControlPanelProps> = ({ control, deviceStatus, onModeChange, onProfileChange, onControlChange, onCommand, canStart, isConnected, receiverStatus, currentSource, connectionState }) => {
    const frequencyUnits = ['Hz', 'kHz', 'MHz', 'GHz'];

    return (
        <section style={{ border: '1px solid #18324d', borderRadius: 16, padding: 18, background: 'rgba(6,12,22,0.94)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
                <div>
                    <div style={{ color: '#6ee7b7', fontSize: 12, letterSpacing: '0.2em', textTransform: 'uppercase' }}>SDR Control Panel</div>
                    <h2 style={{ margin: '4px 0 0', fontSize: 22 }}>Runtime RF Configuration</h2>
                </div>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                    <div style={{ fontSize: 12, textTransform: 'uppercase', color: '#7da4d7', marginRight: 8 }}>Mode Select:</div>
                    <button disabled={connectionState === 'LIVE_CONNECTING'} onClick={() => onModeChange('demo')} style={{ padding: '8px 12px', borderRadius: 8, border: '1px solid #2a6f4f', background: control.source === 'demo' ? '#1f9d68' : '#10253a', color: connectionState === 'LIVE_CONNECTING' ? '#5b728d' : '#fff', cursor: connectionState === 'LIVE_CONNECTING' ? 'not-allowed' : 'pointer' }}>DEMO</button>
                    <button onClick={() => onModeChange('live')} style={{ padding: '8px 12px', borderRadius: 8, border: '1px solid #2a6f4f', background: control.source === 'live' ? '#1f9d68' : '#10253a', color: '#fff', cursor: 'pointer' }}>LIVE</button>
                </div>
            </div>

            <div style={{ marginTop: 16, padding: 12, background: '#09121d', borderRadius: 8, border: '1px solid #23415d', display: 'flex', gap: 16, flexWrap: 'wrap', alignItems: 'center', fontSize: 13, color: '#dceafe' }}>
                <div style={{ color: '#6ee7b7', fontWeight: 'bold' }}>Device Status</div>
                <div>Source: <strong style={{ color: '#fff' }}>{currentSource}</strong></div>
                <div>Mode: <strong style={{ color: '#fff' }}>{control.source.toUpperCase()}</strong></div>
                <div>State: <strong style={{ color: connectionState === 'LIVE_ERROR' ? '#ef4444' : connectionState?.includes('CONNECTED') || connectionState?.includes('STREAMING') ? '#10b981' : '#f59e0b' }}>{connectionState}</strong></div>
                <div>Connection: <strong style={{ color: isConnected ? '#6ee7b7' : '#ef4444' }}>{isConnected ? 'CONNECTED' : 'DISCONNECTED'}</strong></div>
                <div>Receiver: <strong style={{ color: receiverStatus === 'running' ? '#6ee7b7' : '#f59e0b', textTransform: 'uppercase' }}>{receiverStatus}</strong></div>
                <div>Frequency: <strong style={{ color: '#fff' }}>{(control.frequency / 1e6).toFixed(2)} MHz</strong></div>
                <div>Sample Rate: <strong style={{ color: '#fff' }}>{(control.sampleRate / 1e6).toFixed(2)} MS/s</strong></div>
                <div>Gain: <strong style={{ color: '#fff' }}>{control.gain} dB</strong></div>
                <div>Bandwidth: <strong style={{ color: '#fff' }}>{control.bandwidth}</strong></div>
                <div>FFT Size: <strong style={{ color: '#fff' }}>{control.fftSize}</strong></div>
                <div>Window: <strong style={{ color: '#fff', textTransform: 'capitalize' }}>{control.window}</strong></div>
                <div>Profile: <strong style={{ color: '#fff', textTransform: 'capitalize' }}>{control.profile}</strong></div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 14, marginTop: 16 }}>
                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>Frequency</div>
                    <div style={{ display: 'flex', gap: 8 }}>
                        <input type="number" value={control.frequency} step="1000" onChange={(event) => onControlChange('frequency', Number(event.target.value))} style={{ flex: 1, padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }} />
                        <select value="MHz" onChange={() => undefined} style={{ padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                            {frequencyUnits.map((unit) => <option key={unit} value={unit}>{unit}</option>)}
                        </select>
                    </div>
                </label>

                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>Sample Rate</div>
                    <select value={control.sampleRate} onChange={(event) => onControlChange('sampleRate', Number(event.target.value))} style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                        {[250e3, 500e3, 1e6, 2e6, 5e6, 10e6, 20e6].map((value) => <option key={value} value={value}>{`${value / 1e6} MS/s`}</option>)}
                    </select>
                </label>

                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>FFT Size</div>
                    <select value={control.fftSize} onChange={(event) => onControlChange('fftSize', Number(event.target.value))} style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                        {[512, 1024, 2048, 4096, 8192, 16384].map((value) => <option key={value} value={value}>{value}</option>)}
                    </select>
                </label>

                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>Window</div>
                    <select value={control.window} onChange={(event) => onControlChange('window', event.target.value)} style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                        {['rectangular', 'hann', 'hamming', 'blackman', 'blackman-harris', 'flat_top', 'kaiser'].map((value) => <option key={value} value={value}>{value}</option>)}
                    </select>
                </label>

                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>Gain {control.gain} dB</div>
                    <input type="range" min="0" max="76" value={control.gain} onChange={(event) => onControlChange('gain', Number(event.target.value))} style={{ width: '100%' }} />
                </label>

                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>Bandwidth</div>
                    <select value={control.bandwidth} onChange={(event) => onControlChange('bandwidth', event.target.value)} style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                        {['auto', '1 MHz', '2 MHz', '5 MHz', '10 MHz', '20 MHz'].map((value) => <option key={value} value={value}>{value}</option>)}
                    </select>
                </label>

                <label style={{ color: '#dceafe', fontSize: 13, opacity: control.source === 'live' ? 0.5 : 1 }}>
                    <div style={{ marginBottom: 6 }}>Signal Profile</div>
                    <select disabled={control.source === 'live'} value={control.profile} onChange={(event) => onProfileChange(event.target.value)} style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                        {['single_tone', 'multi_tone', 'noise', 'fm', 'am', 'bluetooth', 'wifi', 'drone', 'lora', 'adsb', 'ais', 'unknown'].map((value) => <option key={value} value={value}>{value}</option>)}
                    </select>
                </label>

                <label style={{ color: '#dceafe', fontSize: 13 }}>
                    <div style={{ marginBottom: 6 }}>Antenna</div>
                    <select value={control.antenna} onChange={(event) => onControlChange('antenna', event.target.value)} style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #23415d', background: '#09121d', color: '#fff' }}>
                        {['RX1', 'RX2', 'TX/RX', 'Auto'].map((value) => <option key={value} value={value}>{value}</option>)}
                    </select>
                </label>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 16 }}>
                {['start', 'stop', 'pause', 'resume', 'clear', 'reset'].map((value) => {
                    const disabled = value === 'start' && !canStart;
                    return (
                        <button key={value} onClick={() => onCommand(value as any)} disabled={disabled} style={{ padding: '10px 12px', borderRadius: 8, border: '1px solid #23415d', background: disabled ? '#0b1724' : '#0f2136', color: disabled ? '#5b728d' : '#fff', textTransform: 'uppercase', cursor: disabled ? 'not-allowed' : 'pointer' }}>{value}</button>
                    );
                })}
            </div>
        </section>
    );
};

export default ControlPanel;
