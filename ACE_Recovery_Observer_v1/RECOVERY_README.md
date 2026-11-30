# ACE Recovery Observer v1 — 只读恢复观察

日期：2026-11-30。仅合成研究，恢复执行权限与临床发布 NO_GO。

基于已核对的 frozen bb7419c27b50 源码；原64文件保持原字节。新功能只调用可信本地合成对象的读取方法，生成分类与快照摘要。没有pending清除、finish重试、动作重放、自动恢复或部署入口。历史FREEZE_RECEIPT仅表示Windows用户提供的历史输出；不代表本轮新代码已在Windows运行。

| 分类 | 人工复核含义 |
|---|---|
| HOLD_PENDING_WITHOUT_LOCAL_JOURNAL | authority pending，但无本地journal；不推断动作从未发生 |
| HOLD_AMBIGUOUS_LOCAL_ACTION | INTENT或未完成outbox，结果不明；保持阻断 |
| OBSERVED_LOCAL_COMPLETION_HOLD | 本地记录为ALLOW/DONE，但authority pending；不是外部动作完成证明，不授权finish |
| HOLD_INCONSISTENT_OR_QUARANTINED | 状态对不上或隔离，停止恢复 |
| HOLD_READ_OR_INTEGRITY_ERROR | 读取或本地完整性错误，停止恢复 |
| HOLD_AUTHORITY_CHANGED | 两次读取之间状态变化，停止解释 |
| OBSERVED_IDLE_NOT_RECOVERY_APPROVAL | 观察到空闲且head相同，不授予执行权限 |

多数据库读取不是一致性快照。首尾authority相同也无法排除ABA、其他本地数据库的并发变化或完整快照回滚。人工决策需在停写、保全证据的副本上另行审查。摘要不含原始患者字段，但不构成去标识化认证。

本轮新增7项定向测试覆盖分类、HMAC异常、删除、变化检测。每次检查前后比较四数据库dump与total_changes，检验可信夹具中的观察过程没有数据库写入；这些不是全面的OS级只读保证。模拟finish失败不是新增真实进程崩溃测试；先前两个os._exit证据保持其原有范围。

## Windows

解压到新目录，进入本文件所在文件夹：

```powershell
python .\run_recovery_review.py
Write-Host "RECOVERY_REVIEW_EXIT_CODE=$LASTEXITCODE"
```

入口验证源码hash，运行7项观察器测试，输出新日志与回执。通过仅表示观察器工程测试PASS，恢复授权始终false。新入口Windows尚未验证。此前146/16/8结果不继承为本轮新代码验证数。

## 下一阶段决策

需要定义不可重放的恢复工单：具体冻结快照、请求身份和动作证据；区分否决、继续隔离和人工确认已完成。外部身份、双人批准、一次性恢复票据、持久化防重放及执行事务仍未实现。此包只准备诊断依据，不假装已完成恢复系统。

| Why Continue | Stop / Kill Criteria |
|---|---|
| 保留pending同时定位证据缺口 | 出现自动清pending或动作重放则停止 |
| 用实际状态生成有限分类 | 把本地DONE当外部完成证明则停止 |
| 观察过程不写数据库 | 输入变化、完整性错误或并发疑点保持HOLD |
