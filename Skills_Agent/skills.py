# skills.py
from base import BaseSkill, BaseSkillInput, BaseSkillOutput
from pydantic import Field

# ----------------------
# SQL 查询 Skill
# ----------------------
class SqlInput(BaseSkillInput):
    sql: str = Field(description="SQL查询语句")

class SqlQuerySkill(BaseSkill):
    skill_name = "sql_query"
    skill_desc = "执行SQL查询"
    input_schema = SqlInput
    output_schema = BaseSkillOutput

    def run(self, params: SqlInput) -> BaseSkillOutput:
        # 模拟执行SQL
        data = [{"id": 1, "name": "用户1"}, {"id": 2, "name": "用户2"}]
        return BaseSkillOutput(success=True, msg="SQL执行成功", data=data)

# ----------------------
# 文件读取 Skill
# ----------------------
class FileInput(BaseSkillInput):
    path: str = Field(description="文件路径")

class FileReadSkill(BaseSkill):
    skill_name = "file_read"
    skill_desc = "读取本地文件"
    input_schema = FileInput
    output_schema = BaseSkillOutput

    def run(self, params: FileInput) -> BaseSkillOutput:
        try:
            with open(params.path, "r", encoding="utf-8") as f:
                content = f.read()
            return BaseSkillOutput(success=True, msg="文件读取成功", data={"content": content})
        except Exception as e:
            return BaseSkillOutput(success=False, msg=f"文件读取失败: {str(e)}", data=None)

# ----------------------
# API 调用 Skill
# ----------------------
class ApiInput(BaseSkillInput):
    url: str = Field(description="请求地址")
    method: str = Field(default="GET", description="请求方法")

class ApiCallSkill(BaseSkill):
    skill_name = "api_call"
    skill_desc = "调用HTTP接口"
    input_schema = ApiInput
    output_schema = BaseSkillOutput

    def run(self, params: ApiInput) -> BaseSkillOutput:
        try:
            import requests
            if params.method.upper() == "GET":
                res = requests.get(params.url, timeout=10)
            else:
                return BaseSkillOutput(success=False, msg="不支持的方法", data=None)
            return BaseSkillOutput(success=True, msg="接口调用成功", data={"status_code": res.status_code})
        except Exception as e:
            return BaseSkillOutput(success=False, msg=f"接口调用失败: {str(e)}", data=None)