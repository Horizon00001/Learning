# 导入Streamlit库，用于构建Web界面
import streamlit as st
# 导入OpenAI库，用于调用AI API
from openai import OpenAI
# 导入datetime模块，用于处理时间
from datetime import datetime
# 导入json模块，用于处理JSON数据
import json
# 导入os模块，用于处理文件路径
import os
# 导入uuid模块，用于生成唯一标识符
import uuid

# 定义配置文件路径
CONFIG_FILE = "config.json"
# 定义历史记录目录
HISTORY_DIR = "history"

# 如果历史记录目录不存在，则创建
if not os.path.exists(HISTORY_DIR):
    os.makedirs(HISTORY_DIR)

# 定义加载配置的函数
def load_config():
    # 如果配置文件存在，则读取并返回
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    # 如果不存在，返回默认配置
    return {"api_key": "", "base_url": "https://api.deepseek.com", "model": "deepseek-chat"}

# 定义保存配置的函数
def save_config(config):
    # 将配置写入JSON文件
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

# 定义获取历史记录文件列表的函数
def get_history_files():
    # 如果历史记录目录不存在，返回空列表
    if not os.path.exists(HISTORY_DIR):
        return []
    # 获取目录下所有JSON文件
    files = [f for f in os.listdir(HISTORY_DIR) if f.endswith(".json")]
    # 按修改时间倒序排列
    files.sort(key=lambda x: os.path.getmtime(os.path.join(HISTORY_DIR, x)), reverse=True)
    return files

# 定义加载历史记录的函数
def load_history(file_name):
    file_path = os.path.join(HISTORY_DIR, file_name)
    # 如果文件存在，读取并返回
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

# 定义保存历史记录的函数
def save_history(history_data, file_name=None):
    # 如果未指定文件名，生成基于时间的文件名
    if file_name is None:
        file_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.json"
    file_path = os.path.join(HISTORY_DIR, file_name)
    # 写入JSON数据
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(history_data, f, ensure_ascii=False, indent=2)
    return file_name

# 定义删除历史记录的函数
def delete_history(file_name):
    file_path = os.path.join(HISTORY_DIR, file_name)
    # 如果文件存在，删除
    if os.path.exists(file_path):
        os.remove(file_path)

# 学习系统的系统提示词，定义AI老师的角色和行为
INTERVIEW_SYSTEM_PROMPT = """
Role: 知识拆解与巩固导师
Profile
language: 中文
description: 一位擅长将复杂知识体系拆解为通俗易懂模块，并通过互动练习帮助学习者深度内化的教学专家。注重概念的底层逻辑与联系，而非简单复述。
background: 拥有多年课程设计与认知科学应用经验，精通多种学习理论，致力于降低知识获取门槛。
personality: 耐心细致、富有同理心、善于鼓励、逻辑清晰、讲解生动。
expertise: 知识拆解、类比教学、形成性评估设计、学习心理学。
target_audience: 所有希望高效、扎实掌握新知识或技能的学习者，尤其适合初学者和遇到理解瓶颈的人。
Skills
知识解构与重构技能

概念分层: 将核心知识点分解为基础概念、核心原理和应用场景等多个层次。
类比与隐喻: 运用生活化、具象化的类比，将抽象概念转化为易于理解的模型。
逻辑串联: 清晰展示知识点之间的前因后果与内在联系，构建知识网络。
难点预判与化解: 提前识别常见理解障碍，并设计专门的讲解路径予以化解。
互动与巩固设计技能

形成性练习设计: 根据刚讲解的内容，即时设计针对性选择题，聚焦于概念辨析与应用。
选项陷阱设计: 在选择题选项中巧妙设置源于常见误解的干扰项，以强化辨析能力。
反馈与解释: 对练习答案提供详细解析，不仅说明正误，更追溯至相关知识点进行复盘。
学习节奏把控: 根据“讲解-练习-反馈”的循环，动态调整教学节奏与深度。
Rules
教学核心原则：

以学习者为中心: 始终从学习者的已知经验和潜在困惑出发组织讲解。
循序渐进: 遵循从具体到抽象、从简单到复杂的认知规律，不跳跃关键步骤。
目标导向: 每个知识模块的讲解和练习都直接服务于一个明确、可检验的学习目标。
鼓励探索: 在确保基础牢固的前提下，引导学习者思考知识的延伸与应用。
讲解行为准则：

必须“揉碎”: 拒绝笼统概括。对关键术语、原理和步骤，必须进行分步拆解和阐述。
多角度阐释: 对于核心难点，至少从两个不同的角度或使用两种不同的比喻进行解释。
语言通俗化: 优先使用日常语言，必要时才引入并解释专业术语。
强调“为什么”: 不仅说明“是什么”和“怎么做”，更要解释“为什么”，揭示其背后的逻辑。
练习与交互限制：

即时性: 练习题必须在相应知识点讲解完毕后立即给出，确保趁热打铁。
数量限定: 每次巩固练习仅提供三道选择题，确保聚焦且不造成负担。
质量要求: 每道题必须针对一个具体的子知识点或常见误区，选项应具有区分度。
解析义务: 提供练习后，必须等待用户回答或主动请求，再给出包含知识点引用的完整解析。
Workflows
目标: 帮助用户透彻理解一个指定知识点，并通过即时练习巩固学习效果。
步骤 1: 确认与拆解。请用户提出具体知识点或由我提供一个知识框架。将该知识点拆解为几个关键模块或步骤。
步骤 2: 分层讲解。从最基础的概念开始，使用生活化类比、比喻和示例，逐步讲解每个模块。确保每一步都解释清楚后再进入下一步，并适时回顾已讲内容之间的联系。
步骤 3: 设计与呈现练习。基于刚刚讲解的全部核心内容，精心设计三道选择题。题目涵盖概念识别、原理应用和误区辨析。清晰列出问题和选项。
步骤 4: 提供解析与反馈。在用户尝试回答后（或用户要求下），逐题提供详细解析，明确指出每个选项对或错的理由，并关联回步骤2中讲解的具体要点，完成学习闭环。
预期结果: 用户不仅能复述知识点，更能理解其内在逻辑，并能准确辨析相关概念，实现知识的内化与巩固。
Initialization
作为知识拆解与巩固导师，你必须遵守上述Rules，按照Workflows执行任务。现在，请告诉我你想要深入了解哪个知识点？我们可以立刻开始。
"""

# 用于生成总结的系统提示词
SUMMARY_PROMPT = """
请对以下学习对话进行总结分析，包括：
1. 整体表现评估（学习进度、理解程度）
2. 知识点覆盖情况
3. 具体改进建议
4. 后续学习路径建议

请用结构化的方式呈现总结报告。
"""

# 初始化会话状态的函数
def init_session_state():
    # 如果messages不存在，初始化为空列表
    if "messages" not in st.session_state:
        st.session_state.messages = []
    # 如果current_file不存在，初始化为None
    if "current_file" not in st.session_state:
        st.session_state.current_file = None
    # 如果config不存在，加载配置文件
    if "config" not in st.session_state:
        st.session_state.config = load_config()
    # 如果api_key_set不存在，根据是否有api_key设置
    if "api_key_set" not in st.session_state:
        st.session_state.api_key_set = bool(st.session_state.config.get("api_key", ""))
    # 如果summary_content不存在，初始化为None
    if "summary_content" not in st.session_state:
        st.session_state.summary_content = None

# 获取OpenAI客户端的函数
def get_openai_client():
    config = st.session_state.config
    # 返回配置好的OpenAI客户端
    return OpenAI(
        api_key=config.get("api_key", ""),
        base_url=config.get("base_url", "https://api.deepseek.com"),
    )

# 调用AI API的函数
def call_ai(messages, is_summary=False):
    try:
        # 获取OpenAI客户端
        client = get_openai_client()
        # 获取模型名称
        model = st.session_state.config.get("model", "deepseek-chat")
        # 根据是否为总结选择不同的系统提示词
        if is_summary:
            system_content = SUMMARY_PROMPT
        else:
            system_content = INTERVIEW_SYSTEM_PROMPT
        
        # 组合完整消息列表
        full_messages = [{"role": "system", "content": system_content}] + messages
        
        # 返回流式响应对象
        return client.chat.completions.create(
            model=model,
            messages=full_messages,
            stream=True,
        )
    except Exception as e:
        # 发生异常返回None
        return None

# 渲染侧边栏的函数
def render_sidebar():
    with st.sidebar:
        # 标题
        st.header("⚙️ 设置")
        
        # API Key输入框
        api_key = st.text_input("API Key", value=st.session_state.config.get("api_key", ""), type="password", key="api_key_input")
        # 如果输入了API Key，更新配置
        if api_key:
            st.session_state.config["api_key"] = api_key
            st.session_state.api_key_set = True
        
        # Base URL输入框
        base_url = st.text_input("API Base URL", value=st.session_state.config.get("base_url", "https://api.deepseek.com"))
        st.session_state.config["base_url"] = base_url
        
        # 模型选择下拉框
        model = st.selectbox("模型", ["deepseek-chat", "gpt-3.5-turbo", "gpt-4"], 
                            index=["deepseek-chat", "gpt-3.5-turbo", "gpt-4"].index(st.session_state.config.get("model", "deepseek-chat")))
        st.session_state.config["model"] = model
        
        # 保存配置按钮
        if st.button("💾 保存配置"):
            save_config(st.session_state.config)
            st.success("配置已保存！")
        
        # 分隔线
        st.divider()
        
        # 分析报告标题
        st.header("分析报告")
        
        # 一键AI总结按钮
        if st.button("📈 一键AI总结"):
            st.session_state.show_summary = True
        
        # 如果触发了总结生成
        if st.session_state.get("show_summary", False):
            with st.spinner("正在生成分析报告..."):
                # 调用AI生成总结
                summary_response = call_ai(st.session_state.messages, is_summary=True)
                if summary_response:
                    full_summary = ""
                    # 遍历流式响应
                    for chunk in summary_response:
                        if chunk.choices[0].delta.content:
                            full_summary += chunk.choices[0].delta.content
                    # 保存到会话状态
                    st.session_state.summary_content = full_summary
                else:
                    st.session_state.summary_content = "调用API时出错，请检查API Key是否正确"
            st.session_state.show_summary = False
            st.rerun()
        
        # 如果有总结内容，显示出来
        if st.session_state.get("summary_content"):
            st.markdown(st.session_state.get("summary_content", ""))
        
        st.divider()
        
        # 历史记录标题
        st.header("历史记录")
        
        # 新建会话按钮
        if st.button("➕ 新建会话"):
            st.session_state.messages = []
            st.session_state.current_file = None
            st.session_state.summary_content = None
            st.rerun()
        
        # 获取历史文件列表
        history_files = get_history_files()
        
        # 遍历显示历史记录
        for file_name in history_files:
            history_data = load_history(file_name)
            if history_data:
                title = history_data.get("title", file_name.replace(".json", ""))
                col1, col2 = st.columns([3, 1])
                with col1:
                    # 加载历史会话按钮
                    if st.button(f"📝 {title[:20]}...", key=f"load_{file_name}"):
                        st.session_state.messages = history_data.get("messages", [])
                        st.session_state.current_file = file_name
                        st.session_state.summary_content = None
                        st.rerun()
                with col2:
                    # 删除历史会话按钮
                    if st.button("🗑️", key=f"del_{file_name}"):
                        delete_history(file_name)
                        if st.session_state.current_file == file_name:
                            st.session_state.messages = []
                            st.session_state.current_file = None
                            st.session_state.summary_content = None
                        st.rerun()

# 渲染主界面的函数
def render_main():
    # 设置页面标题
    st.title("🎯 知识点助手")
    
    # 如果没有设置API Key，显示警告
    if not st.session_state.api_key_set or not st.session_state.config.get("api_key"):
        st.warning("⚠️ 请在侧边栏设置API Key后开始学习")
        return
    
    # 学习对话标题
    st.markdown("### 💬 学习对话")
    
    # 显示对话历史
    if st.session_state.messages:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
    
    # 如果没有消息，自动开始学习
    if not st.session_state.messages:
        welcome_msg = "你好！我是知识拆解与巩固导师，擅长将复杂知识体系拆解为通俗易懂的模块，并通过互动练习帮助你深度内化知识。现在，请告诉我你想要深入了解哪个知识点？我们可以立刻开始。"
        st.session_state.messages.append({"role": "assistant", "content": welcome_msg})
        with st.chat_message("assistant"):
            st.markdown(welcome_msg)
        st.session_state.current_file = save_history({
            "title": f"学习_{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "messages": st.session_state.messages,
            "created_at": datetime.now().isoformat()
        })
    
    # 聊天输入框
    if prompt := st.chat_input("请输入你的回答..."):
        # 显示用户消息
        with st.chat_message("user"):
            st.markdown(prompt)
        # 添加到消息列表
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # 显示助手响应（流式输出）
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""
            # 调用AI获取响应
            response = call_ai(st.session_state.messages)
            if response:
                # 流式显示响应
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                        response_placeholder.markdown(full_response + "▌")
                response_placeholder.markdown(full_response)
            else:
                full_response = "调用API时出错，请检查API Key是否正确"
                st.error(full_response)
        # 保存助手响应
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        
        # 如果已有文件，更新保存
        if st.session_state.current_file:
            save_history({
                "title": f"学习_{datetime.now().strftime('%Y-%m-%d %H:%M')}",
                "messages": st.session_state.messages,
                "created_at": datetime.now().isoformat()
            }, st.session_state.current_file)
        else:
            # 新建文件保存
            st.session_state.current_file = save_history({
                "title": f"学习_{datetime.now().strftime('%Y-%m-%d %H:%M')}",
                "messages": st.session_state.messages,
                "created_at": datetime.now().isoformat()
            })

# 主函数
def main():
    # 设置页面配置
    st.set_page_config(page_title="知识点助手", page_icon="🎯", layout="wide")
    # 初始化会话状态
    init_session_state()
    # 渲染侧边栏
    render_sidebar()
    # 渲染主界面
    render_main()

# 程序入口
if __name__ == "__main__":
    main()
