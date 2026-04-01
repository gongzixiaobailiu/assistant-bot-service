import os
import shutil
import json
from datetime import datetime


class KnowledgeBaseManager:
    """知识库管理器 - 支持多版本、导入导出"""

    def __init__(self, base_dir="./knowledge_base"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)

        # 记录当前激活的知识库
        self.active_kb = None
        self._load_metadata()

    def _load_metadata(self):
        """加载元数据"""
        metadata_file = os.path.join(self.base_dir, "metadata.json")
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {"kbs": {}, "active": None}

    def _save_metadata(self):
        """保存元数据"""
        metadata_file = os.path.join(self.base_dir, "metadata.json")
        with open(metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def create_kb(self, name, description=""):
        """创建新知识库"""
        kb_path = os.path.join(self.base_dir, name)
        if os.path.exists(kb_path):
            return False, "知识库已存在"

        os.makedirs(kb_path)
        self.metadata["kbs"][name] = {
            "name": name,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "path": kb_path,
            "doc_count": 0
        }
        self._save_metadata()
        return True, f"知识库 {name} 创建成功"

    def list_kbs(self):
        """列出所有知识库"""
        return list(self.metadata["kbs"].values())

    def switch_kb(self, name):
        """切换知识库"""
        if name in self.metadata["kbs"]:
            self.metadata["active"] = name
            self._save_metadata()
            return True, f"已切换到知识库 {name}"
        return False, f"知识库 {name} 不存在"

    def delete_kb(self, name):
        """删除知识库"""
        if name not in self.metadata["kbs"]:
            return False, "知识库不存在"

        # 删除文件
        kb_path = os.path.join(self.base_dir, name)
        if os.path.exists(kb_path):
            shutil.rmtree(kb_path)

        # 更新元数据
        del self.metadata["kbs"][name]
        if self.metadata["active"] == name:
            self.metadata["active"] = None

        self._save_metadata()
        return True, f"知识库 {name} 已删除"

    def get_active_path(self):
        """获取当前激活知识库的路径"""
        active = self.metadata.get("active")
        if active:
            return os.path.join(self.base_dir, active)
        return None