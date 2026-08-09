import sys
import os
import asyncio

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.pipeline_controller import pipeline_controller
from backend.api.websocket import websocket_broadcaster
pipeline_controller.set_websocket_broadcaster(websocket_broadcaster)

async def test():
    try:
        print("Testing pipeline_controller.start_pipeline() inside event loop...")
        res = pipeline_controller.start_pipeline()
        print("Success:", res)
    except Exception as e:
        import traceback
        traceback.print_exc()

asyncio.run(test())
