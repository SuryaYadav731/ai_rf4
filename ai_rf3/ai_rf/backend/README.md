# AI_RF Backend

This backend provides the FastAPI services, WebSocket streams, recording routes, and database access for the RF intelligence platform.

## Run

```bash
python backend/main.py
```

## Endpoints

- /api/status
- /api/start
- /api/stop
- /api/devices
- /api/settings
- /api/record/start
- /api/record/stop
- /api/playback
- /api/health
- /api/export/png
- /api/export/csv
- /api/export/numpy
- /api/classifier
- /ws/spectrum
- /ws/waterfall
- /ws/spectrogram
- /ws/iq
- /ws/classifier
- /ws/status
