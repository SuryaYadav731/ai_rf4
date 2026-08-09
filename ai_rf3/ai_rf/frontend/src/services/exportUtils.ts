export async function exportCanvasAsPNG(canvasId: string, filename = 'export.png', scale = 2) {
    const canvas = document.getElementById(canvasId) as HTMLCanvasElement | null;
    if (!canvas) throw new Error(`Canvas ${canvasId} not found`);
    const width = canvas.width * scale;
    const height = canvas.height * scale;
    const off = document.createElement('canvas');
    off.width = width;
    off.height = height;
    const ctx = off.getContext('2d');
    if (!ctx) throw new Error('Could not get 2D context');
    ctx.fillStyle = window.getComputedStyle(canvas).backgroundColor || '#000';
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(canvas, 0, 0, width, height);
    return new Promise<void>((resolve, reject) => {
        off.toBlob((blob) => {
            if (!blob) return reject(new Error('Export failed'));
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
            resolve();
        }, 'image/png');
    });
}

export async function exportAllHighRes() {
    await Promise.all([
        exportCanvasAsPNG('spectrum-canvas', 'spectrum.png', 3).catch(() => {}),
        exportCanvasAsPNG('waterfall-canvas', 'waterfall.png', 3).catch(() => {}),
        exportCanvasAsPNG('spectrogram-canvas', 'spectrogram.png', 3).catch(() => {}),
    ]);
}
