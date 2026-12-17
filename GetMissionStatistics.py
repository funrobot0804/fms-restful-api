import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得各樓層的任務統計 (執行中 / 已完成的數量)
# Get mission statistics per floor (number of running / finished missions)
url = "http://127.0.0.1:6600"+"/get_mission_statistics"
payload = {}
r = requests.post(url, data=json.dumps(payload))

# 回傳的字串
# Print the raw response text
print(r.text)

# 如果POST的JSON格式沒有錯誤，其指令回傳為JSON資料格式
# 若不是，則上面的輸入格式有誤
# If the POSTed JSON is valid, the response is in JSON format.
# If not, the input above is wrong.
try:
    json_data = r.json()

    '''
    回傳資料格式 / Response format
    {
        'result':'success',          # 'success'代表console端沒錯誤，若console端發生錯誤則會回傳純文字'fail'(非JSON)
                                     # 'success' => no error on the console side; on a console error the plain text 'fail' (not JSON) is returned

        'value':{                    # key 為任務起始樓層 / key is the start floor of the missions
                                     # 任務管理從未啟動過時為空的 {} / empty {} if Mission Manager has never been started
                    "1F": {"running": 2, "finish": 15},   # running: 執行中的任務數 / number of running missions
                    "2F": {"running": 0, "finish": 7}     # finish:  已完成的任務數 / number of finished missions
                }
        }
    '''

    result = json_data['result']
    print("result=", result)


except:
    print("The POST JSON format has error!")
