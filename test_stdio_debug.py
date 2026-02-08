#!/usr/bin/env python3
"""调试stdio协议"""

import asyncio
import json
import sys
from pathlib import Path

async def test_stdio():
    """测试stdio协议"""
    print("🔍 开始测试stdio协议...")

    # 创建测试配置
    test_config = {
        "connector": {
            "package": "test",
            "version": "0.1.0"
        },
        "credentials": {}
    }

    config_path = Path(__file__).parent / "test_empty_config.yaml"
    import yaml
    with open(config_path, 'w') as f:
        yaml.dump(test_config, f)

    # 启动服务器进程
    cmd = [
        "/app/auto-mcp-upload/data/5248/.venv313_test/bin/python",
        "-m", "airbyte_agent_mcp.cli",
        "mcp", "serve",
        str(config_path)
    ]

    print(f"🚀 启动命令: {' '.join(cmd)}")

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(Path(__file__).parent)
    )

    # 等待服务器启动
    await asyncio.sleep(3)

    # 检查进程状态
    if proc.returncode is not None:
        stdout, stderr = await proc.communicate()
        print(f"❌ 服务器启动失败 (退出码: {proc.returncode})")
        print(f"stdout:\n{stdout.decode()}")
        print(f"stderr:\n{stderr.decode()}")
        return False

    print("✓ 服务器已启动，PID:", proc.pid)

    # 读取初始输出
    try:
        initial_output = await asyncio.wait_for(proc.stdout.read(1024), timeout=2.0)
        if initial_output:
            print(f"初始输出: {initial_output.decode()}")

        initial_error = await asyncio.wait_for(proc.stderr.read(1024), timeout=2.0)
        if initial_error:
            print(f"初始错误: {initial_error.decode()}")
    except asyncio.TimeoutError:
        print("等待初始输出超时")

    # 清理
    proc.terminate()
    await asyncio.sleep(1)
    if proc.returncode is None:
        proc.kill()

    return True

if __name__ == "__main__":
    asyncio.run(test_stdio())