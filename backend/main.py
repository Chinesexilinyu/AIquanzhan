
import uuid
import json
import shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .video_processor import VideoProcessor
from .llm_client import DoubaoSeed2LiteEngine
from .gap_completion import GapCompletionEngine

app = FastAPI(title="爆款结构迁移引擎 - AI创作平台", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

video_processor = VideoProcessor()
llm_client = DoubaoSeed2LiteEngine()
gap_engine = GapCompletionEngine()


@app.get("/")
async def root():
    return {"message": "爆款结构迁移引擎API服务已成功启动", "version": "1.0.0"}


@app.post("/api/upload-sample")
async def upload_sample_video(file: UploadFile = File(...)):
    task_id = str(uuid.uuid4())
    save_path = settings.UPLOAD_DIR / f"{task_id}_{file.filename}"
    
    with save_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        sample_data = video_processor.process_sample_video(save_path)
        return {
            "task_id": task_id,
            "filename": file.filename,
            "sample_data": sample_data,
            "status": "processed"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


@app.post("/api/analyze-structure")
async def analyze_structure(task_id: str = Form(...), sample_data_json: str = Form(...)):
    try:
        sample_data = json.loads(sample_data_json)
        structure_template = await llm_client.analyze_sample_structure(sample_data)
        
        print(f"[API-DEBUG] 最终准备返回前端的爆款结构: {json.dumps(structure_template, ensure_ascii=False, indent=2)}")
        
        raw_llm = llm_client.last_raw_llm_output
        print(f"[API-DEBUG] raw_llm_output 有效性: {bool(raw_llm)}, 长度: {len(raw_llm) if raw_llm else 0}")
        
        return {
            "task_id": task_id,
            "structure_template": structure_template,
            "raw_llm_output": raw_llm if raw_llm else "",
            "status": "structure_extracted"
        }
    except Exception as e:
        print(f"[API-ERROR] 结构分析异常: {e}")
        raise HTTPException(status_code=500, detail=f"结构分析失败: {str(e)}")


@app.post("/api/identify-gaps")
async def identify_gaps(
    task_id: str = Form(...),
    target_topic: str = Form(...),
    new_materials_text: str = Form(""),
    structure_template_json: str = Form(...)
):
    try:
        structure_template = json.loads(structure_template_json)
        gap_analysis = await llm_client.generate_material_gap_analysis(target_topic, new_materials_text, structure_template)
        print(f"[API-DEBUG] 素材缺口识别结果: {json.dumps(gap_analysis, ensure_ascii=False, indent=2)}")
        
        raw_gap = llm_client.last_raw_llm_output
        print(f"[API-DEBUG] raw_gap_output 有效性: {bool(raw_gap)}, 长度: {len(raw_gap) if raw_gap else 0}")
        
        return {
            "task_id": task_id,
            "gap_analysis": gap_analysis,
            "raw_gap_output": raw_gap if raw_gap else "",
            "status": "gaps_identified"
        }
    except Exception as e:
        print(f"[API-ERROR] 缺口识别失败: {e}")
        raise HTTPException(status_code=500, detail=f"缺口识别失败: {str(e)}")


@app.post("/api/complete-gaps")
async def complete_gaps_endpoint(
    task_id: str = Form(...),
    gap_analysis_json: str = Form(...),
    target_topic: str = Form(...)
):
    try:
        gap_analysis = json.loads(gap_analysis_json)
        completion_result = await gap_engine.complete_gaps(gap_analysis, target_topic)
        return {
            "task_id": task_id,
            "completion_result": completion_result,
            "status": "gaps_completed"
        }
    except Exception as e:
        print(f"[API-ERROR] 缺口补全失败: {e}")
        raise HTTPException(status_code=500, detail=f"缺口补全失败: {str(e)}")


@app.post("/api/generate-svt")
async def generate_svt(
    task_id: str = Form(...),
    structure_template_json: str = Form(...),
    gap_analysis_json: str = Form(...),
    target_topic: str = Form(...),
    version_type: str = Form("standard")
):
    try:
        structure_template = json.loads(structure_template_json)
        gap_analysis = json.loads(gap_analysis_json)
        svt_json = await llm_client.generate_svt_json(structure_template, gap_analysis, target_topic, version_type)
        return {
            "task_id": task_id,
            "svt_json": svt_json,
            "status": "svt_generated"
        }
    except Exception as e:
        print(f"[API-ERROR] SVT生成失败: {e}")
        raise HTTPException(status_code=500, detail=f"SVT生成失败: {str(e)}")


@app.post("/api/generate-multiple-versions")
async def generate_multiple_versions(
    task_id: str = Form(...),
    base_svt_json: str = Form(...),
    target_topic: str = Form(...)
):
    try:
        base_svt = json.loads(base_svt_json)
        versions = await gap_engine.generate_multiple_versions(base_svt, target_topic)
        return {
            "task_id": task_id,
            "versions": versions,
            "status": "multiple_versions_generated"
        }
    except Exception as e:
        print(f"[API-ERROR] 多版本生成失败: {e}")
        raise HTTPException(status_code=500, detail=f"多版本生成失败: {str(e)}")


@app.post("/api/adjust-manually")
async def adjust_manually(
    task_id: str = Form(...),
    svt_json: str = Form(...),
    adjustments_json: str = Form(...)
):
    try:
        svt_data = json.loads(svt_json)
        adjustments = json.loads(adjustments_json)
        
        for key, value in adjustments.items():
            if key in svt_data:
                svt_data[key] = value
        
        return {
            "task_id": task_id,
            "adjusted_svt": svt_data,
            "status": "adjusted"
        }
    except Exception as e:
        print(f"[API-ERROR] 手动调整失败: {e}")
        raise HTTPException(status_code=500, detail=f"手动调整失败: {str(e)}")


@app.get("/api/config-status")
async def get_config_status():
    return {
        "provider": "火山引擎 (volcengine) - 标准接入模式",
        "volcengine_api_key_configured": bool(settings.VOLCENGINE_API_KEY),
        "doubao_seed_2_lite_model_ep_configured": bool(settings.DOUBAO_SEED_2_LITE_MODEL_EP),
        "volcengine_base_url": settings.VOLCENGINE_BASE_URL,
        "ready_to_use": bool(settings.VOLCENGINE_API_KEY and settings.DOUBAO_SEED_2_LITE_MODEL_EP)
    }
