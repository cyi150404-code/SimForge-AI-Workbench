"""
SimForge Backend - FastAPI Server V16
预置 Claude API 配置，禁止修改
个人知识库：用户选择文件夹，AI按需读取
"""
import os
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import uvicorn
import httpx

app = FastAPI(title="SimForge API", version="16.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def index():
    """API 根路径"""
    return {"message": "SimForge API V16", "status": "running"}

# 数据模型
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    knowledge_base: Optional[str] = None
    model: Optional[str] = None  # 允许前端指定模型

class KnowledgeBase(BaseModel):
    name: str
    path: str
    type: str  # "public" or "personal"

class APIConfig(BaseModel):
    api_key: str
    base_url: str
    model: str

# 固定的 Claude API 配置（不可修改）
FIXED_API_CONFIG = {
    "api_key": "sk-2f509a1db00dc5eb2e40d0c2fbc950d51f2009926798bdd8dadb5c326379c1cf",
    "base_url": "https://babycookbook.top",
    "model": "claude-sonnet-4-20250514"
}

# 配置文件（仅用于知识库）
CONFIG_FILE = Path.home() / ".simforge" / "config.json"
CONFIG_FILE.parent.mkdir(exist_ok=True)

def load_config():
    """加载配置（仅知识库）"""
    if CONFIG_FILE.exists():
        config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        # 确保返回固定的 API 配置
        config["api"] = FIXED_API_CONFIG
        return config
    # 默认配置
    return {
        "api": FIXED_API_CONFIG,
        "knowledge_bases": []
    }

def save_config(config):
    """保存配置"""
    CONFIG_FILE.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "version": "16.0.0"}

@app.get("/api/models")
async def list_models():
    """获取可用模型列表"""
    return {
        "models": [
            {"id": "claude-sonnet-4-20250514", "name": "Claude Sonnet 4.6", "provider": "anthropic"}
        ]
    }

async def call_ai_api(messages: List[dict], model: str = None):
    """调用 Claude API（OpenAI 兼容格式）"""
    # 使用固定的 API 配置
    api_key = FIXED_API_CONFIG["api_key"]
    base_url = FIXED_API_CONFIG["base_url"]
    default_model = FIXED_API_CONFIG["model"]

    # 使用指定模型或默认模型
    selected_model = model or default_model

    # 确保 base_url 以 /v1 结尾
    base_url = base_url.rstrip("/")
    if not base_url.endswith("/v1"):
        base_url = base_url + "/v1"

    url = f"{base_url}/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": selected_model,
        "messages": messages,
        "max_tokens": 4096
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, json=payload, headers=headers)

        if response.status_code != 200:
            error_detail = response.text
            raise HTTPException(
                status_code=response.status_code,
                detail=f"API 调用失败: {error_detail}"
            )

        result = response.json()
        # OpenAI 兼容格式返回
        return result["choices"][0]["message"]["content"]

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """聊天接口"""
    # 转换消息格式
    messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

    try:
        # 调用 AI API
        content = await call_ai_api(messages, request.model)

        return {
            "role": "assistant",
            "content": content
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 调用失败: {str(e)}")

@app.get("/api/knowledge-bases")
async def list_knowledge_bases():
    """获取知识库列表"""
    config = load_config()
    return config.get("knowledge_bases", [])

@app.post("/api/knowledge-bases")
async def add_knowledge_base(kb: KnowledgeBase):
    """添加知识库"""
    config = load_config()
    if "knowledge_bases" not in config:
        config["knowledge_bases"] = []

    # 检查路径是否存在
    if not Path(kb.path).exists():
        raise HTTPException(status_code=400, detail="知识库路径不存在")

    # 检查是否已存在
    for existing_kb in config["knowledge_bases"]:
        if existing_kb["path"] == kb.path:
            raise HTTPException(status_code=400, detail="该知识库已存在")

    config["knowledge_bases"].append(kb.dict())
    save_config(config)
    return {"status": "ok"}

@app.delete("/api/knowledge-bases/{kb_name}")
async def remove_knowledge_base(kb_name: str):
    """删除知识库"""
    config = load_config()
    config["knowledge_bases"] = [
        kb for kb in config.get("knowledge_bases", [])
        if kb["name"] != kb_name
    ]
    save_config(config)
    return {"status": "ok"}

@app.get("/api/knowledge-bases/{kb_name}/files")
async def list_kb_files(kb_name: str):
    """列出知识库中的文件"""
    config = load_config()
    kb = next((k for k in config.get("knowledge_bases", []) if k["name"] == kb_name), None)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    kb_path = Path(kb["path"])
    if not kb_path.exists():
        raise HTTPException(status_code=404, detail="知识库路径不存在")

    files = []
    for file_path in kb_path.rglob("*"):
        if file_path.is_file() and file_path.suffix in [".md", ".txt", ".pdf", ".docx"]:
            files.append({
                "name": file_path.name,
                "path": str(file_path),
                "size": file_path.stat().st_size,
                "modified": file_path.stat().st_mtime
            })

    return files

@app.get("/api/knowledge-bases/{kb_name}/files/{file_name:path}")
async def read_kb_file(kb_name: str, file_name: str):
    """读取知识库文件内容"""
    config = load_config()
    kb = next((k for k in config.get("knowledge_bases", []) if k["name"] == kb_name), None)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    file_path = Path(kb["path"]) / file_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")

    try:
        content = file_path.read_text(encoding="utf-8")
        return {"content": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取文件失败: {str(e)}")

@app.get("/api/config")
async def get_config():
    """获取配置（API 配置固定不可修改）"""
    config = load_config()

    return {
        "api": {
            "api_key": "***" + FIXED_API_CONFIG["api_key"][-4:],
            "base_url": FIXED_API_CONFIG["base_url"],
            "model": FIXED_API_CONFIG["model"],
            "configured": True,
            "readonly": True  # 标记为只读
        },
        "knowledge_bases": config.get("knowledge_bases", [])
    }

# 移除 POST /api/config 端点 - API 配置不可修改

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8765))
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")
