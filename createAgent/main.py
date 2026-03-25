import json
from openai import OpenAI

class SimpleAgent:
    def __init__(self, client, model="gpt-4"):
        self.client = client
        self.model = model
        self.tools = []
        self.messages = []
        
    def add_tool(self, name, func, description):
       """ 注册一个工具 """
       self.tools[name] = {
           "function": func,
           "description": description
       }
    
    def run (self, task, max_steps=5):
        """任务执行"""
        self.messages = [{
            "role": "user",
            "content": task
        }]
        
        for step in range(max_steps):
            decision = self._call_llm()
            
            if decision['type'] == "answer":
                return decision["content"]
            tool_name = decision["tool"]
            tool_input = decision["input"]
            result = self.tools[tool_name]["function"](tool_input)
            
            self.messages.append({
                "role": "assistant",
                "content": f"工具{tool_name}的输入是{tool_input}，输出是{result}"
            })
        return "超过最大步数"
    
    def _call_llm(self): 
        """调用LLM获取决策"""
        tool_list = "\n".join([
            f"- {name}: {info['description']}"
            for name, info in self.tools.items()
        ])
        
        system = f"""你有这些工具：
{tool_list}
回复JSON格式：
使用工具：{{"type": "tool", "tool": "工具名", "input": "参数"}}
给出答案：{{"type": "answer", "content": "答案内容"}}"""

        msgs = [{
            "role": "system",
            "content": system
        }] + self.messages
        
        response = self.client.chat.completions.create(
            model=self.model, messages=msgs
        )
        
        return json.loads(response.choices[0].message.content)
    def search(query):
        # 模拟搜索工具
        return f"搜索「'{query}'」的结果：今天北京晴天，25度"
    def calculate(expr):
        # 模拟计算工具
        return str(eval(expr))
    
    client = OpenAI(api_key="your_api_key")
    agent = SimpleAgent(client)
    
    # 注册工具
    
    agent.add_tool("search", search, "搜索互联网")
    agent.add_tool("calculate", calculate, "计算表达式")
    
    # 运行结果
    result = agent.run("北京天气")
    print(result)