"""
环境发现模块
检测本机Python环境、仿真软件安装位置、依赖库状态等
"""

import os
import sys
import subprocess
import winreg
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class EnvironmentStatus(BaseModel):
    """环境状态对象"""
    python_path: Optional[str] = None
    python_version: Optional[str] = None
    fluent_path: Optional[str] = None
    fluent_version: Optional[str] = None
    comsol_path: Optional[str] = None
    comsol_version: Optional[str] = None
    working_directory: Optional[str] = None
    output_directory: Optional[str] = None
    dependencies: Dict[str, bool] = {}
    environment_ready: bool = False
    issues: List[str] = []


class EnvironmentDetector:
    """环境检测器"""

    def __init__(self):
        self.status = EnvironmentStatus()

    def detect_all(self) -> EnvironmentStatus:
        """执行完整的环境检测"""
        self._detect_python()
        self._detect_fluent()
        self._detect_comsol()
        self._detect_directories()
        self._detect_dependencies()
        self._evaluate_readiness()
        return self.status

    def _detect_python(self):
        """检测Python环境"""
        try:
            # 获取当前Python路径
            self.status.python_path = sys.executable

            # 获取Python版本
            version_info = sys.version_info
            self.status.python_version = f"{version_info.major}.{version_info.minor}.{version_info.micro}"

        except Exception as e:
            self.status.issues.append(f"Python检测失败: {str(e)}")

    def _detect_fluent(self):
        """检测Fluent安装"""
        try:
            # 方法1: 检查注册表
            fluent_path = self._check_registry_for_fluent()
            if fluent_path:
                self.status.fluent_path = fluent_path
                self.status.fluent_version = self._get_fluent_version(fluent_path)
                return

            # 方法2: 检查环境变量
            awp_root = os.environ.get('AWP_ROOT241')  # ANSYS 2024 R1
            if not awp_root:
                awp_root = os.environ.get('AWP_ROOT231')  # ANSYS 2023 R1
            if not awp_root:
                awp_root = os.environ.get('AWP_ROOT222')  # ANSYS 2022 R2

            if awp_root:
                fluent_exe = Path(awp_root) / "fluent" / "ntbin" / "win64" / "fluent.exe"
                if fluent_exe.exists():
                    self.status.fluent_path = str(fluent_exe)
                    self.status.fluent_version = self._extract_version_from_path(awp_root)
                    return

            # 方法3: 检查常见安装目录
            common_paths = [
                r"C:\Program Files\ANSYS Inc",
                r"C:\Program Files (x86)\ANSYS Inc",
                r"D:\Program Files\ANSYS Inc",
            ]

            for base_path in common_paths:
                if os.path.exists(base_path):
                    for item in os.listdir(base_path):
                        if item.startswith("v") and item[1:].replace(".", "").isdigit():
                            fluent_exe = Path(base_path) / item / "fluent" / "ntbin" / "win64" / "fluent.exe"
                            if fluent_exe.exists():
                                self.status.fluent_path = str(fluent_exe)
                                self.status.fluent_version = item
                                return

            self.status.issues.append("未检测到Fluent安装")

        except Exception as e:
            self.status.issues.append(f"Fluent检测失败: {str(e)}")

    def _check_registry_for_fluent(self) -> Optional[str]:
        """从注册表检查Fluent"""
        try:
            # 尝试读取ANSYS注册表项
            registry_paths = [
                r"SOFTWARE\ANSYS Inc",
                r"SOFTWARE\WOW6432Node\ANSYS Inc",
            ]

            for reg_path in registry_paths:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path)
                    # 遍历子键查找Fluent
                    i = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            if "fluent" in subkey_name.lower():
                                subkey = winreg.OpenKey(key, subkey_name)
                                try:
                                    install_path, _ = winreg.QueryValueEx(subkey, "InstallPath")
                                    fluent_exe = Path(install_path) / "fluent.exe"
                                    if fluent_exe.exists():
                                        return str(fluent_exe)
                                except:
                                    pass
                                finally:
                                    winreg.CloseKey(subkey)
                            i += 1
                        except OSError:
                            break
                    winreg.CloseKey(key)
                except:
                    continue

        except Exception:
            pass

        return None

    def _get_fluent_version(self, fluent_path: str) -> str:
        """获取Fluent版本"""
        try:
            # 从路径中提取版本号
            path_parts = fluent_path.split(os.sep)
            for part in path_parts:
                if part.startswith("v") and part[1:].replace(".", "").isdigit():
                    return part
            return "未知版本"
        except:
            return "未知版本"

    def _extract_version_from_path(self, path: str) -> str:
        """从路径提取版本号"""
        try:
            path_parts = path.split(os.sep)
            for part in path_parts:
                if part.startswith("v") or part.startswith("V"):
                    return part
            return "未知版本"
        except:
            return "未知版本"

    def _detect_comsol(self):
        """检测COMSOL安装"""
        try:
            # 检查常见安装目录
            common_paths = [
                r"C:\Program Files\COMSOL",
                r"C:\Program Files (x86)\COMSOL",
                r"D:\Program Files\COMSOL",
            ]

            for base_path in common_paths:
                if os.path.exists(base_path):
                    for item in os.listdir(base_path):
                        comsol_exe = Path(base_path) / item / "bin" / "win64" / "comsol.exe"
                        if comsol_exe.exists():
                            self.status.comsol_path = str(comsol_exe)
                            self.status.comsol_version = item
                            return

            # 检查环境变量
            comsol_root = os.environ.get('COMSOL_ROOT')
            if comsol_root:
                comsol_exe = Path(comsol_root) / "bin" / "win64" / "comsol.exe"
                if comsol_exe.exists():
                    self.status.comsol_path = str(comsol_exe)
                    return

        except Exception as e:
            self.status.issues.append(f"COMSOL检测失败: {str(e)}")

    def _detect_directories(self):
        """检测工作目录和输出目录"""
        try:
            # 工作目录
            self.status.working_directory = os.getcwd()

            # 输出目录（默认在工作目录下创建）
            output_dir = Path(self.status.working_directory) / "simforge_output"
            output_dir.mkdir(exist_ok=True)
            self.status.output_directory = str(output_dir)

        except Exception as e:
            self.status.issues.append(f"目录检测失败: {str(e)}")

    def _detect_dependencies(self):
        """检测依赖库状态"""
        dependencies = [
            "ansys-fluent-core",  # PyFluent
            "numpy",
            "matplotlib",
            "pandas",
        ]

        for dep in dependencies:
            try:
                __import__(dep.replace("-", "_"))
                self.status.dependencies[dep] = True
            except ImportError:
                self.status.dependencies[dep] = False

    def _evaluate_readiness(self):
        """评估环境就绪状态"""
        # 基本要求：Python可用
        if not self.status.python_path:
            self.status.environment_ready = False
            return

        # 如果有任何仿真软件可用，认为环境基本就绪
        if self.status.fluent_path or self.status.comsol_path:
            self.status.environment_ready = True
        else:
            self.status.environment_ready = False
            self.status.issues.append("未检测到任何仿真软件")

    def format_status_report(self) -> str:
        """格式化环境状态报告"""
        lines = ["### 环境检测报告\n"]

        # Python环境
        lines.append("**Python环境**")
        if self.status.python_path:
            lines.append(f"- 路径: {self.status.python_path}")
            lines.append(f"- 版本: {self.status.python_version}")
        else:
            lines.append("- ❌ 未检测到Python")

        # Fluent
        lines.append("\n**ANSYS Fluent**")
        if self.status.fluent_path:
            lines.append(f"- ✅ 已安装")
            lines.append(f"- 路径: {self.status.fluent_path}")
            lines.append(f"- 版本: {self.status.fluent_version}")
        else:
            lines.append("- ❌ 未检测到")

        # COMSOL
        lines.append("\n**COMSOL Multiphysics**")
        if self.status.comsol_path:
            lines.append(f"- ✅ 已安装")
            lines.append(f"- 路径: {self.status.comsol_path}")
            lines.append(f"- 版本: {self.status.comsol_version}")
        else:
            lines.append("- ❌ 未检测到")

        # 依赖库
        lines.append("\n**Python依赖库**")
        for dep, installed in self.status.dependencies.items():
            status = "✅" if installed else "❌"
            lines.append(f"- {status} {dep}")

        # 目录
        lines.append("\n**工作目录**")
        lines.append(f"- 当前目录: {self.status.working_directory}")
        lines.append(f"- 输出目录: {self.status.output_directory}")

        # 问题
        if self.status.issues:
            lines.append("\n**检测到的问题**")
            for issue in self.status.issues:
                lines.append(f"- ⚠️ {issue}")

        # 总体状态
        lines.append("\n**环境状态**")
        if self.status.environment_ready:
            lines.append("✅ 环境就绪，可以执行仿真任务")
        else:
            lines.append("❌ 环境未就绪，请安装必要的软件和依赖")

        return "\n".join(lines)
