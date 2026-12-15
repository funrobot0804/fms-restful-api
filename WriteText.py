import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 寫入文字檔到機器上 (檔案位於AMR的 /data/dump/user_text/ 資料夾內)
# Write a text file to the robot (the file is in the /data/dump/user_text/ folder of the AMR)
url = "http://127.0.0.1:6600"+"/write_text"
payload = {

            "robot_name": "msi_a",           # 格式為str，機器名稱 / str, robot name
            "filename": "my_info.txt",       # 格式為str，檔案名稱 / str, file name
            "text": "My_Test_Text"           # 格式為str，要寫入的內容 / str, content to write

            }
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
        'result':'success',          # 會有'success'和'fail'兩字串，'success' 代表write_text成功
                                     #                              'fail'    代表write_text失敗
                                     # 'success' or 'fail'. 'success' => write_text succeeded
                                     #                      'fail'    => write_text failed

        'value': 1                   # 有可能是'數字'或'字串'
                                     # Either a number or a string
                                     #
                                     # 1 -> 成功 / succeeded
                                     #
                                     # 字串 "xxxxx" => 失敗的原因
                                     # String "xxxxx" => reason of the failure
                                     #   "write file failed" => 寫入檔案失敗 / failed to write the file
                                     #   "robot not found"   => 找不到指定的機器 / the given robot is not found


        }


    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    value = json_data['value']
    print("value=", value)
    print("----------")


except:
    print("The POST JSON format has error!")
