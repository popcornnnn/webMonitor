import requests
import json
import os
import sys
from datetime import datetime

# ================= 配置区 =================
# 1. 待监控网站字典
TARGET_URLS = {
    "91": "https://73806844.gallons74.vip/sFDbCYTmLK.php/index/login",
    "果六郎": "https://sys.gllguoliulang.com/store/login/index.html",
    # "测试": "http://journals.atree.org/"
}

# 2. 超时阈值（秒）
TIMEOUT_LIMIT = 10

# 3. 钉钉机器人配置
# 注意：安全设置中请务必添加关键词“网站状态”，否则会发送失败
DINGTALK_WEBHOOK = "https://oapi.dingtalk.com/robot/send?access_token=4132d07cd180a01dc5cf86d1095c65f9f357e59e77c11f0f9e631287f2ba5acb"
# ==========================================

def logger(msg):
    """带时间的日志输出，确保能实时看到运行进度"""
    now = datetime.now().strftime('%H:%M:%S')
    print(f"[{now}] {msg}", flush=True)

def monitor():
    logger("开始执行巡检任务...")
    
    results = []
    alive_count = 0
    timeout_count = 0
    fail_count = 0

    for name, url in TARGET_URLS.items():
        logger(f"正在检测: {name} ({url})...")
        try:
            # timeout=(连接超时, 读取超时)
            start_time = datetime.now()
            # 我们只需获取响应头即可判定存活，提高速度
            response = requests.get(url, timeout=(5, TIMEOUT_LIMIT), stream=True, verify=False)
            duration = (datetime.now() - start_time).total_seconds()
            
            logger(f"成功: {name} 耗时 {duration:.2f}s")
            results.append(f"- **{name}**：✅ 存活 (耗时 {duration:.2f}s)")
            alive_count += 1
            
        except requests.exceptions.Timeout:
            logger(f"警告: {name} 响应超过 {TIMEOUT_LIMIT}秒")
            results.append(f"- **{name}**：⏳ **超时** (超过{TIMEOUT_LIMIT}s未响应)")
            timeout_count += 1
        except Exception as e:
            logger(f"错误: {name} 无法访问 ({str(e)})")
            results.append(f"- **{name}**：❌ **失败** (无法建立连接)")
            fail_count += 1

    # 构造 Markdown 报告
    report = f"### 🌐 网站状态巡检报告\n" \
             f"> **检测时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n" \
             f"> **判定阈值**：{TIMEOUT_LIMIT}s\n\n" \
             f"**概览**：正常:{alive_count} | 超时:{timeout_count} | 失败:{fail_count}\n\n" \
             f"---\n" + "\n".join(results)
    
    return report

def send_to_dingtalk(content):
    if not DINGTALK_WEBHOOK:
        logger("错误：未找到 DINGTALK_WEBHOOK 环境变量，取消推送。")
        return

    headers = {'Content-Type': 'application/json'}
    payload = {
        "msgtype": "markdown",
        "markdown": {
            "title": "网站状态巡检", # 必须包含关键词
            "text": content
        }
    }
    
    try:
        logger("正在推送消息至钉钉...")
        res = requests.post(DINGTALK_WEBHOOK, data=json.dumps(payload), headers=headers, timeout=5)
        if res.status_code == 200:
            logger("钉钉推送成功！")
        else:
            logger(f"钉钉推送失败，返回码: {res.status_code}, 内容: {res.text}")
    except Exception as e:
        logger(f"推送过程发生异常: {e}")

if __name__ == "__main__":
    try:
        report_content = monitor()
        send_to_dingtalk(report_content)
        logger("任务全部完成。")
    except KeyboardInterrupt:
        logger("用户中止了运行。")
    except Exception as e:
        logger(f"脚本崩溃: {e}")
