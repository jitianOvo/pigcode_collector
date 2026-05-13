# 小猪码收集

一个面向技术论坛与资源站点的内容聚合小项目。

当前版本已经完成两件基础工作：

1. 把零散脚本整理成了正式的 Python 包结构。
2. 为后续扩展更多站点、搜索能力和移动端展示预留了统一接口。

## 当前目录

```text
.
|-- main.py
|-- pyproject.toml
`-- src
    |-- design
    |   `-- plan.md
    |-- legacy
    |   `-- web
    `-- pigcode_collector
        |-- __init__.py
        |-- base.py
        |-- cli.py
        |-- models.py
        |-- registry.py
        |-- service.py
        |-- utils.py
        `-- sources
            |-- __init__.py
            |-- forum_52pojie.py
            |-- jr40.py
            |-- kanxue.py
            |-- mt.py
            `-- zhenniu.py
```

## 运行方式

```bash
python main.py list
python main.py fetch --source mt
python main.py fetch --all --pretty
python main.py serve --reload
```

`src/legacy/web` 中保留了原始脚本，方便继续对照和回溯。

## Web 面板

启动后访问：

```text
http://127.0.0.1:8000
```

同时提供 API：

```text
GET /api/sources
GET /api/dashboard?source=all
GET /api/dashboard?source=mt&refresh=true
GET /api/results/{source_id}
GET /health
```
