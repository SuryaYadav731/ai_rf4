/**
 * Shared TypeScript types for the AI_RF frontend.
 */

export interface StreamPayload {
    type?: string;
    timestamp?: string | null;
    center_frequency?: number | null;
    sample_rate?: number | null;
    fft_size?: number;
    spectrum_db?: number[];
    waterfall_row?: number[];
    spectrogram_frame?: number[];
    peak_frequency?: number;
    peak_power?: number;
    frame_count?: number;
    dropped_frames?: number;
    dropped_iq_buffers?: number;
    rx_overflows?: number;
    rx_timeouts?: number;
    iq_samples_per_sec?: number;
    running?: boolean;
    mode?: string;
    source?: string;
    state?: string;
    recording?: boolean;
    queue_sizes?: string;
    receiver_fps?: number;
    fft_fps?: number;
    waterfall_fps?: number;
    spectrogram_fps?: number;
    websocket_fps?: number;
    frontend_fps?: number;
    signal_generator_fps?: number;
    cpu_usage?: number;
    memory_usage?: number;
    processing_time?: number;
    noise_floor?: number;
    average?: number;
    max_hold?: number[];
    connection_state?: string;
    connection?: string;
    device_status?: string;
    current_amplitude?: number;
    rx_throughput_mb_s?: number;
    iq_buffer_size?: number;
    iq?: { i: number; q: number }[];
    iq_rate?: number;
    frequencies?: number[];
}
