"""  
YOLOv11 训练服务  
支持多数据集训练  
"""  
from ultralytics import YOLO  
from pathlib import Path  
from datetime import datetime  
import yaml  
  
class TrainingService:  
    """训练服务"""  
      
    def __init__(self):  
        """初始化训练服务"""  
        self.model = None  
        self.results = None  
      
    def load_model(self, model_path: str = 'yolov11n.pt'):  
        """  
        加载预训练模型  
          
        Args:  
            model_path: 模型路径  
        """  
        print(f"加载模型：{model_path}")  
        print("如果是首次运行，Ultralytics 会自动下载模型，请耐心等待...")  
          
        # Ultralytics 会自动下载预训练权重  
        self.model = YOLO(model_path)  
          
        print("模型加载完成！")  
      
    def train(self, dataset_name: str = 'color', epochs: int = 50, img_size: int = 640, batch_size: int = 16):  
        """  
        训练模型  
          
        Args:  
            dataset_name: 数据集名称 (color, grayscale, segmented)  
            epochs: 训练轮数  
            img_size: 图像尺寸  
            batch_size: 批次大小  
        """  
        if self.model is None:  
            self.load_model()  
          
        # 数据配置  
        data_config = f"datasets/agricultural_pests/{dataset_name}/data.yaml"  
          
        # 检查配置文件是否存在  
        if not Path(data_config).exists():  
            raise FileNotFoundError(f"数据集配置文件不存在：{data_config}")  
          
        # 训练配置  
        print(f"\n开始训练 - 数据集：{dataset_name}")  
        print(f"  轮数：{epochs}")  
        print(f"  图像尺寸：{img_size}")  
        print(f"  批次大小：{batch_size}")  
          
        # 开始训练（使用 CPU）  
        self.results = self.model.train(  
            data=data_config,  
            epochs=epochs,  
            imgsz=img_size,  
            batch=batch_size,  
            device='cpu',  # 使用 CPU  
            workers=0,     # CPU 训练时设置为 0  
            optimizer='SGD',  
            lr0=0.01,  
            patience=10,  
            save=True,  
            save_period=5,  
            verbose=True,  
            project='runs/train',  
            name=f'{dataset_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}'  
        )  
          
        print(f"\n训练完成！结果保存在：{self.results.save_dir}")  
        return self.results  
      
    def evaluate(self, dataset_name: str = 'color'):  
        """  
        评估模型  
          
        Args:  
            dataset_name: 数据集名称  
        """  
        if self.model is None:  
            raise ValueError("请先加载或训练模型")  
          
        data_config = f"datasets/agricultural_pests/{dataset_name}/data.yaml"  
          
        print(f"\n开始评估 - 数据集：{dataset_name}")  
        metrics = self.model.val(data=data_config)  
          
        print(f"\n评估结果：")  
        print(f"  mAP50: {metrics.box.map50:.4f}")  
        print(f"  mAP50-95: {metrics.box.map:.4f}")  
        print(f"  Precision: {metrics.box.mp:.4f}")  
        print(f"  Recall: {metrics.box.mr:.4f}")  
          
        return metrics  
  
if __name__ == "__main__":  
    # 示例：训练 color 数据集  
    service = TrainingService()  
    service.load_model()  
    service.train(dataset_name='color', epochs=50)  
    service.evaluate(dataset_name='color')  
