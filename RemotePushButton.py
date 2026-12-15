import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

#透過此API，可遠端模擬按下機器上的按鈕 (例如讓正在 ButtonWait 的任務繼續)
#Remotely simulate pressing the button on the robot (e.g. to continue a mission waiting in ButtonWait)

for i in range(1):
    #print("start_time=", time.strftime("%a %b %d %H:%M:%S %Y", time.localtime(time.time()+(i*60)) ) )
    url = "http://127.0.0.1:6600"+"/remote_push_button"
    payload = {
                "robot_name":"msi_a",     # 格式為str，機器名稱 / str, robot name
                "userid": 15938           # 格式為int，使用者id / int, userid
              }
    r = requests.post(url, data=json.dumps(payload))

    # 回傳資料格式 / Response format
    # {
    #     'result': 'success',   # 'success' 或 'fail' / 'success' or 'fail'
    #     'value': 'success'     # 'success'         => 成功 / succeeded
    #                            # 'robot not found' => 找不到指定的機器 / the given robot is not found
    # }
    print("r.text=", r.text)
    time.sleep(2.0)
