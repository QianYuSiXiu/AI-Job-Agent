"""
【文件作用】：大模型 API 通信引擎（底层基础设施层）
【核心技术】：OpenAI SDK, httpx (忽略 VPN 代理), 正则清洗, 容错重试机制
"""

import os
import json
import httpx   # 用于自定义网络 HTTP 客户端，控制代理行为
import re      # 👈 新增引入正则表达式库
import time   # 👈 1. 引入 time 时间库
from openai import OpenAI
from dotenv import load_dotenv
from json_repair import repair_json  # 导入修复库

# 该文件左右

# 出错点：1. 挂着VPN代理访问大模型出错
# 2. 大模型返回的字数超限制，被截断了
# 3. 大模型返回的JSON格式不标准，需要清洗


# 加载当前目录下的 .env 环境变量文件中的 LLM_API_KEY 等配置
load_dotenv()

# 1. 辅助函数：清洗大模型输出文本
def clean_json_text(text:str)->str:
    """
    【作用】：剥离大模型返回文本中的 Markdown 伪代码标记（如 ```json ... ```）
    【原理】：使用正则表达式捕获 ``` 内部的纯 JSON 字符串
    """
    text = text.strip()         # 去除首尾多余空格/换行
    # 正则表达式解释：
    # ```(?:json)?  : 匹配 ```json 或 ```
    # \s*([\s\S]*?) : 贪婪匹配并捕获里面的任意多行文本内容
    # \s*```        : 匹配结尾的 ```
    pattern = r"```(?:json)?\s*([\s\S]*?)\s*```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        # 如果搜到了 Markdown 包裹标记，只提取小括号内捕获的纯 JSON 字符串
        text = match.group(1).strip()

    # 2. 强行提取最外层的 '{' 和 '}' 之间的内容，排除前后的文字废话
    start = text.find('{')
    end = text.rfind('}')
    if start != -1 and end != -1 and end > start:
        text = text[start:end + 1]

    return text

# 2. LLMClient 通用客户端封装类
# 封装OpenAI SDK通用客户端，链接模型api
class LLMClient:
    """
    【作用】：统一管理与各大模型提供商（硅基流动/DeepSeek/Qwen）的网络通信
    【优点】：解耦具体模型厂商，后续更换大模型只需修改 .env 配置，无需改动代码
    """
    def __init__(self):
        # 1. 从环境变量中读取配置，读不到则使用后方的默认值
        self.api_key = os.getenv("LLM_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL",
                                  "https://api.siliconflow.cn/v1")
        self.model = os.getenv("LLM_MODEL_NAME", "Qwen/Qwen2.5-7B-Instruct")

        # 👈 增加这行打印！重启时能亲眼看到当前到底用的是哪个大模型！
        print(f"\n[🤖 AI 引擎启动] 当前读取环境变量成功！生效的模型名称为: 【{self.model}】\n")

        # 2. 防错校验：如果 API Key 为空，程序在初始化阶段主动拦截并报错
        if not self.api_key:
            raise ValueError("警告：请配置有效的API_KEY")

        # 3. 网络代理修复（核心工程技巧）：
        # trust_env=False 告诉 httpx 强制忽略 Windows/WSL 的系统 VPN/梯子代理，
        # 直连国内的硅基流动服务器，解决 EOF occurred in violation of protocol SSL 错误。
        # 修复：trust_env=False 告诉 httpx 忽略系统代理，直连硅基流动 API
        http_client = httpx.Client(trust_env=False)

        # 实例化官方OpenAI客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            http_client = http_client   # 传入自定义的网络客户端
        )

    def chat_structured(self,system_prompt,
                        user_prompt: str,retries:int = 3) -> dict:
        """
            【作用】：向大模型发起结构化对话，支持“防截断 + 正则清洗 + 自动重试自愈”
            【参数】：
                   system_prompt : 系统人设规则
                   user_prompt   : 用户具体问题/数据
                   retries       : 最大重试次数（默认 2 次，即最多调用 3 次）
            【返回】：解析后的 Python 字典
        """

        for attempt in range(retries + 1):   # 尝试调用API，最多重试retries次
            try:
                print(f"[🤖 AI 引擎] 正在调用大模型API，第 {attempt + 1} 次...")
                # 调用 OpenAI 接口发起对话补全请求
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},   # 规则
                        {"role": "user", "content": user_prompt}        # 数据
                    ],
                    # 强制输出JSON格式
                    response_format={"type": "json_object"}, # 开启 JSON 强制输出模式
                    temperature=0.5,                         # 👈 核心修复：从 0.2 调至 0.5，破除低温度下 Token 贪婪重复死循环！
                    max_tokens=4096,  # 关键修复 1：扩大生成 Token 上限，防止文本中途被截断！
                    timeout=120.0      # 设置 120 秒超时，防止网络卡死无响应，也防止太短大模型来不及
                )
                # 提取大模型返回的文本内容
                raw_content = response.choices[0].message.content or ""
                # 关键修复 2：正则清洗去掉'''json....'''这种markdown格式
                clean_json = clean_json_text(raw_content)

                # 关键修复 3：先尝试原生解析，如果失败则使用 json_repair 进行自动修复
                try:
                    result_dict = json.loads(clean_json)
                    print(f"[🤖 AI 引擎] 大模型生成完毕！正在返回结果...")
                    return result_dict
                except json.JSONDecodeError as json_err:
                    print(f"[⚠️ 警告] 原生 JSON 解析失败: {json_err}，尝试使用 json_repair 修复破损结构...")
                    # 调用 repair_json 修复缺少逗号、引号码、未转义字符等坏结构
                    repaired_str = repair_json(clean_json)
                    result_dict = json.loads(repaired_str)

                    print(f"[🤖 AI 引擎] JSON 结构自动修复成功！正在返回结果...")
                    return result_dict

                # 将纯 JSON 字符串反序列化解析为 Python 字典
                result_dict = json.loads(clean_json)
                print(f"[🤖 AI 引擎] 大模型生成完毕！正在返回结果...")
                return result_dict

            # 捕获 JSON 解析异常或网络异常，记录日志并准备自动重试
            except Exception as e:
                print(f"[⚠️ 警告] 第 {attempt + 1} 次生成/解析失败: {e}")
                if attempt == retries:
                    print(f"[⚠️ 警告] 已达到最大重试次数 {retries}，程序即将崩溃退出！")
                    raise e
                # 👈 核心修复 2：触发异常（如 429 拥堵）时，强制休眠 2 秒再发起下一次重试！
                print("[⏳ 避让休眠] 远端 API 繁忙或网络波动，休眠 2 秒后尝试自动恢复...")
                time.sleep(2 * (attempt + 1))  # 第一次重试等2秒，第二次等4秒..

    """
        【作用】
        使用Function Calling调用大模型。
        与chat_structured区别：
            chat_structured:通过Prompt + JSON模式约束输出。
            chat_function_call:通过OpenAI Tool Schema强制模型调用指定函数，保证字段结构稳定。
        【参数】
        system_prompt:系统角色说明
        user_prompt:用户输入内容
        tools:Function Calling工具定义
        【返回】
         Python字典
        """

    def chat_function_call(
            self,
            system_prompt,
            user_prompt,
            tools
    ):

        print("[🤖 AI Function Calling] 正在调用大模型...")

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            tools=tools,
            tool_choice={
                "type": "function",
                "function": {
                    "name": "generate_report"
                }
            },
            temperature=0.5,    # 👈 核心修复：从 0.1 调至 0.5，破除低温度下 Qwen 的 Token 贪婪重复死循环（与 chat_structured 对齐）
            max_tokens=2048,    # 👈 核心修复：扩大生成 Token 上限，防止 arguments 长文本中途被截断导致 JSON 非法
            timeout=120
        )

        message = response.choices[0].message

        print("==============================")
        print(
            "Function Calling tool数量:",
            len(message.tool_calls or [])
        )
        if message.tool_calls:
            print(
                "调用函数:",
                message.tool_calls[0].function.name
            )
        print("==============================")

        if not message.tool_calls:
            print(
                "模型返回:",
                message.content
            )

            raise Exception(
                "模型未触发generate_report函数"
            )

        tool_call = message.tool_calls[0]

        arguments = tool_call.function.arguments
        print("==============================")
        print("Function arguments原文:")
        print(arguments)
        print("==============================")


        print(
            "[🤖 AI Function Calling] 参数生成完成"
        )

        # return json.loads(arguments)
        try:
            return json.loads(arguments)

        except json.JSONDecodeError as e:
            print( "[⚠️ Function Calling JSON解析失败:",e,"]")
            print("原始arguments:")
            print(arguments)
            repaired = repair_json(arguments)

            print( "[🤖 Function Calling JSON自动修复成功]" )

            return json.loads(repaired)



# 实例化单例对象，其他模块直接 `from app.core.llm import llm_client` 导入即可使用
llm_client = LLMClient()




















