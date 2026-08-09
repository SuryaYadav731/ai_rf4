import React, { useEffect, useRef, useState } from 'react';
import FrequencyAxis from './FrequencyAxis';
import PowerAxis from './PowerAxis';

type SpectrumProps = {
    data: number[];
    frequencies?: number[];
    centerFrequency: number;
    sampleRate: number;
    peakFrequency?: number | null;
    peakPower?: number | null;
    noiseFloor?: number | null;
    average?: number | null;
    maxHold?: number[];
};

const Spectrum: React.FC<SpectrumProps> = ({ 
    data, 
    frequencies,
    centerFrequency, 
    sampleRate, 
    peakFrequency, 
    peakPower, 
    noiseFloor, 
    average, 
    maxHold 
}) => {
    const canvasRef = useRef<HTMLCanvasElement | null>(null);
    const containerRef = useRef<HTMLDivElement | null>(null);
    const [smoothingEnabled, setSmoothingEnabled] = useState(true);
    const [runningAvgEnabled, setRunningAvgEnabled] = useState(true);

    const dataRef = useRef<{
        data: number[];
        frequencies?: number[];
        maxHold?: number[];
        peakPower?: number | null;
        peakFrequency?: number | null;
        noiseFloor?: number | null;
        average?: number | null;
        centerFrequency: number;
        sampleRate: number;
        smoothingEnabled: boolean;
        runningAvgEnabled: boolean;
        runningAvg: Float32Array | null;
    }>({ 
        data: [], 
        centerFrequency, 
        sampleRate,
        smoothingEnabled: true,
        runningAvgEnabled: true,
        runningAvg: null
    });

    const frameCountRef = useRef(0);

    useEffect(() => {
        dataRef.current = {
            ...dataRef.current,
            data,
            frequencies,
            maxHold,
            peakPower,
            peakFrequency,
            noiseFloor,
            average,
            centerFrequency,
            sampleRate,
            smoothingEnabled,
            runningAvgEnabled
        };
    }, [data, frequencies, maxHold, peakPower, peakFrequency, noiseFloor, average, centerFrequency, sampleRate, smoothingEnabled, runningAvgEnabled]);

    useEffect(() => {
        const canvas = canvasRef.current;
        const container = containerRef.current;
        if (!canvas || !container) return;
        const ctx = canvas.getContext('2d', { alpha: false });
        if (!ctx) return;

        let animationFrameId: number;

        const render = () => {
            const { 
                data, frequencies, maxHold, peakPower, peakFrequency, 
                noiseFloor, average, centerFrequency, sampleRate, 
                smoothingEnabled, runningAvgEnabled 
            } = dataRef.current;

            // STEP 13: CANVAS RESIZE
            const rect = container.getBoundingClientRect();
            const clientWidth = Math.floor(rect.width);
            const clientHeight = 280; // Fixed height logic to match layout
            const dpr = window.devicePixelRatio || 1;
            
            if (canvas.width !== clientWidth * dpr || canvas.height !== clientHeight * dpr) {
                canvas.width = clientWidth * dpr;
                canvas.height = clientHeight * dpr;
                canvas.style.width = `${clientWidth}px`;
                canvas.style.height = `${clientHeight}px`;
            }

            const width = canvas.width;
            const height = canvas.height;
            
            // Clear background
            ctx.fillStyle = '#030712';
            ctx.fillRect(0, 0, width, height);
            
            if (!data || data.length === 0) {
                ctx.fillStyle = '#5eead4';
                ctx.font = `${14 * dpr}px sans-serif`;
                ctx.fillText('No IQ Data', width / 2 - 40 * dpr, height / 2 - 8 * dpr);
                animationFrameId = requestAnimationFrame(render);
                return;
            }

            frameCountRef.current++;
            
            // STEP 1: VERIFY FFT DATA
            let minVal = 9999;
            let maxVal = -9999;
            for (let i = 0; i < data.length; i++) {
                if (data[i] < minVal) minVal = data[i];
                if (data[i] > maxVal) maxVal = data[i];
            }

            const freqLength = frequencies && frequencies.length > 0 ? frequencies.length : data.length;
            
            if (frameCountRef.current % 60 === 0) {
                console.log(`[Spectrum] FFT Length = ${data.length}`);
                console.log(`[Spectrum] Frequency Length = ${freqLength}`);
                console.log(`[Spectrum] Min = ${minVal.toFixed(1)} dB`);
                console.log(`[Spectrum] Max = ${maxVal.toFixed(1)} dB`);
                console.log(`[Spectrum] Peak = ${peakPower?.toFixed(1) ?? 'N/A'} dB`);
            }

            if (data.length !== freqLength) {
                console.error(`[Spectrum] Length mismatch! FFT: ${data.length} vs Freq: ${freqLength}`);
                animationFrameId = requestAnimationFrame(render);
                return;
            }

            // STEP 9: AUTO SCALE
            const minFreq = centerFrequency - sampleRate / 2;
            const maxFreq = centerFrequency + sampleRate / 2;
            const minDb = -120;
            const maxDb = 0;

            // STEP 2 & 3: VERIFY COORDINATE TRANSFORM & Y SCALE
            const getX = (freq: number) => {
                return ((freq - minFreq) / (maxFreq - minFreq)) * width;
            };

            const getY = (db: number) => {
                const clamped = Math.max(minDb - 20, Math.min(maxDb + 20, db)); // prevent infinite math
                return height - ((clamped - minDb) / (maxDb - minDb)) * height;
            };

            // Calculate exact frequencies if not provided by backend
            const freqArray = new Float64Array(data.length);
            for (let i = 0; i < data.length; i++) {
                if (frequencies && frequencies.length === data.length) {
                    freqArray[i] = frequencies[i];
                } else {
                    freqArray[i] = minFreq + i * (sampleRate / Math.max(1, data.length - 1));
                }
            }

            // Draw Grid
            ctx.lineWidth = 1 * dpr;
            
            // Major grid (10 dB)
            ctx.strokeStyle = 'rgba(6, 182, 212, 0.3)'; // Cyan
            for (let db = minDb; db <= maxDb; db += 10) {
                const y = getY(db);
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(width, y);
                ctx.stroke();
            }

            // Minor grid (5 dB)
            ctx.strokeStyle = 'rgba(6, 182, 212, 0.15)'; // Cyan
            for (let db = minDb; db <= maxDb; db += 5) {
                if (db % 10 === 0) continue;
                const y = getY(db);
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(width, y);
                ctx.stroke();
            }
            
            // Frequency Grid (every 100 kHz)
            const gridSpacingFreq = 100e3;
            const firstGridFreq = Math.ceil(minFreq / gridSpacingFreq) * gridSpacingFreq;
            ctx.strokeStyle = 'rgba(6, 182, 212, 0.2)'; // Cyan
            for (let f = firstGridFreq; f <= maxFreq; f += gridSpacingFreq) {
                const x = getX(f);
                ctx.beginPath();
                ctx.moveTo(x, 0);
                ctx.lineTo(x, height);
                ctx.stroke();
            }

            let displayData = data;
            
            // Optional Smoothing
            if (smoothingEnabled && data.length > 0) {
                const windowSize = 3;
                const smoothed = new Float32Array(data.length);
                for (let i = 0; i < data.length; i++) {
                    let sum = 0;
                    let count = 0;
                    for (let j = Math.max(0, i - 1); j <= Math.min(data.length - 1, i + 1); j++) {
                        sum += data[j];
                        count++;
                    }
                    smoothed[i] = sum / count;
                }
                displayData = smoothed as any;
            }

            if (runningAvgEnabled) {
                if (!dataRef.current.runningAvg || dataRef.current.runningAvg.length !== displayData.length) {
                    dataRef.current.runningAvg = new Float32Array(displayData);
                } else {
                    for (let i = 0; i < displayData.length; i++) {
                        dataRef.current.runningAvg[i] = dataRef.current.runningAvg[i] * 0.95 + displayData[i] * 0.05;
                    }
                }
            }

            const drawPolyline = (trace: number[] | Float32Array, color: string, lw: number, fill: boolean = false, glow: boolean = false) => {
                ctx.beginPath();
                
                // Track bounds for Step 4
                let outOfBounds = 0;

                const firstX = getX(freqArray[0]);
                const firstY = getY(trace[0]);
                ctx.moveTo(firstX, firstY);

                for (let i = 1; i < trace.length; i++) {
                    const px = getX(freqArray[i]);
                    const py = getY(trace[i]);
                    
                    // STEP 4: VERIFY CLIPPING
                    if (frameCountRef.current % 60 === 0 && (px < 0 || px > width || py < 0 || py > height)) {
                        outOfBounds++;
                    }
                    
                    // STEP 5: DRAW POLYLINE (Exactly one continuous trace)
                    ctx.lineTo(px, py);
                }
                
                if (frameCountRef.current % 60 === 0 && outOfBounds > 0) {
                    console.warn(`[Spectrum] Trace had ${outOfBounds} points out of canvas bounds.`);
                }

                if (fill) {
                    // STEP 8: DRAW FILLED AREA
                    ctx.lineTo(getX(freqArray[trace.length - 1]), height);
                    ctx.lineTo(getX(freqArray[0]), height);
                    ctx.closePath();

                    const gradient = ctx.createLinearGradient(0, 0, 0, height);
                    gradient.addColorStop(0, 'rgba(74, 222, 128, 0.4)');
                    gradient.addColorStop(1, 'rgba(74, 222, 128, 0.0)');
                    ctx.fillStyle = gradient;
                    ctx.fill();

                    // Re-draw path for stroke
                    ctx.beginPath();
                    ctx.moveTo(firstX, firstY);
                    for (let i = 1; i < trace.length; i++) {
                        ctx.lineTo(getX(freqArray[i]), getY(trace[i]));
                    }
                }

                if (glow) {
                    ctx.shadowBlur = 10 * dpr;
                    ctx.shadowColor = color;
                } else {
                    ctx.shadowBlur = 0;
                }

                ctx.strokeStyle = color;
                ctx.lineWidth = lw * dpr;
                ctx.lineJoin = 'round';
                ctx.lineCap = 'round';
                ctx.stroke();
                ctx.shadowBlur = 0;
            };

            // Draw Max Hold (Orange)
            if (maxHold && maxHold.length > 0 && maxHold.length === freqArray.length) {
                drawPolyline(maxHold, 'rgba(249, 115, 22, 0.7)', 1.5);
            }

            // Draw Running Average (Blue)
            if (runningAvgEnabled && dataRef.current.runningAvg) {
                drawPolyline(dataRef.current.runningAvg, 'rgba(59, 130, 246, 0.8)', 1.5);
            }

            // Draw Main Trace (Bright Green)
            drawPolyline(displayData, '#4ade80', 2.0, true, true);

            // STEP 7: DRAW NOISE FLOOR
            if (typeof noiseFloor === 'number') {
                const y = getY(noiseFloor);
                ctx.strokeStyle = 'rgba(6, 182, 212, 0.8)'; // Cyan
                ctx.setLineDash([4 * dpr, 4 * dpr]);
                ctx.beginPath();
                ctx.moveTo(0, y);
                ctx.lineTo(width, y);
                ctx.stroke();
                ctx.setLineDash([]);
            }

            // STEP 6: DRAW PEAK MARKER
            if (typeof peakFrequency === 'number' && typeof peakPower === 'number' && Number.isFinite(peakFrequency) && Number.isFinite(peakPower)) {
                const px = getX(peakFrequency);
                const py = getY(peakPower);
                
                // Yellow Circle radius 4
                ctx.fillStyle = '#fde68a';
                ctx.beginPath();
                ctx.arc(px, py, 4 * dpr, 0, Math.PI * 2);
                ctx.fill();

                // Display Peak Freq & Power
                ctx.fillStyle = '#fde68a';
                ctx.font = `${12 * dpr}px monospace`;
                const text = `Peak: ${(peakFrequency / 1e6).toFixed(3)} MHz | ${peakPower.toFixed(1)} dB`;
                const textWidth = ctx.measureText(text).width;
                
                let tx = px + 15 * dpr;
                if (tx + textWidth + 10 * dpr > width) tx = px - textWidth - 15 * dpr;
                let ty = py - 10 * dpr;
                if (ty < 20 * dpr) ty = py + 20 * dpr;

                ctx.fillStyle = 'rgba(0, 0, 0, 0.8)';
                ctx.fillRect(tx - 4 * dpr, ty - 12 * dpr, textWidth + 8 * dpr, 16 * dpr);
                ctx.fillStyle = '#fde68a';
                ctx.fillText(text, tx, ty);
            }
            
            // STEP 11: DEBUG MODE OVERLAY
            if (frameCountRef.current % 60 === 0) {
                console.log(`[Spectrum Debug Overlay] Freq: ${freqArray[0]/1e6} to ${freqArray[freqArray.length-1]/1e6} MHz`);
                console.log(`[Spectrum Debug Overlay] dB: ${displayData[0]} to ${displayData[displayData.length-1]} dB`);
                console.log(`[Spectrum Debug Overlay] Canvas: ${width} x ${height}`);
                console.log(`[Spectrum Debug Overlay] P1: ${getX(freqArray[0])}, ${getY(displayData[0])}`);
                if (typeof peakFrequency === 'number' && typeof peakPower === 'number') {
                    console.log(`[Spectrum Debug Overlay] Peak Point: ${getX(peakFrequency)}, ${getY(peakPower)}`);
                }
            }

            animationFrameId = requestAnimationFrame(render);
        };

        animationFrameId = requestAnimationFrame(render);

        return () => {
            cancelAnimationFrame(animationFrameId);
        };
    }, []); // Empty dep array because resizing is handled in loop

    return (
        <div style={{ border: '1px solid #1e3a4e', borderRadius: 12, padding: 14, background: '#06101c' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8, alignItems: 'center' }}>
                <strong style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                    Live Spectrum Analyzer
                    <div style={{ display: 'flex', gap: 8 }}>
                        <button 
                            onClick={() => setSmoothingEnabled(!smoothingEnabled)}
                            style={{ 
                                background: smoothingEnabled ? '#1e3a4e' : 'transparent', 
                                border: '1px solid #1e3a4e', 
                                color: smoothingEnabled ? '#5eead4' : '#7da4d7', 
                                fontSize: 10, padding: '2px 6px', borderRadius: 4, cursor: 'pointer' 
                            }}>
                            SMOOTH {smoothingEnabled ? 'ON' : 'OFF'}
                        </button>
                        <button 
                            onClick={() => setRunningAvgEnabled(!runningAvgEnabled)}
                            style={{ 
                                background: runningAvgEnabled ? '#1e3a4e' : 'transparent', 
                                border: '1px solid #1e3a4e', 
                                color: runningAvgEnabled ? '#3b82f6' : '#7da4d7', 
                                fontSize: 10, padding: '2px 6px', borderRadius: 4, cursor: 'pointer' 
                            }}>
                            AVG {runningAvgEnabled ? 'ON' : 'OFF'}
                        </button>
                    </div>
                </strong>
                <div style={{ display: 'flex', gap: 16, color: '#5eead4', fontSize: 12, fontFamily: 'monospace' }}>
                    <div><span style={{color: '#fde68a'}}>Peak:</span> {peakPower?.toFixed(1) ?? 'n/a'} dB</div>
                    <div><span style={{color: '#f97316'}}>MaxHold:</span> ON</div>
                    <div><span style={{color: '#06b6d4'}}>Noise:</span> {noiseFloor?.toFixed(1) ?? 'n/a'} dB</div>
                </div>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
                <div style={{ width: 34 }}><PowerAxis width={34} height={280} /></div>
                <div ref={containerRef} style={{ flexGrow: 1, height: 280, position: 'relative' }}>
                    <canvas id="spectrum-canvas" ref={canvasRef} style={{ position: 'absolute', top: 0, left: 0, borderRadius: 8, background: '#030712', display: 'block' }} />
                </div>
            </div>
            <div style={{ marginTop: 8, paddingLeft: 42 }}>
                <FrequencyAxis width={containerRef.current?.clientWidth ?? 760} height={24} centerFrequency={centerFrequency} sampleRate={sampleRate} />
            </div>
        </div>
    );
};

export default Spectrum;
