import React from 'react';

type FrequencyAxisProps = {
    width: number;
    height: number;
    centerFrequency: number;
    sampleRate: number;
};

const FrequencyAxis: React.FC<FrequencyAxisProps> = ({ width, height, centerFrequency, sampleRate }) => {
    const span = sampleRate;
    const start = centerFrequency - span / 2;
    const end = centerFrequency + span / 2;
    const ticks = Array.from({ length: 5 }, (_, index) => start + (index / 4) * span);

    return (
        <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
            {ticks.map((tick, index) => {
                const x = (index / 4) * width;
                return (
                    <g key={tick}>
                        <line x1={x} y1={0} x2={x} y2={height - 18} stroke="#20394d" strokeWidth="1" />
                        <text x={x} y={height - 4} fill="#89a8c2" fontSize="10" textAnchor="middle">
                            {(tick / 1e6).toFixed(1)}
                        </text>
                    </g>
                );
            })}
        </svg>
    );
};

export default FrequencyAxis;
