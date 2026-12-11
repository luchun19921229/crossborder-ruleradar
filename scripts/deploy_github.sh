#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="${1:-crossborder-ruleradar}"
VISIBILITY="--private"
if [[ "${2:-}" == "--public" || "${1:-}" == "--public" ]]; then
  VISIBILITY="--public"
  if [[ "${1:-}" == "--public" ]]; then
    REPO_NAME="crossborder-ruleradar"
  fi
fi

if ! command -v gh >/dev/null 2>&1; then
  echo "Error: gh CLI not found. Install via: brew install gh"
  exit 1
fi

gh auth status

if ! git remote get-url origin >/dev/null 2>&1; then
  echo "Creating GitHub repo '$REPO_NAME' ($VISIBILITY) and pushing main..."
  gh repo create "$REPO_NAME" "$VISIBILITY" --source=. --remote=origin --push
else
  echo "Pushing to existing origin..."
  git push -u origin main
fi

echo ""
echo "✅ 仓库已推送！接下来只需在终端执行以下 2 条命令，即可开启 24h 关机自动巡检："
echo "  1) 绑定您的 Gemini API Key (使用 Ultra 自带的 \$100/月赠金):"
echo "     gh secret set GEMINI_API_KEY"
echo "  2) (可选) 绑定客户/自己的飞书或企微群机器人:"
echo "     gh secret set FEISHU_WEBHOOK_URL"
echo "     gh secret set WECOM_WEBHOOK_URL"
echo ""
echo "如果选择了 --public，请在 GitHub 仓库 Settings -> Pages -> Source 选择 'GitHub Actions'，即可获得免费 SaaS 在线看板链接！"
