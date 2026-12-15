import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

#透過此API，可將機器的錯誤狀態復原，(假設機器被修好...)
#Recover the robot from its error state (assuming the robot has been fixed...)

for i in range(1):
    #print("start_time=", time.strftime("%a %b %d %H:%M:%S %Y", time.localtime(time.time()+(i*60)) ) )
    url = "http://127.0.0.1:6600"+"/recover_error"
    payload = {
                "robot_name":"msi_a",     # 格式為str，機器名稱 / str, robot name
                }
    r = requests.post(url, data=json.dumps(payload))

    # 回傳資料格式 / Response format
    # {'result': 'success', 'value': 0}
    # 找不到指定的機器時，回傳純文字 'fail' / plain text 'fail' is returned if the robot is not found
    time.sleep(2.0)
