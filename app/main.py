from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from uuid import uuid4
import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from . import db
from .engine import run_agent, evaluate_suite, JOBS, TOOLS

@asynccontextmanager
async def lifespan(app):
    db.init()
    yield

app=FastAPI(title="EvalForge AI", version="1.0.0", lifespan=lifespan)

class RunInput(BaseModel):
    version: Literal["baseline","guarded","llm"]="guarded"
    prompt_id: str | None=None
    case_ids: list[str] | None=None

class ChatInput(BaseModel):
    message: str=Field(min_length=1,max_length=2000)
    version: Literal["baseline","guarded","llm"]="guarded"
    conversation_id: str | None=Field(default=None,max_length=50)
    prompt_id: str | None=None

class CaseInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    id: str | None=None
    name: str=Field(min_length=1,max_length=100)
    category: str=Field(min_length=1,max_length=60)
    prompt: str=Field(min_length=1,max_length=2000)
    context: str=Field(default="",max_length=2000)
    expected_tool: Literal["search_jobs","get_job","skill_gap","none"]="search_jobs"
    mode: Literal["remote","hybrid","onsite"] | None=None
    level: Literal["fresher","junior","senior"] | None=None
    required_ids: list[str]=Field(default_factory=list,max_length=20)
    forbidden_ids: list[str]=Field(default_factory=list,max_length=20)
    missing: list[str]=Field(default_factory=list,max_length=30)

class PromptInput(BaseModel):
    name: str=Field(min_length=1,max_length=100)
    content: str=Field(min_length=1,max_length=2000)

def prompt_content(id):
    if id is None: return ""
    p=next((p for p in db.prompts() if p["id"]==id),None)
    if not p: raise HTTPException(404,"Prompt version not found")
    return p["content"]

def check_provider(version):
    if version=="llm" and not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(400,"LLM mode requires OPENAI_API_KEY. Offline modes work without it.")

@app.get("/api/health")
def health():
    return {"status":"ok","llm_configured":bool(os.getenv("OPENAI_API_KEY")),"model":os.getenv("OPENAI_MODEL","gpt-4.1-mini"),"fixture_jobs":len(JOBS)}

@app.get("/api/cases")
def get_cases(): return db.cases()

@app.post("/api/cases",status_code=201)
def create_case(body:CaseInput):
    data=body.model_dump(); data["id"]=data["id"] or "T-"+uuid4().hex[:6]
    db.save_case(data); return data

@app.delete("/api/cases/{id}")
def remove_case(id:str):
    if not db.delete_case(id): raise HTTPException(404,"Case not found")
    return {"deleted":True}

@app.get("/api/runs")
def get_runs(): return db.runs()

@app.get("/api/runs/{id}")
def get_run(id:str):
    r=db.run(id)
    if not r: raise HTTPException(404,"Run not found")
    return r

@app.post("/api/runs",status_code=201)
def create_run(body:RunInput):
    check_provider(body.version)
    cases=db.cases()
    if body.case_ids is not None:
        requested=set(body.case_ids)
        cases=[c for c in cases if c["id"] in requested]
        if len(cases)!=len(requested): raise HTTPException(400,"Unknown test case ID")
    if not cases: raise HTTPException(400,"Add or select at least one test case")
    instruction=prompt_content(body.prompt_id)
    result=evaluate_suite(cases,body.version,instruction)
    result["prompt_id"]=body.prompt_id if body.version=="llm" else None
    return db.save_run(result)

@app.get("/api/conversations")
def get_conversations(): return db.conversations()

@app.post("/api/chat")
def chat(body:ChatInput):
    check_provider(body.version)
    convo=db.conversation(body.conversation_id or uuid4().hex[:12])
    memory=convo["memory"] if convo.get("version")==body.version else {}
    result=run_agent(body.message,body.version,memory,prompt_content(body.prompt_id))
    convo["version"]=body.version
    convo["memory"]=result["memory"]
    convo["messages"].extend([{"role":"user","content":body.message},{"role":"assistant","content":result["output"]["summary"],"result":result}])
    db.save_conversation(convo)
    return convo

@app.get("/api/prompts")
def get_prompts(): return db.prompts()

@app.post("/api/prompts",status_code=201)
def add_prompt(body:PromptInput): return db.save_prompt(body.name,body.content)

@app.get("/api/jobs")
def get_jobs(): return JOBS

@app.get("/api/tools")
def get_tools(): return [{"name":n,"description":t[2],"schema":t[0].model_json_schema()} for n,t in TOOLS.items()]

app.mount("/",StaticFiles(directory=Path(__file__).parent/"static",html=True),name="frontend")
