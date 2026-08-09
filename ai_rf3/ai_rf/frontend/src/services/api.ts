const API_BASE = 'http://127.0.0.1:8000/api';

export async function fetchStatus() {
    const response = await fetch(`${API_BASE}/status`);
    return response.json();
}

export async function fetchDevices() {
    const response = await fetch(`${API_BASE}/devices`);
    return response.json();
}

export async function fetchHealth() {
    const response = await fetch(`${API_BASE}/health`);
    return response.json();
}

export async function fetchDeviceStatus() {
    const response = await fetch(`${API_BASE}/device/status`);
    return response.json();
}

export async function fetchDeviceInfo() {
    const response = await fetch(`${API_BASE}/device/info`);
    return response.json();
}

export async function fetchEnvironment() {
    const response = await fetch(`${API_BASE}/system/environment`);
    return response.json();
}

export async function fetchDiagnostics() {
    const response = await fetch(`${API_BASE}/system/diagnostics`);
    return response.json();
}

export async function fetchTelemetry() {
    const response = await fetch(`${API_BASE}/system/telemetry`);
    return response.json();
}

export async function setDemoMode() {
    const response = await fetch(`${API_BASE}/mode/demo`, { method: 'POST' });
    return response.json();
}

export async function setLiveMode() {
    const response = await fetch(`${API_BASE}/mode/live`, { method: 'POST' });
    return response.json();
}

export async function sdrConnect(addr: string) {
    const response = await fetch(`${API_BASE}/sdr/connect`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ addr }) });
    return response.json();
}

export async function sdrInfo(addr: string) {
    const response = await fetch(`${API_BASE}/sdr/info`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ addr }) });
    return response.json();
}

export async function sdrStart() {
    const response = await fetch(`${API_BASE}/sdr/start`, { method: 'POST' });
    return response.json();
}

export async function setSource(payload: Record<string, unknown>) {
    const response = await fetch(`${API_BASE}/source`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    return response.json();
}

export async function updateFrequency(value: number) {
    const response = await fetch(`${API_BASE}/frequency`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ frequency: value }) });
    return response.json();
}

export async function updateSampleRate(value: number) {
    const response = await fetch(`${API_BASE}/sample-rate`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sample_rate: value }) });
    return response.json();
}

export async function updateGain(value: number) {
    const response = await fetch(`${API_BASE}/gain`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ gain: value }) });
    return response.json();
}

export async function updateWindow(value: string) {
    const response = await fetch(`${API_BASE}/window`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ window: value }) });
    return response.json();
}

export async function updateFftSize(value: number) {
    const response = await fetch(`${API_BASE}/fft-size`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fft_size: value }) });
    return response.json();
}

export async function updateBandwidth(value: string) {
    const response = await fetch(`${API_BASE}/bandwidth`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ bandwidth: value }) });
    return response.json();
}

export async function updateAntenna(value: string) {
    const response = await fetch(`${API_BASE}/antenna`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ antenna: value }) });
    return response.json();
}

export async function startBackend() {
    const response = await fetch(`${API_BASE}/pipeline/start`, { method: 'POST' });
    return response.json();
}

export async function stopBackend() {
    const response = await fetch(`${API_BASE}/pipeline/stop`, { method: 'POST' });
    return response.json();
}

export async function pauseBackend() {
    const response = await fetch(`${API_BASE}/pipeline/pause`, { method: 'POST' });
    return response.json();
}

export async function resumeBackend() {
    const response = await fetch(`${API_BASE}/pipeline/resume`, { method: 'POST' });
    return response.json();
}

export async function clearBackend() {
    const response = await fetch(`${API_BASE}/clear`, { method: 'POST' });
    return response.json();
}

export async function resetBackend() {
    const response = await fetch(`${API_BASE}/pipeline/reset`, { method: 'POST' });
    return response.json();
}

export async function startRecording() {
    const response = await fetch(`${API_BASE}/record/start`, { method: 'POST' });
    return response.json();
}

export async function setDatasetMode(payload: Record<string, unknown>) {
    const response = await fetch(`${API_BASE}/recording/dataset`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    return response.json();
}

export async function stopRecording() {
    const response = await fetch(`${API_BASE}/record/stop`, { method: 'POST' });
    return response.json();
}

export async function saveFFT() {
    const response = await fetch(`${API_BASE}/save/fft`, { method: 'POST' });
    return response.json();
}

export async function saveWaterfall() {
    const response = await fetch(`${API_BASE}/save/waterfall`, { method: 'POST' });
    return response.json();
}

export async function saveSpectrogram() {
    const response = await fetch(`${API_BASE}/save/spectrogram`, { method: 'POST' });
    return response.json();
}

export async function saveIQ() {
    const response = await fetch(`${API_BASE}/save/iq`, { method: 'POST' });
    return response.json();
}

export async function triggerDatasetCapture(label: string) {
    const response = await fetch(`${API_BASE}/recording/dataset_capture`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ label }) });
    return response.json();
}
