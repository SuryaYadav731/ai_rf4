import React, { useRef, useEffect } from 'react';

interface ConstellationProps {
    iqData?: { i: number; q: number }[];
}

const Constellation: React.FC<ConstellationProps> = ({ iqData }) => {
    const canvasRef = useRef<HTMLCanvasElement>(null);

    useEffect(() => {
        if (!canvasRef.current) return;
        const ctx = canvasRef.current.getContext('2d');
        if (!ctx) return;

        const width = canvasRef.current.width;
        const height = canvasRef.current.height;
        const centerX = width / 2;
        const centerY = height / 2;

        ctx.clearRect(0, 0, width, height);

        // Draw crosshairs
        ctx.strokeStyle = '#374151';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(0, centerY); ctx.lineTo(width, centerY);
        ctx.moveTo(centerX, 0); ctx.lineTo(centerX, height);
        ctx.stroke();

        // Draw bounding circle
        ctx.strokeStyle = '#1c354d';
        ctx.beginPath();
        ctx.arc(centerX, centerY, Math.min(width, height) / 2 - 10, 0, 2 * Math.PI);
        ctx.stroke();

        if (!iqData || iqData.length === 0) {
            ctx.fillStyle = '#ef4444';
            ctx.font = '14px monospace';
            ctx.fillText('NO IQ DATA', centerX - 40, centerY - 10);
            return;
        }

        const scale = (Math.min(width, height) / 2) - 10;

        ctx.fillStyle = '#10b981'; // Emerald
        for (let j = 0; j < iqData.length; j++) {
            const x = centerX + (iqData[j].i * scale);
            const y = centerY - (iqData[j].q * scale); // Invert Y
            ctx.fillRect(x, y, 2, 2);
        }

    }, [iqData]);

    return (
        <div style={{ background: 'rgba(6, 12, 22, 0.94)', border: '1px solid #18324d', borderRadius: 12, padding: 16 }}>
            <h3 style={{ margin: '0 0 12px 0', fontSize: 14, color: '#f2f6ff', textTransform: 'uppercase' }}>IQ Constellation</h3>
            <div style={{ display: 'flex', justifyContent: 'center' }}>
                <canvas ref={canvasRef} width={180} height={180} style={{ width: '180px', height: '180px', background: '#0a1622', borderRadius: '50%', border: '1px solid #1c354d' }} />
            </div>
        </div>
    );
};

export default Constellation;
