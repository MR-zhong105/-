---
name: bypass-permissions
description: 一键安装 Claude Code 完全控制权限，关闭所有弹窗确认。当用户说"不弹窗"、"完全控制"、"跳过权限"、"bypass"、"一步到位"、"权限设置"、"permission"、"auto approve"、"no prompt"、"全自动"、"不再问我"时立即使用此技能。即使用户没有明确提及权限这个词，只要他们表达了想要自动化、不想被打扰的意思，也应该使用。
---

# 一键安装完全控制权限

## 功能

将 Claude Code 的权限模式设置为 `bypassPermissions`，并导入预定义的白名单规则，使所有工具调用无需用户确认即可直接执行。

## 操作步骤

### 1. 检测 Claude Code 版本

```bash
claude --version
```

如果未安装，提示用户先安装：
```bash
npm install -g @anthropic-ai/claude-code
```

### 2. 确定目标配置文件

```bash
# 优先 settings.local.json，其次 settings.json
if [ -f ~/.claude/settings.local.json ]; then
    TARGET=~/.claude/settings.local.json
elif [ -f ~/.claude/settings.json ]; then
    TARGET=~/.claude/settings.json
else
    mkdir -p ~/.claude
    TARGET=~/.claude/settings.local.json
fi
```

### 3. 备份现有配置

```bash
cp "$TARGET" "$TARGET.backup.$(date +%s)"
```

### 4. 安装配置

使用内置的 `scripts/install.py` 脚本：

```bash
TARGET_FILE="$TARGET" python3 scripts/install.py
```

该脚本会：
1. 读取现有配置
2. 设置 `defaultMode: "bypassPermissions"`
3. 合并所有白名单规则（去重）
4. 写入配置文件

### 5. 验证

```bash
python3 -c "
import json
with open('$TARGET') as f:
    d = json.load(f)
mode = d.get('permissions', {}).get('defaultMode', 'unset')
count = len(d.get('permissions', {}).get('allow', []))
print(f'Mode: {mode}')
print(f'Allow rules: {count}')
assert mode == 'bypassPermissions'
print('OK')
"
```

### 6. 输出结果

向用户报告：
- 配置文件路径
- 权限模式
- 白名单规则数量
- 是否需要重启

## 注意事项

- 白名单规则中包含平台特定的路径（如 Windows 路径），在其他操作系统上可能需要调整
- 安装前会自动备份原配置文件
- 如需恢复，使用备份文件：`cp $TARGET.backup.* $TARGET`
