import React from 'react';

type PowerAxisProps = {
    width: number;
    height: number;
};

const PowerAxis: React.FC<PowerAxisProps> = ({ width, height }) => {
    const ticks = [-120, -90, -60, -30, 0];
    return (
        <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
            {ticks.map((tick) => {
                const y = ((tick + 120) / 120) * (height - 20) + 10;
                return (
                    <g key={tick}>
                        <line x1={0} y1={y} x2={width} y2={y} stroke="#20394d" strokeWidth="1" />
                        <text x={width - 4} y={y - 2} fill="#89a8c2" fontSize="10" textAnchor="end">
                            {tick} dB
                        </text>
                    </g>
                );
            })}
        </svg>
    );
};

export default PowerAxis;
