# Task 8 完成报告

## 概述
创建了系统集成调试与试压试验报告模板 (`docs/commissioning/commissioning-report.md`)，指导实验人员进行全系统集成调试。

## 文件创建

- `docs/commissioning/commissioning-report.md` — 完整的调试报告模板，覆盖 5 个调试步骤

## 报告内容

1. **Step 1: 全系统气密性检验** — 逐级加压 (0.5 MPa 台阶, 5 min 保压/级, 2.0 MPa 保压 30 min, 压降 ≤0.02 MPa), 26 点检漏清单, 安全阀起跳测试 (2.5 MPa), 故障处理流程
2. **Step 2: 注油-成像联合调试** — 常压干式, 5s 间隔, 1 mL/min, 10 min 运行, run_experiment.py CLI 示例, 文件完整性验证 (pressure.csv ≥600 行, TIFF ≈120 帧)
3. **Step 3: 管路压力传感器标定** — 5 点线性拟合 (0/0.5/1.0/1.5/2.0 MPa), 标定系数写入 `pressure_daq.py` 精确行号映射 (Line 48-51 替换 TODO, Line 13-19 增加实例属性), 验证 ≤0.5% FS
4. **Step 4: 常压完整试运行** — 0.5 MPa 围压, 恒ΔP=0.2 MPa, 30 min 运行, 全流程 (装土→注水→法兰→加压→注油→采集→泄压→排液→清洗), 16 项准备清单
5. **Step 5: 调试报告编撰** — 关键参数汇总表, 成像系统参数总表, 问题与改进措施汇总, 签字确认

## 一致性审查

- 所有压力值 (0.5/1.0/1.5/2.0/2.5 MPa) 与设计文档一致
- 保压时间 (5 min/台阶, 30 min @ 2.0 MPa) 与任务要求一致
- 压降合格标准 (≤0.02 MPa/30 min) 与任务要求一致
- 安全阀起跳 (2.5 MPa) 与设计一致
- 图像间隔 (5s, 1-30s 范围), 无损 TIFF 格式, 时间戳对齐
- 喷孔规格 (0.3/0.5/0.8 mm, 初始 0.5 mm) 正确
- 恒压差和恒流量双模式均覆盖
- 全气/液管路卡套式接头, 气密性检漏要求覆盖
- 标定代码位置映射到 `pressure_daq.py` 具体行号
- 文档风格与既有 assembly logs (box-installation-log.md, injection-setup-log.md, imaging-setup-log.md) 一致: 详细操作步骤, QC 检查表带空白字段, 记录表带空白值, ASCII 图表, 拍照清单, 故障排查
- 步调覆盖设计文档第九节 (实验操作流程) 的全流程
