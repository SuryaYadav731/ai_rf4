import React, { useState } from 'react';
import { sdrInfo } from '../services/api';

interface ConnectionDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onConnect: (addr: string) => void;
}

const ConnectionDialog: React.FC<ConnectionDialogProps> = ({ isOpen, onClose, onConnect }) => {
    const [addr, setAddr] = useState('192.168.40.2');
    const [testing, setTesting] = useState(false);
    const [testResult, setTestResult] = useState<any>(null);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    if (!isOpen) return null;

    const handleTest = async () => {
        setTesting(true);
        setTestResult(null);
        setErrorMsg(null);
        try {
            const res = await sdrInfo(addr);
            if (res.success) {
                setTestResult(res);
            } else {
                setErrorMsg(res.error || 'Connection Failed');
            }
        } catch (err) {
            setErrorMsg('Network Error: Unable to reach backend');
        } finally {
            setTesting(false);
        }
    };

    const handleConnect = () => {
        onConnect(addr);
    };

    return (
        <div style={{
            position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.85)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
            fontFamily: 'Inter, sans-serif'
        }}>
            <div style={{
                background: '#09121d', border: '1px solid #1c354d', borderRadius: 12, padding: 24, width: 480,
                boxShadow: '0 8px 32px rgba(0,0,0,0.5)'
            }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
                    <h2 style={{ margin: 0, fontSize: 18, color: '#f2f6ff', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Live Device Connection</h2>
                    <button onClick={onClose} style={{ background: 'transparent', border: 'none', color: '#7da4d7', cursor: 'pointer', fontSize: 20 }}>&times;</button>
                </div>

                <div style={{ marginBottom: 20 }}>
                    <label style={{ display: 'block', fontSize: 12, textTransform: 'uppercase', color: '#7da4d7', marginBottom: 8 }}>IP Address</label>
                    <input 
                        type="text" 
                        value={addr} 
                        onChange={e => setAddr(e.target.value)}
                        style={{
                            width: '100%', boxSizing: 'border-box', background: '#0a1622', border: '1px solid #23415d',
                            color: '#fff', padding: '10px 12px', borderRadius: 6, fontSize: 16
                        }}
                    />
                </div>

                <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
                    <button 
                        onClick={handleTest} 
                        disabled={testing}
                        style={{
                            flex: 1, padding: '10px', background: '#10253a', border: '1px solid #2a6f4f',
                            color: '#6ee7b7', borderRadius: 6, cursor: testing ? 'not-allowed' : 'pointer', textTransform: 'uppercase', fontSize: 13
                        }}
                    >
                        {testing ? 'Testing...' : 'Test Connection'}
                    </button>
                    <button 
                        onClick={handleConnect}
                        style={{
                            flex: 1, padding: '10px', background: '#1f9d68', border: '1px solid #2a6f4f',
                            color: '#fff', borderRadius: 6, cursor: 'pointer', textTransform: 'uppercase', fontSize: 13, fontWeight: 'bold'
                        }}
                    >
                        Connect
                    </button>
                </div>

                {testResult && (
                    <div style={{ background: '#0a1622', padding: 16, borderRadius: 8, border: '1px solid #1c354d' }}>
                        <div style={{ color: '#6ee7b7', fontWeight: 'bold', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
                            <span style={{ fontSize: 16 }}>✓</span> Device Found
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px 16px', fontSize: 13, color: '#dceafe' }}>
                            <div style={{ color: '#7da4d7' }}>Motherboard</div><div>{testResult.motherboard || 'Unknown'}</div>
                            <div style={{ color: '#7da4d7' }}>FPGA</div><div>{testResult.fpga_version || 'Unknown'}</div>
                            <div style={{ color: '#7da4d7' }}>RX Channels</div><div>{testResult.rx_channels || '0'}</div>
                            <div style={{ color: '#7da4d7' }}>TX Channels</div><div>{testResult.tx_channels || '0'}</div>
                        </div>
                    </div>
                )}

                {errorMsg && (
                    <div style={{ background: '#3a0c0c', padding: 16, borderRadius: 8, border: '1px solid #6b1818', color: '#ffb3b3', fontSize: 13, lineHeight: '1.5' }}>
                        <div style={{ fontWeight: 'bold', marginBottom: 4 }}>Connection Failed</div>
                        <div style={{ wordBreak: 'break-all' }}>{errorMsg}</div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ConnectionDialog;
