import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 讀取機器上的文字檔 (檔案位於AMR的 /data/dump/user_text/ 資料夾內)
# Read a text file on the robot (the file is in the /data/dump/user_text/ folder of the AMR)
url = "http://127.0.0.1:6600"+"/read_text"
payload = {

            "robot_name": "msi_a",         # 格式為str，機器名稱 / str, robot name
            "filename": "my_info.txt"      # 格式為str，檔案名稱 / str, file name
                                           # 不可包含 "/", "\" 或 "..", UTF-8 長度上限 106 bytes
                                           # must not contain "/", "\" or "..", at most 106 bytes in UTF-8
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
        'text': "My Test Text !!"    # '字串'，取得的Text
                                     # '檔案字串' -> 成功
                                     # 空字串 -> 失敗或檔案是空的，請以 'result' 判斷
                                     # str, the text that was read
                                     # file content -> succeeded
                                     # empty string -> failed or the file is empty, check 'result'


        'result':'success',          # 會有'success'和'fail'兩字串，'success' 代表read_text成功
                                     #                              'fail'    代表read_text失敗
                                     # 'success' or 'fail'. 'success' => read_text succeeded
                                     #                      'fail'    => read_text failed

        'value': 1                   # 有可能是'數字'或'字串'
                                     # Either a number or a string
                                     #
                                     # 1 -> 成功 / succeeded
                                     #
                                     # 字串 "xxxxx" => 失敗的原因
                                     # String "xxxxx" => reason of the failure
                                     #   "read file failed" => 讀取檔案失敗 / failed to read the file
                                     #   "robot not found"  => 找不到指定的機器 / the given robot is not found
                                     #   "filename format error" => 檔案名稱不合法 / the file name is not allowed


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
