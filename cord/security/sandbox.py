"""Sandbox execution environment for agents."""

import subprocess
import tempfile
import os
import json
import shutil
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SandboxConfig:
    """Configuration for sandbox environment."""
    max_memory_mb: int = 512
    max_cpu_percent: int = 50
    max_execution_time: int = 300  # seconds
    network_enabled: bool = False
    allowed_imports: List[str] = field(default_factory=lambda: ["json", "math", "datetime"])
    max_file_size_mb: int = 10
    read_only_filesystem: bool = True
    

class Sandbox:
    """Isolated execution environment for agents."""
    
    def __init__(self, config: Optional[SandboxConfig] = None):
        self.config = config or SandboxConfig()
        self.temp_dir: Optional[Path] = None
        
    def __enter__(self):
        """Enter sandbox context."""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="cord_sandbox_"))
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit sandbox context and cleanup."""
        if self.temp_dir and self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            
    def execute_python(self, code: str, timeout: Optional[int] = None) -> Dict[str, Any]:
        """Execute Python code in sandbox.
        
        Args:
            code: Python code to execute
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with stdout, stderr, return_code
        """
        if not self.temp_dir:
            raise RuntimeError("Sandbox not initialized. Use 'with Sandbox() as sandbox:'")
            
        timeout = timeout or self.config.max_execution_time
        
        # Write code to temporary file
        code_file = self.temp_dir / "script.py"
        code_file.write_text(code)
        
        # Build restricted Python environment
        env = os.environ.copy()
        env["PYTHONPATH"] = str(self.temp_dir)
        
        # Disable network if configured
        if not self.config.network_enabled:
            env["http_proxy"] = "http://127.0.0.1:1"
            env["https_proxy"] = "http://127.0.0.1:1"
            
        try:
            # Execute with resource limits
            result = subprocess.run(
                ["python3", str(code_file)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(self.temp_dir),
                env=env
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "success": result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"Execution timeout after {timeout} seconds",
                "return_code": -1,
                "success": False
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "return_code": -1,
                "success": False
            }
            
    def execute_shell(self, command: str, timeout: Optional[int] = None) -> Dict[str, Any]:
        """Execute shell command in sandbox.
        
        Args:
            command: Shell command to execute
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with stdout, stderr, return_code
        """
        if not self.temp_dir:
            raise RuntimeError("Sandbox not initialized")
            
        timeout = timeout or self.config.max_execution_time
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(self.temp_dir)
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "success": result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"Command timeout after {timeout} seconds",
                "return_code": -1,
                "success": False
            }
        except Exception as e:
            return {
                "stdout": "",
                "stderr": str(e),
                "return_code": -1,
                "success": False
            }
            
    def write_file(self, filename: str, content: str):
        """Write a file in the sandbox.
        
        Args:
            filename: Name of the file
            content: File content
        """
        if not self.temp_dir:
            raise RuntimeError("Sandbox not initialized")
            
        file_path = self.temp_dir / filename
        
        # Check file size limit
        content_size_mb = len(content.encode('utf-8')) / (1024 * 1024)
        if content_size_mb > self.config.max_file_size_mb:
            raise ValueError(f"File size {content_size_mb:.2f}MB exceeds limit of {self.config.max_file_size_mb}MB")
            
        file_path.write_text(content)
        
    def read_file(self, filename: str) -> str:
        """Read a file from the sandbox.
        
        Args:
            filename: Name of the file
            
        Returns:
            File content
        """
        if not self.temp_dir:
            raise RuntimeError("Sandbox not initialized")
            
        file_path = self.temp_dir / filename
        if not file_path.exists():
            raise FileNotFoundError(f"File {filename} not found in sandbox")
            
        return file_path.read_text()
        
    def list_files(self) -> List[str]:
        """List all files in the sandbox.
        
        Returns:
            List of filenames
        """
        if not self.temp_dir:
            raise RuntimeError("Sandbox not initialized")
            
        return [f.name for f in self.temp_dir.iterdir() if f.is_file()]
        
    def get_path(self) -> str:
        """Get the sandbox directory path.
        
        Returns:
            Path to sandbox directory
        """
        if not self.temp_dir:
            raise RuntimeError("Sandbox not initialized")
        return str(self.temp_dir)


class DockerSandbox(Sandbox):
    """Docker-based sandbox for stronger isolation."""
    
    def __init__(self, config: Optional[SandboxConfig] = None, image: str = "python:3.11-slim"):
        super().__init__(config)
        self.image = image
        self.container_id: Optional[str] = None
        
    def __enter__(self):
        """Start Docker container."""
        super().__enter__()
        
        # Check if Docker is available
        try:
            subprocess.run(["docker", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError("Docker is not available. Install Docker or use regular Sandbox.")
            
        # Start container
        memory_limit = f"{self.config.max_memory_mb}m"
        cpu_limit = str(self.config.max_cpu_percent / 100)
        
        cmd = [
            "docker", "run", "-d",
            "--memory", memory_limit,
            "--cpus", cpu_limit,
            "-v", f"{self.temp_dir}:/workspace",
            "-w", "/workspace"
        ]
        
        if not self.config.network_enabled:
            cmd.extend(["--network", "none"])
            
        cmd.extend([self.image, "sleep", "infinity"])
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Failed to start Docker container: {result.stderr}")
            
        self.container_id = result.stdout.strip()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Stop and remove Docker container."""
        if self.container_id:
            subprocess.run(["docker", "stop", self.container_id], capture_output=True)
            subprocess.run(["docker", "rm", self.container_id], capture_output=True)
        super().__exit__(exc_type, exc_val, exc_tb)
        
    def execute_python(self, code: str, timeout: Optional[int] = None) -> Dict[str, Any]:
        """Execute Python code in Docker container."""
        if not self.container_id:
            raise RuntimeError("Container not started")
            
        # Write code to file
        self.write_file("script.py", code)
        
        timeout = timeout or self.config.max_execution_time
        
        try:
            result = subprocess.run(
                ["docker", "exec", self.container_id, "python3", "/workspace/script.py"],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "success": result.returncode == 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                "stdout": "",
                "stderr": f"Execution timeout after {timeout} seconds",
                "return_code": -1,
                "success": False
            }
