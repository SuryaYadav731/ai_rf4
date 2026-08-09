import uhd
import numpy as np
import config
import os

usrp = uhd.usrp.MultiUSRP()

print(usrp)

usrp.set_rx_rate(
    config.SAMPLE_RATE
)

print(
    usrp.get_rx_rate()
)