import React from 'react';

type ColorBarProps = {
    width?: number;
    height?: number;
    palette?: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet';
};

const ColorBar: React.FC<ColorBarProps> = ({ width = 16, height = 140, palette = 'military' }) => {
    const steps = Array.from({ length: 64 }, (_, index) => {
        const normalized = index / 63;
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
            const value = normalized;
            r = Math.round(20 + 120 * (1 - value));
            g = Math.round(80 + 160 * value);
            b = Math.round(20 + 60 * value);
        }
        return `rgb(${r},${g},${b})`;
    });

    return (
        <div style={{ width, height, display: 'flex', flexDirection: 'column' }}>
            {steps.map((color, index) => (
                <div key={index} style={{ flex: 1, backgroundColor: color }} />
            ))}
        </div>
    );
};

export default ColorBar;
