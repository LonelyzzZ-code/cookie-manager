# cookie-manager

可复用的 Python Cookie 管理工具，封装了 Cookie 的加载、解析、保存，供任意爬虫项目直接使用或继承。

## 快速开始

```python
from cookie_manager import CookieManager

# 方式一：直接使用
cm = CookieManager(default_domain=".example.com")
cm.load_cookies_from_file("cookies.json")

# 方式二：继承
class MyCrawler(CookieManager):
    def __init__(self):
        super().__init__(default_domain=".example.com")
```

## 安装

```bash
pip install -r requirements.txt
```

## 支持的 Cookie 格式

| 格式 | 示例 |
|------|------|
| JSON 数组（浏览器插件导出） | `[{"name":"x","value":"y","domain":".163.com"}]` |
| JSON 对象（简单键值对） | `{"MUSIC_U": "xxx", "__csrf": "yyy"}` |
| 纯文本（每行一条） | `MUSIC_U=xxx` |
| 浏览器复制字符串 | `name1=value1; name2=value2` |

## API

| 方法 | 说明 |
|------|------|
| `load_cookies_from_file(path)` | 从文件加载 Cookie，自动识别格式 |
| `set_cookies_from_string(str)` | 从字符串解析 Cookie |
| `input_cookies_manually()` | 交互式输入 Cookie |
| `save_cookies_to_file(path)` | 导出 Cookie 到 JSON 文件 |
| `clear_cookies()` | 清空所有 Cookie |
| `list_cookies()` | 列出当前所有 Cookie |
