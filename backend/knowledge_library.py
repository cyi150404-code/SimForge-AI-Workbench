"""
资料库管理模块
管理案例库、提示词库和技能库
"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Any
from pydantic import BaseModel
from datetime import datetime


class KnowledgeEntry(BaseModel):
    """知识库条目"""
    id: str
    title: str
    type: str  # "case", "prompt", "skill"
    category: str  # 分类：流体仿真、结构仿真等
    description: str
    content: str
    tags: List[str] = []
    applicable_software: List[str] = []  # 适用软件：fluent, comsol等
    created_at: str
    updated_at: str
    usage_count: int = 0


class KnowledgeLibrary:
    """知识库管理器"""

    def __init__(self, library_path: str = None):
        if library_path:
            self.library_path = Path(library_path)
        else:
            # 默认路径：用户目录下的.simforge/library
            self.library_path = Path.home() / ".simforge" / "library"

        self.library_path.mkdir(parents=True, exist_ok=True)

        # 子目录
        self.cases_dir = self.library_path / "cases"
        self.prompts_dir = self.library_path / "prompts"
        self.skills_dir = self.library_path / "skills"

        for dir_path in [self.cases_dir, self.prompts_dir, self.skills_dir]:
            dir_path.mkdir(exist_ok=True)

        # 索引文件
        self.index_file = self.library_path / "index.json"
        self.index = self._load_index()

    def _load_index(self) -> Dict[str, KnowledgeEntry]:
        """加载索引"""
        if self.index_file.exists():
            try:
                data = json.loads(self.index_file.read_text(encoding="utf-8"))
                return {k: KnowledgeEntry(**v) for k, v in data.items()}
            except:
                return {}
        return {}

    def _save_index(self):
        """保存索引"""
        data = {k: v.dict() for k, v in self.index.items()}
        self.index_file.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add_entry(self, entry: KnowledgeEntry) -> bool:
        """添加条目"""
        try:
            # 保存到索引
            self.index[entry.id] = entry
            self._save_index()

            # 保存内容到文件
            type_dir = {
                "case": self.cases_dir,
                "prompt": self.prompts_dir,
                "skill": self.skills_dir,
            }.get(entry.type, self.cases_dir)

            file_path = type_dir / f"{entry.id}.json"
            file_path.write_text(
                json.dumps(entry.dict(), indent=2, ensure_ascii=False),
                encoding="utf-8"
            )

            return True
        except Exception as e:
            print(f"添加条目失败: {str(e)}")
            return False

    def get_entry(self, entry_id: str) -> Optional[KnowledgeEntry]:
        """获取条目"""
        return self.index.get(entry_id)

    def search(
        self,
        query: str = None,
        entry_type: str = None,
        category: str = None,
        tags: List[str] = None,
        software: str = None,
    ) -> List[KnowledgeEntry]:
        """搜索条目"""
        results = list(self.index.values())

        # 按类型过滤
        if entry_type:
            results = [e for e in results if e.type == entry_type]

        # 按分类过滤
        if category:
            results = [e for e in results if e.category == category]

        # 按软件过滤
        if software:
            results = [e for e in results if software in e.applicable_software]

        # 按标签过滤
        if tags:
            results = [e for e in results if any(tag in e.tags for tag in tags)]

        # 按关键词搜索
        if query:
            query_lower = query.lower()
            results = [
                e for e in results
                if query_lower in e.title.lower()
                or query_lower in e.description.lower()
                or query_lower in e.content.lower()
            ]

        # 按使用次数排序
        results.sort(key=lambda x: x.usage_count, reverse=True)

        return results

    def update_usage(self, entry_id: str):
        """更新使用次数"""
        if entry_id in self.index:
            self.index[entry_id].usage_count += 1
            self._save_index()

    def delete_entry(self, entry_id: str) -> bool:
        """删除条目"""
        try:
            if entry_id not in self.index:
                return False

            entry = self.index[entry_id]

            # 删除文件
            type_dir = {
                "case": self.cases_dir,
                "prompt": self.prompts_dir,
                "skill": self.skills_dir,
            }.get(entry.type, self.cases_dir)

            file_path = type_dir / f"{entry_id}.json"
            if file_path.exists():
                file_path.unlink()

            # 从索引删除
            del self.index[entry_id]
            self._save_index()

            return True
        except Exception as e:
            print(f"删除条目失败: {str(e)}")
            return False

    def get_all_categories(self) -> List[str]:
        """获取所有分类"""
        categories = set()
        for entry in self.index.values():
            categories.add(entry.category)
        return sorted(list(categories))

    def get_all_tags(self) -> List[str]:
        """获取所有标签"""
        tags = set()
        for entry in self.index.values():
            tags.update(entry.tags)
        return sorted(list(tags))

    def initialize_default_library(self):
        """初始化默认知识库"""
        # 添加一些默认的案例和技能

        # 案例1: 2D后向台阶流
        case1 = KnowledgeEntry(
            id="case_backward_step_2d",
            title="2D后向台阶流自动化案例",
            type="case",
            category="流体仿真",
            description="使用PyFluent实现2D后向台阶流的完整自动化流程",
            content="""
# 2D后向台阶流自动化案例

## 案例描述
后向台阶流是CFD中的经典验证案例，用于验证湍流模型和数值方法。

## 几何参数
- 入口长度: 5倍台阶高度
- 台阶高度: 1单位
- 出口长度: 30倍台阶高度
- 通道高度: 2倍台阶高度

## 边界条件
- 入口: 速度入口，1 m/s
- 出口: 压力出口，0 Pa
- 壁面: 无滑移壁面

## 求解器设置
- 求解器: 压力基求解器
- 湍流模型: k-epsilon
- 迭代次数: 500

## 输出结果
- case/data文件
- 速度云图
- 压力云图
- 残差历史
            """,
            tags=["fluent", "pyfluent", "后向台阶", "湍流", "自动化"],
            applicable_software=["fluent"],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
        )

        # 技能1: PyFluent基础
        skill1 = KnowledgeEntry(
            id="skill_pyfluent_basics",
            title="PyFluent基础使用",
            type="skill",
            category="工具使用",
            description="PyFluent的基本使用方法和常见问题",
            content="""
# PyFluent基础使用

## 安装
```bash
pip install ansys-fluent-core
```

## 启动Fluent
```python
import ansys.fluent.core as pyfluent
solver = pyfluent.launch_fluent(precision="double", processor_count=4)
```

## 常见问题
1. 连接超时: 检查Fluent路径是否正确
2. 许可证错误: 确保ANSYS许可证服务器可用
3. 版本不兼容: 确保PyFluent版本与Fluent版本匹配
            """,
            tags=["pyfluent", "fluent", "基础", "安装"],
            applicable_software=["fluent"],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
        )

        # 提示词1: 仿真任务描述
        prompt1 = KnowledgeEntry(
            id="prompt_simulation_task",
            title="仿真任务描述模板",
            type="prompt",
            category="提示词模板",
            description="用于描述仿真任务的标准提示词模板",
            content="""
请帮我完成以下仿真任务：

**软件平台**: [Fluent/COMSOL/其他]
**物理类型**: [流体/热/结构/多物理场]
**目标案例**: [具体案例名称]

**几何参数**:
- [参数1]: [值]
- [参数2]: [值]

**边界条件**:
- [边界1]: [条件]
- [边界2]: [条件]

**求解器设置**:
- [设置1]: [值]
- [设置2]: [值]

**输出需求**:
- [ ] case/data文件
- [ ] 结果图
- [ ] 残差历史
- [ ] 报告文件
            """,
            tags=["模板", "任务描述", "标准化"],
            applicable_software=["fluent", "comsol"],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
        )

        # 添加到库
        self.add_entry(case1)
        self.add_entry(skill1)
        self.add_entry(prompt1)

    def export_library(self, export_path: str):
        """导出知识库"""
        export_dir = Path(export_path)
        export_dir.mkdir(parents=True, exist_ok=True)

        # 导出索引
        index_data = {k: v.dict() for k, v in self.index.items()}
        (export_dir / "index.json").write_text(
            json.dumps(index_data, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        # 导出所有条目
        for entry in self.index.values():
            type_dir = export_dir / entry.type
            type_dir.mkdir(exist_ok=True)
            file_path = type_dir / f"{entry.id}.json"
            file_path.write_text(
                json.dumps(entry.dict(), indent=2, ensure_ascii=False),
                encoding="utf-8"
            )

    def import_library(self, import_path: str):
        """导入知识库"""
        import_dir = Path(import_path)
        if not import_dir.exists():
            return False

        index_file = import_dir / "index.json"
        if not index_file.exists():
            return False

        try:
            data = json.loads(index_file.read_text(encoding="utf-8"))
            for entry_data in data.values():
                entry = KnowledgeEntry(**entry_data)
                self.add_entry(entry)
            return True
        except Exception as e:
            print(f"导入失败: {str(e)}")
            return False
