"""  
数据集划分工具  
将数据集按训练集/验证集/测试集划分 (80/10/10)  
"""  
import shutil  
from pathlib import Path  
import random  
  
class DatasetSplitter:  
    """数据集划分器"""  
      
    def __init__(self, train_ratio=0.8, val_ratio=0.1, test_ratio=0.1):  
        """  
        初始化划分器  
          
        Args:  
            train_ratio: 训练集比例  
            val_ratio: 验证集比例  
            test_ratio: 测试集比例  
        """  
        assert train_ratio + val_ratio + test_ratio == 1.0  
        self.train_ratio = train_ratio  
        self.val_ratio = val_ratio  
        self.test_ratio = test_ratio  
      
    def split_dataset(self, source_dir: str, output_dir: str):  
        """  
        划分单个数据集  
          
        Args:  
            source_dir: 源数据目录（包含所有类别文件夹）  
            output_dir: 输出目录  
        """  
        source = Path(source_dir)  
        output = Path(output_dir)  
          
        # 获取所有类别文件夹  
        class_folders = [f for f in source.iterdir() if f.is_dir()]  
          
        print(f"\n开始划分数据集：{source_dir}")  
        print(f"类别数：{len(class_folders)}")  
          
        # 为每个类别划分数据  
        for class_folder in class_folders:  
            class_name = class_folder.name  
            images = list(class_folder.glob('*.jpg')) + list(class_folder.glob('*.png'))  
            random.shuffle(images)  
              
            n_total = len(images)  
            n_train = int(n_total * self.train_ratio)  
            n_val = int(n_total * self.val_ratio)  
              
            # 创建输出目录  
            for split in ['train', 'val', 'test']:  
                (output / 'images' / split).mkdir(parents=True, exist_ok=True)  
                (output / 'labels' / split).mkdir(parents=True, exist_ok=True)  
              
            # 获取类别 ID  
            class_id = list(class_folders).index(class_folder)  
              
            # 划分数据  
            for i, img_path in enumerate(images):  
                if i < n_train:  
                    split = 'train'  
                elif i < n_train + n_val:  
                    split = 'val'  
                else:  
                    split = 'test'  
                  
                # 复制图像  
                shutil.copy2(  
                    img_path,  
                    output / 'images' / split / img_path.name  
                )  
                  
                # 创建空标注文件（后续需要标注）  
                label_name = img_path.stem + '.txt'  
                label_path = output / 'labels' / split / label_name  
                label_path.touch()  
              
            print(f"  {class_name}: {n_total} 张 -> 训练集:{n_train}, 验证集:{n_val}, 测试集:{n_total-n_train-n_val}")  
          
        print(f"\n✅ 数据集划分完成！")  
      
    def split_all_datasets(self, base_dir: str):  
        """  
        划分所有数据集（color, grayscale, segmented）  
          
        Args:  
            base_dir: 基础目录  
        """  
        base = Path(base_dir)  
          
        # 划分三个数据集  
        for dataset_type in ['color', 'grayscale', 'segmented']:  
            source_dir = base / dataset_type  
            if source_dir.exists():  
                output_dir = base / dataset_type  
                self.split_dataset(str(source_dir), str(output_dir))  
  
if __name__ == "__main__":  
    # 只划分 color 数据集  
    splitter = DatasetSplitter()  
    splitter.split_dataset(  
        "datasets/agricultural_pests/color",  
        "datasets/agricultural_pests/color"  
    )  
      
