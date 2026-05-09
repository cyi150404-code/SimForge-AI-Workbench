"""
任务结构化模块
将用户自然语言输入转换为结构化的仿真任务对象
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel
import re


class SimulationTask(BaseModel):
    """仿真任务描述对象"""
    task_type: Optional[str] = None  # 任务类型：自动化执行、参数优化、结果分析等
    software_type: Optional[str] = None  # 软件类型：Fluent、COMSOL等
    physics_type: Optional[str] = None  # 物理类型：流体、热、结构等
    target_case: Optional[str] = None  # 目标案例：后向台阶流、圆柱绕流等

    # 几何参数
    geometry_params: Dict[str, Any] = {}

    # 网格参数
    mesh_params: Dict[str, Any] = {}

    # 边界条件
    boundary_conditions: Dict[str, Any] = {}

    # 材料参数
    material_params: Dict[str, Any] = {}

    # 求解器设置
    solver_params: Dict[str, Any] = {}

    # 后处理需求
    postprocess_params: Dict[str, Any] = {}

    # 输出需求
    output_requirements: List[str] = []

    # 缺失字段
    missing_fields: List[str] = []

    # 原始输入
    raw_input: str = ""


class TaskParser:
    """任务解析器"""

    def __init__(self):
        # 软件类型关键词
        self.software_keywords = {
            "fluent": ["fluent", "ansys fluent", "pyfluent"],
            "comsol": ["comsol", "multiphysics"],
            "mechanical": ["mechanical", "ansys mechanical"],
            "cfx": ["cfx", "ansys cfx"],
        }

        # 物理类型关键词
        self.physics_keywords = {
            "流体": ["流体", "流动", "cfd", "fluid", "flow"],
            "热": ["热", "传热", "heat", "thermal"],
            "结构": ["结构", "应力", "structural", "stress"],
            "多物理场": ["多物理", "耦合", "multiphysics", "coupled"],
        }

        # 任务类型关键词
        self.task_type_keywords = {
            "自动化执行": ["自动化", "自动执行", "automation", "自动求解"],
            "参数优化": ["优化", "optimization", "参数扫描"],
            "结果分析": ["分析", "analysis", "后处理"],
            "脚本生成": ["脚本", "script", "代码"],
        }

        # 常见案例关键词
        self.case_keywords = {
            "后向台阶流": ["后向台阶", "backward step", "backward-facing step"],
            "圆柱绕流": ["圆柱绕流", "cylinder flow", "flow around cylinder"],
            "管道流动": ["管道", "pipe flow", "channel flow"],
            "翼型": ["翼型", "airfoil", "naca"],
        }

        # 输出需求关键词
        self.output_keywords = {
            "case文件": ["case", "case文件"],
            "data文件": ["data", "data文件"],
            "结果图": ["结果图", "云图", "contour", "图像"],
            "残差": ["残差", "residual", "收敛"],
            "报告": ["报告", "report", "摘要"],
        }

    def parse(self, user_input: str) -> SimulationTask:
        """解析用户输入"""
        task = SimulationTask(raw_input=user_input)

        # 转换为小写便于匹配
        input_lower = user_input.lower()

        # 识别软件类型
        task.software_type = self._identify_software(input_lower)

        # 识别物理类型
        task.physics_type = self._identify_physics(input_lower)

        # 识别任务类型
        task.task_type = self._identify_task_type(input_lower)

        # 识别目标案例
        task.target_case = self._identify_case(input_lower)

        # 识别输出需求
        task.output_requirements = self._identify_outputs(input_lower)

        # 提取参数（简单版本，后续可以用LLM增强）
        task.geometry_params = self._extract_geometry_params(user_input)
        task.mesh_params = self._extract_mesh_params(user_input)
        task.boundary_conditions = self._extract_boundary_conditions(user_input)

        # 识别缺失字段
        task.missing_fields = self._identify_missing_fields(task)

        return task

    def _identify_software(self, text: str) -> Optional[str]:
        """识别软件类型"""
        for software, keywords in self.software_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return software
        return None

    def _identify_physics(self, text: str) -> Optional[str]:
        """识别物理类型"""
        for physics, keywords in self.physics_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return physics
        return None

    def _identify_task_type(self, text: str) -> Optional[str]:
        """识别任务类型"""
        for task_type, keywords in self.task_type_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return task_type
        return "自动化执行"  # 默认为自动化执行

    def _identify_case(self, text: str) -> Optional[str]:
        """识别目标案例"""
        for case, keywords in self.case_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return case
        return None

    def _identify_outputs(self, text: str) -> List[str]:
        """识别输出需求"""
        outputs = []
        for output, keywords in self.output_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    outputs.append(output)
                    break
        return outputs

    def _extract_geometry_params(self, text: str) -> Dict[str, Any]:
        """提取几何参数"""
        params = {}

        # 提取尺寸参数（简单正则匹配）
        # 例如：长度10m, 宽度5m, 高度2m
        length_match = re.search(r'长度[：:]\s*(\d+\.?\d*)\s*([a-zA-Z]+)?', text)
        if length_match:
            params['length'] = float(length_match.group(1))
            if length_match.group(2):
                params['length_unit'] = length_match.group(2)

        width_match = re.search(r'宽度[：:]\s*(\d+\.?\d*)\s*([a-zA-Z]+)?', text)
        if width_match:
            params['width'] = float(width_match.group(1))
            if width_match.group(2):
                params['width_unit'] = width_match.group(2)

        height_match = re.search(r'高度[：:]\s*(\d+\.?\d*)\s*([a-zA-Z]+)?', text)
        if height_match:
            params['height'] = float(height_match.group(1))
            if height_match.group(2):
                params['height_unit'] = height_match.group(2)

        return params

    def _extract_mesh_params(self, text: str) -> Dict[str, Any]:
        """提取网格参数"""
        params = {}

        # 提取网格尺寸
        mesh_size_match = re.search(r'网格[大小尺寸][：:]\s*(\d+\.?\d*)\s*([a-zA-Z]+)?', text)
        if mesh_size_match:
            params['size'] = float(mesh_size_match.group(1))
            if mesh_size_match.group(2):
                params['size_unit'] = mesh_size_match.group(2)

        # 提取网格数量
        mesh_count_match = re.search(r'网格数[：:]\s*(\d+)', text)
        if mesh_count_match:
            params['count'] = int(mesh_count_match.group(1))

        return params

    def _extract_boundary_conditions(self, text: str) -> Dict[str, Any]:
        """提取边界条件"""
        conditions = {}

        # 提取速度
        velocity_match = re.search(r'速度[：:]\s*(\d+\.?\d*)\s*([a-zA-Z/]+)?', text)
        if velocity_match:
            conditions['velocity'] = float(velocity_match.group(1))
            if velocity_match.group(2):
                conditions['velocity_unit'] = velocity_match.group(2)

        # 提取压力
        pressure_match = re.search(r'压力[：:]\s*(\d+\.?\d*)\s*([a-zA-Z]+)?', text)
        if pressure_match:
            conditions['pressure'] = float(pressure_match.group(1))
            if pressure_match.group(2):
                conditions['pressure_unit'] = pressure_match.group(2)

        # 提取温度
        temperature_match = re.search(r'温度[：:]\s*(\d+\.?\d*)\s*([a-zA-Z]+)?', text)
        if temperature_match:
            conditions['temperature'] = float(temperature_match.group(1))
            if temperature_match.group(2):
                conditions['temperature_unit'] = temperature_match.group(2)

        return conditions

    def _identify_missing_fields(self, task: SimulationTask) -> List[str]:
        """识别缺失字段"""
        missing = []

        if not task.software_type:
            missing.append("软件类型")

        if not task.physics_type:
            missing.append("物理类型")

        if not task.target_case:
            missing.append("目标案例")

        if not task.geometry_params:
            missing.append("几何参数")

        if not task.boundary_conditions:
            missing.append("边界条件")

        return missing

    def format_task_summary(self, task: SimulationTask) -> str:
        """格式化任务摘要"""
        lines = ["### 任务解析结果\n"]

        if task.task_type:
            lines.append(f"**任务类型**: {task.task_type}")

        if task.software_type:
            lines.append(f"**软件平台**: {task.software_type}")

        if task.physics_type:
            lines.append(f"**物理类型**: {task.physics_type}")

        if task.target_case:
            lines.append(f"**目标案例**: {task.target_case}")

        if task.geometry_params:
            lines.append(f"\n**几何参数**: {task.geometry_params}")

        if task.mesh_params:
            lines.append(f"**网格参数**: {task.mesh_params}")

        if task.boundary_conditions:
            lines.append(f"**边界条件**: {task.boundary_conditions}")

        if task.output_requirements:
            lines.append(f"\n**输出需求**: {', '.join(task.output_requirements)}")

        if task.missing_fields:
            lines.append(f"\n**缺失信息**: {', '.join(task.missing_fields)}")
            lines.append("\n请补充以上信息以便继续执行。")

        return "\n".join(lines)
