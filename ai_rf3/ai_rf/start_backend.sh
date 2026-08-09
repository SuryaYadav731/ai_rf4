#!/bin/bash

# Source conda (assuming standard radioconda install path on linux/mac)
if [ -f "$HOME/radioconda/etc/profile.d/conda.sh" ]; then
    . "$HOME/radioconda/etc/profile.d/conda.sh"
elif [ -f "/opt/radioconda/etc/profile.d/conda.sh" ]; then
    . "/opt/radioconda/etc/profile.d/conda.sh"
else
    echo "Conda profile script not found. Make sure Radioconda is installed."
    exit 1
fi

echo "Activating ai_rf environment..."
conda activate ai_rf
python backend/startup.py
