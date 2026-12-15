import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random


url = "http://127.0.0.1:6600"+"/set_mission"
payload = { "start_time":float( time.time() ),    # 格式為float，西元1970年後所經過的浮點秒數(UTC)
                                                  # float, seconds elapsed since 1970-01-01 (UTC epoch time)
            "using_time":float(300),              # 格式為float，任務預計使用的浮點秒數
                                                  # float, expected mission duration in seconds
            "userid":int(15938),                  # 格式為int，下命令者的userid
                                                  # int, userid of the person who sends the command
            "robot_type":int(0),                  # 格式為int，欲使用的robot type (垃圾車、送餐車、送衣服車...)
                                                  # int, robot type to use (garbage cart, food delivery cart, laundry cart...)
            "robot_mode":[0,0,0],                 # 格式為list，0 => off
                                                  #             1 => on
                                                  # [上UV燈、下UV燈、吸塵器]
                                                  # list, 0 => off, 1 => on
                                                  # [upper UV lamp, lower UV lamp, vacuum cleaner]

            "robot_name": "msi_a",                # 格式為str，指定機器的名字，如果有指定就只會挑選特定名稱的機器
                                                  # 空字串 "" 表示不指定，由console自動挑選
                                                  # str, robot name. If given, only the robot with this name is chosen
                                                  # Empty string "" means not specified, the console picks a robot

            # MissionScript指令格式
            # MissionScript command format
            #
            # 命令AMR使用設定好的Mission Script
            # Make the AMR run a pre-configured Mission Script
            #
            # ["MissionScript", "xxx", "EXTRA", ["-c","5"]]
            #
            # "xxx"      -> str，指定Mission Script的名稱
            #               str, name of the Mission Script
            #
            # "EXTRA"    -> str，指定從哪裡取得的Mission Script (可省略，省略時視為 "FMS")
            #               str, where the Mission Script comes from (optional, "FMS" if omitted)
            #               "FMS": 從FMS取得，FMS會將Mission Script還原成原本的各個Step (task array)
            #                      from the FMS; the FMS expands the Mission Script back into its steps (task array)
            #               "UPLOADED": 從上傳至AMR的Mission Script內取得
            #                           from the Mission Scripts uploaded to the AMR
            #               "EXTRA": 從AMR上EXTRA的內建資料夾取得
            #                        from the built-in EXTRA folder on the AMR
            #
            # ["-c","5"] -> List (Array) of str，可省略
            #               List (array) of str, optional
            #               輸入的ARGV參數，如果Mission Script允許輸入ARGV參數
            #               ARGV parameters passed in, if the Mission Script accepts ARGV parameters
            "task_arr":[ 
                         ["MissionScript", "A12"],
                         ["MissionScript", "A123", "FMS"],
                         ["MissionScript", "B50", "UPLOADED"],
                         ["MissionScript", "LiftUp", "EXTRA"],
                         ["MissionScript", "LiftDown", "EXTRA"],
                         ["MissionScript", "LiftDown", "EXTRA", ["-c","5"]]
                       ]
            }
r = requests.post(url, data=json.dumps(payload))
time.sleep(2.0)

# 回傳的字串
# Print the raw response text
print(r.text)

# 如果POST的JSON格式沒有錯誤，其指令回傳為JSON資料格式
# 若不是(例如回傳純文字 'fail')，則上面的輸入格式有誤，或指定的robot_name不存在
# If the POSTed JSON is valid, the response is in JSON format.
# If not (e.g. the plain text 'fail' is returned), the input above is wrong or the given robot_name does not exist.
try:
    json_data = r.json()

    '''
    回傳資料格式 / Response format
    {
        'result':'success',          # 會有'success'和'fail'兩字串，'success' 代表任務新增成功
                                     #                              'fail'    代表任務新增失敗
                                     # 'success' or 'fail'. 'success' => the mission was added
                                     #                      'fail'    => the mission was not added

        'value': 3                   # 有可能是'數字'或'字串'
                                     # Either a number or a string
                                     #
                                     # 數字 0,1,2,3... => 指派成功的task id
                                     # Number 0,1,2,3... => id of the added task
                                     #
                                     # 字串 "xxxxx" => 無法指派的原因
                                     # String "xxxxx" => reason why the mission could not be added
                                     #   "Cannot parse JSON, the format is wrong!" => POST的內容不是合法的JSON
                                     #                                                The POST body is not valid JSON
                                     #   "Mission manager is stopped" => console的Mission Manager沒有在執行
                                     #                                   The Mission Manager of the console is not running
                                     #   "No given task array" => 沒有給 "task_arr"
                                     #                            "task_arr" is missing
                                     #   "'<指令名稱>' ..." => task_arr裡某個步驟的格式有誤，或找不到目的地/充電站/軌跡，字串內會說明原因
                                     #   "'<command>' ..."  => A step in task_arr is malformed, or its target/dock/rail is not found;
                                     #                         the string explains the reason
                                     #   "unknown command or array format error: ..." => 不支援的指令名稱
                                     #                                                   Unsupported command name
                                     #   "task array type error" => task_arr的格式有誤(必須是list)
                                     #                              task_arr must be a list
                                     #   "task array empty" => task_arr是空的
                                     #                         task_arr is empty
                                     #   "task start time in past" => 指派任務的時間是在"過去"
                                     #                                start_time is in the past
                                     #   "task too many (N)" => 任務數量已達上限N
                                     #                          Too many missions, the limit is N
                                     #   "no robot - found no name or type" => 找不到符合robot_name或robot_type的機器
                                     #                                         No robot matches robot_name / robot_type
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
