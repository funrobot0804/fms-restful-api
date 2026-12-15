import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

#透過此API，可暫停指定機器目前正在執行的任務 (使用 Resume.py 繼續)
#Pause the mission that the given robot is running now (use Resume.py to continue)
#
#注意: 正在執行 ButtonWait、TimeWait、LoadMap、Relocate 步驟時無法暫停
#Note: the mission cannot be paused while it is running a ButtonWait, TimeWait, LoadMap or Relocate step

for i in range(1):
    #print("start_time=", time.strftime("%a %b %d %H:%M:%S %Y", time.localtime(time.time()+(i*60)) ) )
    url = "http://127.0.0.1:6600"+"/pause_mission_by_robot"
    payload = {
                "robot_name":"msi_a",     # 格式為str，機器名稱 / str, robot name
                "userid": 15938           # 格式為int，使用者id / int, userid
              }
    r = requests.post(url, data=json.dumps(payload))

    # 回傳資料格式 / Response format
    # {
    #     'result': 'success',   # 'success' 或 'fail' / 'success' or 'fail'
    #     'value': 'success'     # 'success'                   => 成功 / succeeded
    #                            # 'step xxx cannot be paused!' => 目前的步驟無法暫停 / the current step cannot be paused
    #                            # 'robot not found'            => 找不到指定的機器 / the given robot is not found
    # }
    print("r.text=", r.text)
    time.sleep(2.0)
