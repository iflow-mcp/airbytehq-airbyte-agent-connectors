#!/usr/bin/env python3
"""简单的MCP测试脚本"""

import sys
import asyncio
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "airbyte-agent-mcp"))

from airbyte_agent_mcp.mcp_server import mcp
from airbyte_agent_mcp.connector_utils import load_connector
from airbyte_agent_mcp.models.connector_config import ConnectorConfig

async def test_mcp():
    """测试MCP服务器"""
    print("🔍 开始测试MCP服务器...")

    # 加载配置
    config_path = Path(__file__).parent / "test_config.yaml"
    connector_config = ConnectorConfig.load(config_path)

    print(f"✓ 加载配置: {config_path}")

    # 加载连接器
    connector = load_connector(connector_config)
    print(f"✓ 加载连接器: {connector.connector_name} v{connector.connector_version}")

    # 注册工具
    from airbyte_agent_mcp.mcp_server import register_connector_tools
    register_connector_tools(connector)
    print("✓ 注册工具")

    # 获取所有工具
    # 注意：FastMCP的工具需要通过不同的方式访问
    print("\n📋 MCP服务器信息:")
    print(f"  名称: {mcp.name}")

    # 尝试获取工具列表
    print("\n✅ MCP服务器测试完成！")

if __name__ == "__main__":
    asyncio.run(test_mcp())