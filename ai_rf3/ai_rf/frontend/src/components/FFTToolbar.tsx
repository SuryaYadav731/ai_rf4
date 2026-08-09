import React from 'react';
import * as API from '../services/api';
import * as ExportUtils from '../services/exportUtils';

type FFTToolbarProps = {
    palette: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet';
    onPaletteChange: (value: 'turbo' | 'inferno' | 'viridis' | 'military' | 'jet') => void;
};

const FFTToolbar: React.FC<FFTToolbarProps> = ({ palette, onPaletteChange }) => {
    const saveServerFFT = async () => {
        try {
            await API.saveFFT();
            void ExportUtils.exportCanvasAsPNG('spectrum-canvas', 'spectrum.png', 3);
        } catch (e) {
            console.error('Save FFT error', e);
        }
    };
    const saveServerWaterfall = async () => {
        try {
            await API.saveWaterfall();
            void ExportUtils.exportCanvasAsPNG('waterfall-canvas', 'waterfall.png', 3);
        } catch (e) {
            console.error('Save Waterfall error', e);
        }
    };
    const saveServerSpectrogram = async () => {
        try {
            await API.saveSpectrogram();
            void ExportUtils.exportCanvasAsPNG('spectrogram-canvas', 'spectrogram.png', 3);
        } catch (e) {
            console.error('Save Spectrogram error', e);
        }
    };

    return (
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 12 }}>
            <label style={{ color: '#8fb3cf', fontSize: 12 }}>
                Palette
                <select value={palette} onChange={(event) => onPaletteChange(event.target.value as FFTToolbarProps['palette'])} style={{ marginLeft: 8, background: '#091524', color: '#fff', border: '1px solid #204060', borderRadius: 6, padding: '4px 8px' }}>
                    <option value="military">Military Green</option>
                    <option value="turbo">Turbo</option>
                    <option value="inferno">Inferno</option>
                    <option value="viridis">Viridis</option>
                    <option value="jet">Jet</option>
                </select>
            </label>
            <div style={{ marginLeft: 'auto', display: 'flex', gap: 8 }}>
                <button onClick={saveServerFFT} style={{ background: '#0b2230', color: '#fff', border: '1px solid #204060', padding: '6px 10px', borderRadius: 6 }}>Save FFT PNG</button>
                <button onClick={saveServerWaterfall} style={{ background: '#0b2230', color: '#fff', border: '1px solid #204060', padding: '6px 10px', borderRadius: 6 }}>Save Waterfall PNG</button>
                <button onClick={saveServerSpectrogram} style={{ background: '#0b2230', color: '#fff', border: '1px solid #204060', padding: '6px 10px', borderRadius: 6 }}>Save Spectrogram PNG</button>
            </div>
        </div>
    );
};

export default FFTToolbar;
