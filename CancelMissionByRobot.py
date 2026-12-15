import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading

# 取消指定機器目前正在執行的任務
# Cancel the mission that the given robot is running now
url = "http://127.0.0.1:6600"+"/cancel_mission_by_robot"
payload = {
            "robot_name": "msi_a",       #格式為str，指定'想取消任務'的機器名稱
                                         #str, name of the robot whose mission is to be cancelled
            "userid":int(15938)          #格式為int，'取消者'的使用者id
                                         #int, userid of the person who cancels the mission
          }

r = requests.post(url, data=json.dumps(payload))

# 回傳資料格式 / Response format
# {
#     'result': 'success',   # 'success' 或 'fail' / 'success' or 'fail'
#     'value': 'success'     # 'success'         => 成功 / succeeded
#                            # 'robot not found' => 找不到指定的機器 / the given robot is not found
# }
print(r.text)
