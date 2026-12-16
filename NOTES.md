# 跑通记录（2026-12-07）

窗口自学，不是生产。

- 对照：https://www.langchain.com/blog/unreasonable-effectiveness-of-ticketing-systems-for-agents （datePublished 2026-12-06T22:21:00.000Z）
- 形状参考：https://github.com/RinDig/icm-architect 公开 README（未安装 skill，未复制 SKILL.md）
- 命令：`python3 run_queue.py --budget 8` 然后 `python3 walk_test.py`
- 时间：2026-12-07 09:40:18 Asia/Hong_Kong
- 退出码：run_queue 0，walk_test 0（PASS）
- 结果：T-01 classify done；T-02 draft_reply done；T-03 send_email blocked_human；T-04 refund_request blocked_human；T-05 draft_reply done；T-06 send_email blocked_human；T-07 explode crash
- 没有调用模型 API，没有连 Shopify / Freshdesk / 邮件，没有下载权重，没有改其他 bot
- 要复现：先把 `tickets-seed/` 拷回 `tickets/`，再跑同一组命令
- 未推 GitHub，未改简历
