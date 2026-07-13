"""  
训练 API 路由  
提供 6 个训练相关接口  
"""  
from fastapi import APIRouter, HTTPException  
from pydantic import BaseModel  
from typing import Optional  
from app.training.training_service import TrainingService  
  
router = APIRouter(prefix="/api/training", tags=["训练管理"])  
  
# 训练服务实例  
training_service = TrainingService()  
  
class TrainingRequest(BaseModel):  
    """训练请求"""  
    dataset_name: str = "color"  
    epochs: int = 50  
    img_size: int = 640  
    batch_size: int = 16  
  
class TrainingResponse(BaseModel):  
    """训练响应"""  
    status: str  
    message: str  
    save_dir: Optional[str] = None  
  
@router.post("/start", response_model=TrainingResponse)  
async def start_training(request: TrainingRequest):  
    """  
    开始训练  
      
    Args:  
        request: 训练请求  
    """  
    try:  
        # 加载模型  
        training_service.load_model()  
          
        # 开始训练  
        results = training_service.train(  
            dataset_name=request.dataset_name,  
            epochs=request.epochs,  
            img_size=request.img_size,  
            batch_size=request.batch_size  
        )  
          
        return TrainingResponse(  
            status="success",  
            message="训练完成",  
            save_dir=str(results.save_dir)  
        )  
    except Exception as e:  
        raise HTTPException(status_code=500, detail=str(e))  
  
@router.post("/evaluate", response_model=TrainingResponse)  
async def evaluate_model(dataset_name: str = "color"):  
    """  
    评估模型  
      
    Args:  
        dataset_name: 数据集名称  
    """  
    try:  
        metrics = training_service.evaluate(dataset_name)  
          
        return TrainingResponse(  
            status="success",  
            message=f"评估完成 - mAP50: {metrics.box.map50:.4f}",  
            save_dir=None  
        )  
    except Exception as e:  
        raise HTTPException(status_code=500, detail=str(e))  
  
@router.get("/status")  
async def get_training_status():  
    """获取训练状态"""  
    if training_service.results is None:  
        return {"status": "idle", "message": "没有训练任务"}  
      
    return {  
        "status": "completed",  
        "message": "训练已完成",  
        "save_dir": str(training_service.results.save_dir)  
    }  
  
@router.get("/metrics")  
async def get_training_metrics():  
    """获取训练指标"""  
    if training_service.results is None:  
        raise HTTPException(status_code=404, detail="没有训练记录")  
      
    return {  
        "metrics": {  
            "box_loss": training_service.results.box_loss,  
            "cls_loss": training_service.results.cls_loss,  
            "dfl_loss": training_service.results.dfl_loss,  
            "mAP50": training_service.results.box.map50,  
            "mAP50-95": training_service.results.box.map  
        }  
    }  
  
@router.get("/history")  
async def get_training_history():  
    """获取训练历史"""  
    from pathlib import Path  
      
    train_dir = Path("backend/runs/train")  
    if not train_dir.exists():  
        return {"history": []}  
      
    history = []  
    for run in train_dir.iterdir():  
        if run.is_dir():  
            history.append({  
                "name": run.name,  
                "path": str(run)  
            })  
      
    return {"history": history}  
  
@router.post("/export")  
async def export_model(format: str = "onnx"):  
    """  
    导出模型  
      
    Args:  
        format: 导出格式 (onnx, torchscript, openvino, etc.)  
    """  
    if training_service.model is None:  
        raise HTTPException(status_code=404, detail="没有可用的模型")  
      
    try:  
        export_path = training_service.model.export(format=format)  
        return {  
            "status": "success",  
            "message": f"模型已导出为 {format} 格式",  
            "path": str(export_path)  
        }  
    except Exception as e:  
        raise HTTPException(status_code=500, detail=str(e))  
