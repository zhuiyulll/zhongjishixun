import requests
import hmac
import hashlib
import time
import json

# 配置信息
APP_ID = "4746251136"  # shixun应用的APP ID
ACCESS_KEY = "你的Access Key"
SECRET_KEY = "你的Secret Key"
API_URL = "https://openspeech.bytedance.com/api/v2/asr/file"  # 豆包录音文件识别接口


def generate_signature(access_key, secret_key, timestamp):
    """生成火山引擎API签名"""
    string_to_sign = f"{access_key}\n{timestamp}"
    signature = hmac.new(
        secret_key.encode("utf-8"),
        string_to_sign.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    return signature


def recognize_audio_file(audio_path):
    # 生成签名
    timestamp = str(int(time.time()))
    signature = generate_signature(ACCESS_KEY, SECRET_KEY, timestamp)

    # 请求头
    headers = {
        "X-Appid": APP_ID,
        "X-Timestamp": timestamp,
        "X-Signature": signature,
        "Content-Type": "multipart/form-data"
    }

    # 构造请求体（音频文件）
    with open(audio_path, "rb") as f:
        data = {
            "audio": f,
            "language": "zh_cn"  # 识别语言：中文
        }

        # 发送请求
        response = requests.post(API_URL, headers=headers, files=data)
        if response.status_code == 200:
            result = response.json()
            print("识别结果：", result.get("result", {}).get("transcription", "无结果"))
        else:
            print(f"请求失败：{response.status_code}，{response.text}")


# 调用示例（替换为你的音频文件路径）
recognize_audio_file("test_audio.wav")