import time

from acquisition.receiver_thread import ReceiverThread

receiver = ReceiverThread()

receiver.start()

time.sleep(5)

receiver.stop()