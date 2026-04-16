import requests
import json
import os
from datetime import datetime

# ================= 配置区 =================
# 使用字典定义多个需要监控的网站：{"自定义名称": "网址"}
TARGET_URLS = {
    "91": "https://73806844.gallons74.vip/sFDbCYTmLK.php/index/login",
    "果六郎": "https://sys.gllguoliulang.com/store/login/index.html"
}

# 从环境变量读取 Webhook 链接 (GitHub Actions 安全方案)
# 如果你在自己服务器上跑，且代码不公开，也可以直接在这里写死：DINGTALK_WEBHOOK = "https://..."
DINGTALK_WEBHOOK = os.environ.get("DINGTALK_WEBHOOK") 
# ==========================================

def check_websites(urls_dict):
    """遍历检查所有网站状态，并生成 Markdown 格式的报告摘要"""
    results = []
    success_count = 0
    error_count = 0
    
    for name, url in urls_dict.items():
        try:
            # 设置 10 秒超时，防止某个死站卡住整个脚本
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                results.append(f"- **{name}**：✅ 正常 ")
                success_count += 1
            else:
                results.append(f"- **{name}**：⚠️ 异常 (状态码: {response.status_code}) ")
                error_count += 1
        except requests.exceptions.RequestException as e:
            # 捕获网络错误、超时等异常
            results.append(f"- **{name}**：❌ 失联 (无法访问) ")
            error_count += 1
            
    # 组装最终的 Markdown 文本
    report_text = f"**巡检总计**: {len(urls_dict)} 个站点\n\n"
    report_text += f"**正常**: {success_count} 个 | **异常/失联**: {error_count} 个\n\n"
    report_text += "---\n\n"  # Markdown 分割线
    report_text += "\n".join(results)
    
    return report_text

def send_dingtalk_msg(content):
    """发送 Markdown 格式消息到钉钉"""
    if not DINGTALK_WEBHOOK:
        print("未检测到 DINGTALK_WEBHOOK 环境变量。")
        print("=== 模拟输出通知内容 ===")
        print(content)
        return
        
    headers = {'Content-Type': 'application/json'}
    data = {
        "msgtype": "markdown",
        "markdown": {
            # 注意：如果钉钉机器人安全设置了自定义关键字“网站状态”，这里必须包含该词
            "title": "网站状态巡检报告", 
            "text": f"### 🌐 【网站状态巡检报告】\n"
                    f"> **时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    f"{content}"
        }
    }
    try:
        response = requests.post(DINGTALK_WEBHOOK, headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            print("通知发送成功")
        else:
            print(f"通知发送失败，钉钉返回: {response.text}")
    except Exception as e:
        print(f"请求发送异常: {e}")

if __name__ == "__main__":
    print("开始执行网站批量巡检...")
    report = check_websites(TARGET_URLS)
    send_dingtalk_msg(report)
