#!/usr/bin/env python3
"""简单的MCP服务器测试 - 测试服务器本身的功能"""

import sys
import asyncio
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "airbyte-agent-mcp"))

from airbyte_agent_mcp.mcp_server import mcp

async def test_mcp_server():
    """测试MCP服务器的基本功能"""
    print("🔍 开始测试MCP服务器...")

    # 检查 MCP 服务器实例
    print(f"\n📋 MCP服务器信息:")
    print(f"  名称: {mcp.name}")

    # FastMCP 使用不同的工具管理方式
    # 工具是通过装饰器注册的，我们需要检查 mcp 对象的内部状态
    if hasattr(mcp, '_tools'):
        tools = mcp._tools
        print(f"\n✓ 注册的工具数量: {len(tools)}")
        print("\n📝 工具列表:")
        for tool_name in tools:
            print(f"  - {tool_name}")
    else:
        print("\n⚠️  无法获取工具列表 (FastMCP可能使用不同的内部结构)")

    print("\n✅ MCP服务器基本测试完成！")

if __name__ == "__main__":
    asyncio.run(test_mcp_server())