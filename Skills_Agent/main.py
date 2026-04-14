# main.py
import sys
import os
import json
from openai import OpenAI
# 把当前目录加入Python搜索路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from skills import SqlQuerySkill, FileReadSkill, ApiCallSkill

# ==========================
# 🧠 Agent 调度中枢
# ==========================

# 初始化大模型客户端（替换成你的API Key和模型地址）
client = OpenAI(
    api_key="sk-c84851a1244643b68656b9fc18dffc19",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

class Agent:
    def __init__(self):
        self.skills = {
            "sql_query": SqlQuerySkill(),
            "file_read": FileReadSkill(),
            "api_call": ApiCallSkill()
        }
    
    # 导出技能列表（给大模型做Function Call）
    def get_skill_function_defs(self):
        functions = []
        for skill in self.skills.values():
            # 生成JSON Schema
            parameters = skill.input_schema.schema()
            functions.append({
                "name": skill.skill_name,
                "description": skill.skill_desc,
                "parameters": parameters
            })
        return functions

    def run_skill(self, skill_name: str, **params):
        skill = self.skills[skill_name]
        input_obj = skill.input_schema(**params)
        result = skill.run(input_obj)
        return result

    # ReAct循环，实现AI自动调度
    def run_react(self, user_task: str, max_steps: int = 5):
        # 1. 初始化对话历史
        messages = [
            {
                "role": "system",
                "content": f"""你是一个专业的任务调度Agent，负责拆解用户任务、调用工具、完成全流程自动化。
可用工具列表：{json.dumps(self.get_skill_function_defs(), ensure_ascii=False)}
你需要按照「推理→行动→观察」的循环执行任务，每次只输出一个工具调用，格式为JSON：
{{"thought": "你的推理过程", "tool_name": "要调用的工具名", "parameters": {{工具参数}}}}
如果任务完成，输出{{"thought": "任务完成", "tool_name": "finish", "parameters": {{}}}}"""
            },
            {"role": "user", "content": user_task}
        ]

        for step in range(max_steps):
            print(f"\n=== 第{step+1}步 ===")
            # 2. 调用大模型，获取推理和工具调用
            response = client.chat.completions.create(
                model="qwen-plus",  # 推荐：通义千问Plus，效果最好
                messages=messages,
                response_format={"type": "json_object"}
            )
            llm_output = json.loads(response.choices[0].message.content)
            print(f"🤔 大模型推理: {llm_output['thought']}")

            # 3. 任务完成，退出循环
            if llm_output.get("tool_name") == "finish":
                print("✅ 任务完成！")
                return messages

            # 4. 执行工具
            tool_name = llm_output["tool_name"]
            tool_params = llm_output["parameters"]
            print(f"🔧 执行工具: {tool_name}, 参数: {tool_params}")
            tool_result = self.run_skill(tool_name, **tool_params)
            print(f"📊 工具返回: {tool_result.model_dump_json(indent=2)}")

            # 5. 把工具结果喂给大模型，进入下一轮循环
            messages.append({
                "role": "assistant",
                "content": json.dumps(llm_output, ensure_ascii=False)
            })
            messages.append({
                "role": "user",
                "content": f"工具执行结果: {tool_result.model_dump_json(ensure_ascii=False)}"
            })

        print("⚠️ 达到最大步骤数，任务终止")
        return messages

# ==========================
# 🚀 主程序测试
# ==========================
def main():
    print("=== Agent 技能调度开始 ===")
    
    # 1. 创建 Agent
    agent = Agent()
    
    # 2. 执行 SQL 技能（正确传参方式）
    try:
        sql_result = agent.run_skill("sql_query", sql="SELECT * FROM users")
        print("SQL 执行结果:", sql_result.model_dump())
    except Exception as e:
        print("执行失败:", e)
    
    print("\n=== 请继续扩展其他技能 ===")


if __name__ == "__main__":
    agent = Agent()
    # 测试自然语言驱动
    agent.run_react("帮我读取当前目录下的test.txt文件，然后调用https://jsonplaceholder.typicode.com/todos/1接口获取数据")