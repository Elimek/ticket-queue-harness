# ticket-queue-harness

本机对照夹具，不是 LangChain / Factory 产品复现，也不接入任何用户账户。

对照来源：

- Harrison Chase, [The unreasonable effectiveness of ticketing systems for agents](https://www.langchain.com/blog/unreasonable-effectiveness-of-ticketing-systems-for-agents)（datePublished 2026-12-06T22:21:00.000Z）
- 仓库 [RinDig/icm-architect](https://github.com/RinDig/icm-architect) 公开 README 里的「文件夹即状态、每步有 check、无记忆 walk test」形状（不是今天才公开；未安装该 skill，也未拷贝其 SKILL.md）

本夹具只演示三件事：

1. 工单是磁盘上的 Markdown，状态不靠聊天上下文。
2. 人建单、合成 agent 做可自动的单；涉及外发或退款的单必须停在 `blocked_human`。
3. 另一个无记忆进程只读文件夹，就能报告队列状态（walk test）。

这不是客服生产系统，不连 Shopify / Freshdesk / 邮件，不调用模型 API。合成规则不是模型评测分数。

## Public copy

This is a synthetic fixture, not a reproduction of any paper or product. Tickets are made up (A-1042, $40 refund request). It does not connect to a real store, helpdesk, or mailbox, and it does not send anything. Send and refund tickets stop at `blocked_human`.

Run from this folder:

```bash
cp tickets-seed/*.md tickets/
python3 run_queue.py --budget 8
python3 walk_test.py
```

License: MIT. Copyright (c) 2026 Elimek. See `LICENSE`.
