import React, { useEffect, useMemo, useRef } from 'react';
import ColorBar from './ColorBar';

type SpectrogramProps = {
    data: number[][];
    palette?: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet';
};

const Spectrogram: React.FC<SpectrogramProps> = ({ data, palette = 'military' }) => {
    const canvasRef = useRef<HTMLCanvasElement | null>(null);
    const width = 760;
    const height = 280;

    const rows = useMemo(() => data.slice(-140), [data]);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) {
            return;
        }
        const ctx = canvas.getContext('2d');
        if (!ctx) {
            return;
        }
        ctx.clearRect(0, 0, width, height);
        ctx.fillStyle = '#030712';
        ctx.fillRect(0, 0, width, height);
        if (!rows.length) {
            ctx.fillStyle = '#5eead4';
            ctx.font = '14px sans-serif';
            ctx.fillText('Waiting for Samples', 90, height / 2 - 8);
            ctx.font = '12px sans-serif';
            ctx.fillStyle = '#7da4d7';
            ctx.fillText('Spectrogram will appear after FFT frames arrive', 90, height / 2 + 16);
            return;
        }
        const rowHeight = height / Math.max(1, rows.length);
        rows.forEach((row, index) => {
            const y = index * rowHeight;
            row.forEach((value, colIndex) => {
                const normalized = Math.max(0, Math.min(1, (value + 120) / 120));
                let r = 0;
                let g = 0;
                let b = 0;
                if (palette === 'turbo') {
                    r = Math.round(255 * (0.5 + 0.5 * Math.sin(Math.PI * normalized + 0.2)));
                    g = Math.round(255 * (0.4 + 0.6 * Math.sin(Math.PI * normalized + 2.0)));
                    b = Math.round(255 * (0.3 + 0.7 * Math.sin(Math.PI * normalized + 4.4)));
                } else if (palette === 'inferno') {
                    r = Math.round(255 * Math.min(1, normalized * 1.2));
                    g = Math.round(255 * Math.max(0, normalized - 0.25) * 0.8);
                    b = Math.round(255 * Math.max(0, normalized - 0.55) * 0.4);
                } else if (palette === 'viridis') {
                    r = Math.round(255 * (0.2 + 0.8 * normalized));
                    g = Math.round(255 * (0.3 + 0.7 * Math.sin(Math.PI * normalized)));
                    b = Math.round(255 * (0.2 + 0.8 * (1 - normalized)));
                } else if (palette === 'jet') {
                    r = Math.round(255 * Math.max(0, Math.min(1, 1.5 * normalized - 0.5)));
                    g = Math.round(255 * Math.max(0, Math.min(1, 1.5 * (normalized - 0.25))));
                    b = Math.round(255 * Math.max(0, Math.min(1, 1.5 * (0.75 - normalized))));
                } else {
                    r = Math.round(20 + 120 * (1 - normalized));
                    g = Math.round(120 + 80 * normalized);
                    b = Math.round(20 + 60 * normalized);
                }
                ctx.fillStyle = `rgb(${r},${g},${b})`;
                ctx.fillRect((colIndex / Math.max(1, row.length - 1)) * width, y, Math.max(1, width / row.length), rowHeight + 1);
            });
        });
    }, [rows, palette]);

    return (
        <div style={{ border: '1px solid #1e3a4e', borderRadius: 12, padding: 14, background: '#06101c' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8, alignItems: 'center' }}>
                <strong>Spectrogram</strong>
                <span style={{ color: '#5eead4', fontSize: 12 }}>Time vs Frequency</span>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
                <canvas id="spectrogram-canvas" ref={canvasRef} width={width} height={height} style={{ width: '100%', borderRadius: 8, background: '#030712' }} />
                <ColorBar width={18} height={height} palette={palette} />
            </div>
        </div>
    );
};

export default Spectrogram;
