#!/usr/bin/env python3
"""通过stdio协议测试MCP服务器"""

import asyncio
import json
import sys
from pathlib import Path

async def test_stdio():
    """测试stdio协议"""
    print("🔍 开始测试stdio协议...")

    # 创建子进程启动MCP服务器
    # 注意：我们需要提供一个空的配置或者使用内置的工具

    # 创建一个空的测试配置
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

    print(f"✓ 创建测试配置: {config_path}")

    # 启动服务器进程
    cmd = [
        "/app/auto-mcp-upload/data/5248/.venv313_test/bin/python",
        "-m", "airbyte_agent_mcp.cli",
        "mcp", "serve",
        str(config_path)
    ]

    print(f"🚀 启动命令: {' '.join(cmd)}")

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(Path(__file__).parent)
        )

        # 等待服务器启动
        await asyncio.sleep(2)

        # 检查进程状态
        if proc.returncode is not None:
            stdout, stderr = await proc.communicate()
            print(f"❌ 服务器启动失败")
            print(f"stdout: {stdout.decode()}")
            print(f"stderr: {stderr.decode()}")
            return False

        print("✓ 服务器已启动")

        # 发送初始化请求
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }

        # 发送请求
        proc.stdin.write((json.dumps(init_request) + "\n").encode())
        await proc.stdin.drain()

        # 读取响应
        try:
            response_line = await asyncio.wait_for(proc.stdout.readline(), timeout=5.0)
            response = json.loads(response_line.decode())
            print(f"✓ 收到响应: {json.dumps(response, indent=2)}")

            # 发送 initialized 通知
            initialized_notification = {
                "jsonrpc": "2.0",
                "method": "notifications/initialized"
            }
            proc.stdin.write((json.dumps(initialized_notification) + "\n").encode())
            await proc.stdin.drain()

            # 请求工具列表
            tools_request = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list"
            }
            proc.stdin.write((json.dumps(tools_request) + "\n").encode())
            await proc.stdin.drain()

            # 读取工具列表响应
            tools_response_line = await asyncio.wait_for(proc.stdout.readline(), timeout=5.0)
            tools_response = json.loads(tools_response_line.decode())

            if "result" in tools_response and "tools" in tools_response["result"]:
                tools = tools_response["result"]["tools"]
                print(f"\n✓ 工具数量: {len(tools)}")
                print("\n📝 工具列表:")
                for tool in tools:
                    print(f"  - {tool.get('name', 'unnamed')}: {tool.get('description', 'no description')[:60]}")

                print("\n✅ stdio测试成功！")
                return True
            else:
                print(f"❌ 未能获取工具列表")
                print(f"响应: {json.dumps(tools_response, indent=2)}")
                return False

        except asyncio.TimeoutError:
            print("❌ 等待响应超时")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 清理
        if 'proc' in locals() and proc.returncode is None:
            proc.terminate()
            await asyncio.sleep(1)
            if proc.returncode is None:
                proc.kill()

if __name__ == "__main__":
    success = asyncio.run(test_stdio())
    sys.exit(0 if success else 1)