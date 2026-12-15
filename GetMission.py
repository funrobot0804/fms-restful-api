import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得任務清單
# Get the missions
url = "http://127.0.0.1:6600"+"/get_mission"
payload = {
            "category":"all",   # "unfinish" - 回傳 '進行中' 或 '預備中' 的 task
                                # "finish"   - 回傳 '已完成' 或 '未完成但被推到紀錄區' 的 task
                                # "all"      - 回傳 '全部' 的 task
                                # "unfinish" - return tasks that are 'running' or 'waiting'
                                # "finish"   - return tasks that are 'finished', or 'not finished but moved to the history'
                                # "all"      - return 'all' tasks

            "task_id": -1       # -1         - 回傳全部 / return all
                                # 0,1,2,3... - 回傳指定id的task / return the task with this id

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
        'result':'success',          # 'success'代表console端沒錯誤，若console端發生錯誤則會回傳純文字'fail'(非JSON)
                                     # 'success' => no error on the console side; on a console error the plain text 'fail' (not JSON) is returned

        'value':{'unfinish':         # 有'unfinish'和'finish'兩種key，端看當時POST的'category' ("all" 兩種都有)
                                     # keys 'unfinish' and 'finish', depending on the POSTed 'category' ("all" has both)
                 [
                    ['3',  '2/2', 'Simulator_104', '1592209639', '60 sec', '[15938,1592209639]', '[-1,-1.0]', '0', '[0 0 0]', "[[-19.1, 28.48, -3.14, '1F'], [-5.04, 3.66, -0.0, '1F']]", 'none', "1F","50","3","1"],
                    ['5', '-1/2', 'Simulator_104', '1592209639', '60 sec', '[15938,1592209639]', '[-1,-1.0]', '0', '[0 0 0]', "[[-19.1, 28.48, -3.14, '1F'], [-5.04, 3.66, -0.0, '1F']]", 'none', "2F","40","4","-1"]
                 ]
                }
        }


    task error會回傳以下可能字串:
    task error may be one of the following strings:
        "none" => '等待執行'或'執行中'，並未有錯誤發生
                  'waiting' or 'running', no error
        "script error" => 傳到AGV上的task python腳本發生錯誤，發生的原因: 1. AGV上的python安裝有問題、
                                                                          2. AI報錯導致腳本出錯
                          the task python script on the AGV failed, because: 1. python on the AGV is not installed correctly
                                                                             2. an AI error made the script fail
        "ai error" => 發生的原因: 1.可能有人透過另一個console來操作機器人
                                  2.AGV被插上Joystick，搶走控制權
                      because: 1. someone may control the robot from another console
                               2. a joystick is plugged into the AGV and took the control

        "no error" => '正常結束'，過程中沒有出任何錯誤
                      'finished normally', no error happened
        "busy error" => 機器正在忙，無法執行此任務
                        the robot is busy and cannot run this task
        "already error" => 之前的錯誤尚未解除，不能執行此任務 (除非POST至'http://127.0.0.1:6600/recover_error'以解除錯誤)
                           a previous error is not cleared, this task cannot run (POST to 'http://127.0.0.1:6600/recover_error' to clear it)
        "lowbattery error" => 電量不足，不能執行此任務
                              battery is too low to run this task

    task的回傳list各欄位索引說明:
    Index of each field in the returned task list:
        [0]  mission index    - 任務編號 (str) / mission index
        [1]  task step        - 當前執行步驟/總步驟數 (str) / current step / total steps
        [2]  AGV name         - 被指派的AGV名稱 (str) / name of the assigned AGV
        [3]  start time       - 任務開始時間 UTC timestamp (str) / mission start time, UTC timestamp
        [4]  using time       - 任務使用時間 (str) / mission using time
        [5]  booking id&time  - [下命令者userid, 下命令時間] (str) / [userid of the requester, request time]
        [6]  cancel id&time   - [取消者userid, 取消時間] (str) / [userid of the canceller, cancel time]
        [7]  AGV type         - AGV類型 (str) / AGV type
        [8]  AGV mode         - AGV模式 [上UV燈,下UV燈,吸塵器] (str) / AGV mode [upper UV lamp, lower UV lamp, vacuum cleaner]
        [9]  task array       - 任務指令陣列 (str) / task array
        [10] mission error    - 錯誤訊息 (str) / error message
        [11] start floor      - 任務起始樓層 (str) / start floor of the mission
        [12] work time        - 任務已執行時間(秒) (str) / elapsed working time (seconds)
        [13] work distance    - 任務已行走距離 (str) / travelled distance
        [14] group            - 任務群組編號，-1表示不屬於任何群組 (str) / group number, -1 means not in any group
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    print("unfinish ==> ")
    print("----------")
    if 'unfinish' in json_data['value']:
        unfinish_mission_list = json_data['value']['unfinish']
        for mission in unfinish_mission_list:
            print("mission index="     , mission[0]) # 格式為字串(str) / str
            print("task step="         , mission[1]) # 格式為字串(str) / str
            print("AGV name="          , mission[2]) # 格式為字串(str) / str
            print("start time="        , mission[3]) # 格式為字串(str) / str
            print("using time="        , mission[4]) # 格式為字串(str) / str
            print("booking id & time=" , mission[5]) # 格式為字串(str) / str
            print("cancel id & time="  , mission[6]) # 格式為字串(str) / str
            print("AGV type="          , mission[7]) # 格式為字串(str) / str
            print("AGV mode="          , mission[8]) # 格式為字串(str) / str
            print("task array="        , mission[9]) # 格式為字串(str) / str
            print("mission error="     , mission[10])# 格式為字串(str) / str
            print("start floor="       , mission[11])# 格式為字串(str) / str
            print("work time="         , mission[12])# 格式為字串(str) / str
            print("work distance="     , mission[13])# 格式為字串(str) / str
            print("group="             , mission[14])# 格式為字串(str)，任務群組編號，-1表示不屬於任何群組
                                                     # str, group number, -1 means not in any group
            print("==========")

    print("finish ==> ")
    print("----------")
    if 'finish' in json_data['value']:
        finish_mission_list = json_data['value']['finish']
        for mission in finish_mission_list:
            print("mission index="     , mission[0]) # 格式為字串(str) / str
            print("task step="         , mission[1]) # 格式為字串(str) / str
            print("AGV name="          , mission[2]) # 格式為字串(str) / str
            print("start time="        , mission[3]) # 格式為字串(str) / str
            print("using time="        , mission[4]) # 格式為字串(str) / str
            print("booking id & time=" , mission[5]) # 格式為字串(str) / str
            print("cancel id & time="  , mission[6]) # 格式為字串(str) / str
            print("AGV type="          , mission[7]) # 格式為字串(str) / str
            print("AGV mode="          , mission[8]) # 格式為字串(str) / str
            print("task array="        , mission[9]) # 格式為字串(str) / str
            print("mission error="     , mission[10])# 格式為字串(str) / str
            print("start floor="       , mission[11])# 格式為字串(str) / str
            print("work time="         , mission[12])# 格式為字串(str) / str
            print("work distance="     , mission[13])# 格式為字串(str) / str
            print("group="             , mission[14])# 格式為字串(str)，任務群組編號，-1表示不屬於任何群組
                                                     # str, group number, -1 means not in any group
            print("==========")

except:
    print("The POST JSON format has error!")
