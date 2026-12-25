# muse-glm-connector

一个极简的智谱 GLM API 命令行客户端，零第三方依赖（仅 Python 3 标准库），适合让 AI Agent 或脚本直接调用 GLM 模型干活。

## 功能

- `models`：列出当前 API Key 能访问的模型。
- `ask`：发送文本提示词并打印回复，支持通过参数或 stdin 传入长提示词。
- 默认模型 `glm-5.4`，可用 `--model` 切换（如 `glm-5.3-flash`）。
- 鉴权走 `Authorization: Bearer <key>`，密钥只从环境变量读取。

## 架构

单文件 `glm.py`，调用智谱开放平台 OpenAI 兼容接口 `https://open.bigmodel.cn/api/paas/v4`：

- 列模型：`GET /api/paas/v4/models`
- 对话补全：`POST /api/paas/v4/chat/completions`

请求禁用重定向跟随；HTTP 错误会打印状态码和响应体便于排查（智谱错误是两层结构：HTTP 状态码 + 响应体业务错误码）。

## 安装与使用

要求 Python 3.9+，无需安装任何包。

```bash
export ZAI_API_KEY="你的密钥"
python3 glm.py models
python3 glm.py ask "用一句话介绍你自己"
echo "长提示词……" | python3 glm.py ask --model glm-5.3-flash
```

## 获取 API Key：标准 Key 与 Coding Plan Key 的区别

这是最容易踩的坑，两套 Key 不通用：

- **标准 API Key**：在智谱开放平台（bigmodel.cn）「个人中心 → API Keys」创建，用于普通 API 调用、按量付费和免费模型。本工具使用这种 Key，接口地址为 `https://open.bigmodel.cn/api/paas/v4`。
- **GLM Coding Plan 编程套餐 Key**：在编程套餐页面单独创建，接口地址带 `coding` 路径段，只适用于套餐场景。拿套餐 Key 调标准接口会报业务错误（如 1315），反之亦然。

如果调用报 401，先确认 Key 类型与接口是否匹配，再怀疑 Key 本身。

## 模型选择策略

- 小任务：`glm-5.3-flash` 等 flash 变体，快且便宜。
- 难任务：旗舰 `glm-5.4`。
- 切换前先跑 `models` 确认可用模型列表。

## 配置

| 环境变量 | 说明 |
| --- | --- |
| `ZAI_API_KEY` | 必填，智谱标准 API 密钥 |

每次调用都是独立请求，不保留对话记忆，需要上下文时请把上下文拼进提示词。

## 安全说明

- 密钥只从环境变量读取，不落盘、不进日志；不要把密钥提交到仓库或发在聊天里。
- 调用消耗你的 GLM 额度，可能产生费用；批量调用前评估成本，避免无界循环。
- 本工具只发送你提供的提示词文本。

## 许可证

MIT，见 [LICENSE](LICENSE)。
