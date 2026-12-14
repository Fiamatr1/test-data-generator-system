from dataclasses import dataclass
import os
import shutil
import subprocess
import tempfile
import time
import psutil


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    duration: float
    mem_usage_mb: float


def run_process(cmd: list[str], input_data: str, cwd: str | None = None, timeout: int = 5) -> ExecutionResult:
    start_time = time.time()
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=cwd,
    )
    ps_proc = psutil.Process(proc.pid)

    try:
        stdout, stderr = proc.communicate(input=input_data, timeout=timeout)
        end_time = time.time()
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise

    duration = end_time - start_time
    try:
        mem_usage_mb = ps_proc.memory_info().rss / (1024 * 1024)
    except Exception:
        mem_usage_mb = 0.0

    return ExecutionResult(
        stdout=stdout,
        stderr=stderr,
        duration=duration,
        mem_usage_mb=mem_usage_mb,
    )


def execute_solution(
    lang: str,
    solution_path: str,
    input_data: str,
    ref_path: str | None = None,
    timeout: int = 5,
) -> tuple[ExecutionResult, ExecutionResult | None]:
    with tempfile.TemporaryDirectory() as tmpdir:
        if lang == "Python":
            user_cmd = ["python", solution_path]
            ref_cmd = ["python", ref_path] if ref_path else None
            cwd = None
        elif lang == "Java":
            class_name_user = os.path.splitext(os.path.basename(solution_path))[0]
            shutil.copy(solution_path, tmpdir)
            subprocess.check_call(["javac", os.path.basename(solution_path)], cwd=tmpdir)
            user_cmd = ["java", class_name_user]
            cwd = tmpdir

            if ref_path:
                class_name_ref = os.path.splitext(os.path.basename(ref_path))[0]
                shutil.copy(ref_path, tmpdir)
                subprocess.check_call(["javac", os.path.basename(ref_path)], cwd=tmpdir)
                ref_cmd = ["java", class_name_ref]
            else:
                ref_cmd = None
        else:
            raise ValueError(f"Неподдерживаемый язык: {lang}")

        user_res = run_process(user_cmd, input_data, cwd=cwd, timeout=timeout)
        ref_res = run_process(ref_cmd, input_data, cwd=cwd, timeout=timeout) if ref_cmd else None
        return user_res, ref_res