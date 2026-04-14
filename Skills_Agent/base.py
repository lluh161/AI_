from pydantic import BaseModel, Field
from typing import Optional, Any

#统一入参/出参Schema
class BaseSkillInput(BaseModel):
    pass

class BaseSkillOutput(BaseModel):
    success: bool # 技能执行是否成功
    msg: str # 执行结果描述
    data: Optional[Any] =None # 业务结果数据

#BaseSkill基类
class BaseSkill:
    skill_name: str
    skill_desc: str
    input_schema: type[BaseSkillInput]
    output_schema: type[BaseSkillOutput]

    def run(self, params: BaseSkillInput) -> BaseSkillOutput:
        raise NotImplementedError("子类必须实现run方法")
  
# Skill 架构 = C++ 的封装 + 继承 + 多态 + 抽象基类
# BaseSkill = 抽象父类
# HelloSkill = 子类
# run () = 封装函数
# Input/Output = 结构体