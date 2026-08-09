from config import SOURCE_TYPE, SOURCE_NAME, USRP_IP
from acquisition.signal_generator import SignalGeneratorSource, USRPX310Source, IQPlaybackSource, NetworkIQSource


def create_source(source_type=None, source_name=None):
    source_type = source_type or SOURCE_TYPE
    source_name = source_name or SOURCE_NAME

    if source_type == "usrp_x310" or source_name == "USRP X310":
        return USRPX310Source(ip=USRP_IP)
    if source_type == "iq_file" or source_name == "IQPlayback":
        return IQPlaybackSource()
    if source_type == "network" or source_name == "NetworkIQ":
        return NetworkIQSource()
    return SignalGeneratorSource()
