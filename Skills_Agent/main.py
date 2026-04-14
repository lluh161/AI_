# main.py
import sys
import os
# 把当前目录加入Python搜索路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from skills import SqlQuerySkill, FileReadSkill, ApiCallSkill

# ==========================
# 🧠 Agent 调度中枢（最终版）
# ==========================
class Agent:
    def __init__(self):
        self.skills = {
            "sql_query": SqlQuerySkill(),
            "file_read": FileReadSkill(),
            "api_call": ApiCallSkill()
        }

    def run_skill(self, skill_name: str, **params):
        skill = self.skills[skill_name]
        input_obj = skill.input_schema(**params)
        result = skill.run(input_obj)
        return result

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
    main()