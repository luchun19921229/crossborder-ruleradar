#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENDOR_DIR="$ROOT_DIR/vendor/agency-agents-zh"

if [[ ! -d "$VENDOR_DIR" ]]; then
  echo "❌ 未找到 $VENDOR_DIR，正在拉取 agency-agents-zh..."
  git clone --depth 1 https://github.com/jnMetaCode/agency-agents-zh.git "$VENDOR_DIR"
fi

if [[ "${1:-}" == "" || "${1:-}" == "--help" ]]; then
  echo "用法："
  echo "  ./scripts/hire_agent.sh --search <关键词>        # 在 328 位专家库中搜索角色"
  echo "  ./scripts/hire_agent.sh <部门/角色文件名.md>      # 招募并安装到当前工作区 .agents/skills/"
  echo "示例："
  echo "  ./scripts/hire_agent.sh --search 抖音"
  echo "  ./scripts/hire_agent.sh marketing/marketing-douyin-strategist.md"
  exit 0
fi

if [[ "${1:-}" == "--search" ]]; then
  QUERY="${2:-}"
  if [[ -z "$QUERY" ]]; then
    echo "请提供搜索关键词，例如: ./scripts/hire_agent.sh --search 抖音"
    exit 1
  fi
  grep -Rni --include="*.md" "$QUERY" "$VENDOR_DIR/AGENT-LIST.md" "$VENDOR_DIR/CATALOG.md" 2>/dev/null | head -n 30 || true
  exit 0
fi

cd "$ROOT_DIR"
uv run python scripts/setup_team.py "$@"
