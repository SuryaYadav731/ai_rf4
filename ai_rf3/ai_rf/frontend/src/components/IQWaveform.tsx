import React, { useRef, useEffect } from 'react';

interface IQWaveformProps {
    iqData?: { i: number; q: number }[];
}

const IQWaveform: React.FC<IQWaveformProps> = ({ iqData }) => {
    const canvasRef = useRef<HTMLCanvasElement>(null);

    useEffect(() => {
        if (!canvasRef.current) return;
        const ctx = canvasRef.current.getContext('2d');
        if (!ctx) return;

        const width = canvasRef.current.width;
        const height = canvasRef.current.height;
        const centerY = height / 2;

        ctx.clearRect(0, 0, width, height);

        // Draw grid
        ctx.strokeStyle = '#1c354d';
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (let i = 0; i < width; i += 50) {
            ctx.moveTo(i, 0); ctx.lineTo(i, height);
        }
        for (let i = 0; i < height; i += 25) {
            ctx.moveTo(0, i); ctx.lineTo(width, i);
        }
        ctx.stroke();

        ctx.strokeStyle = '#374151';
        ctx.beginPath();
        ctx.moveTo(0, centerY);
        ctx.lineTo(width, centerY);
        ctx.stroke();

        if (!iqData || iqData.length === 0) {
            ctx.fillStyle = '#ef4444';
            ctx.font = '14px monospace';
            ctx.fillText('NO IQ DATA', width / 2 - 40, centerY - 10);
            return;
        }

        const step = width / iqData.length;
        const scale = height / 2.5; // Assuming normalized -1 to +1

        // Draw I (Real)
        ctx.strokeStyle = '#3b82f6'; // Blue
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let j = 0; j < iqData.length; j++) {
            const x = j * step;
            const y = centerY - (iqData[j].i * scale);
            if (j === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.stroke();

        // Draw Q (Imag)
        ctx.strokeStyle = '#f59e0b'; // Orange
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let j = 0; j < iqData.length; j++) {
            const x = j * step;
            const y = centerY - (iqData[j].q * scale);
            if (j === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.stroke();

    }, [iqData]);

    return (
        <div style={{ background: 'rgba(6, 12, 22, 0.94)', border: '1px solid #18324d', borderRadius: 12, padding: 16 }}>
            <h3 style={{ margin: '0 0 12px 0', fontSize: 14, color: '#f2f6ff', textTransform: 'uppercase' }}>IQ Waveform (Real/Imag)</h3>
            <canvas ref={canvasRef} width={400} height={150} style={{ width: '100%', height: '150px', background: '#0a1622', borderRadius: 8, border: '1px solid #1c354d' }} />
            <div style={{ display: 'flex', gap: 16, marginTop: 8, fontSize: 12 }}>
                <span style={{ color: '#3b82f6' }}>■ Real (I)</span>
                <span style={{ color: '#f59e0b' }}>■ Imag (Q)</span>
            </div>
        </div>
    );
};

export default IQWaveform;
