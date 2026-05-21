"""
Cookie管理器（可复用基类）
功能：封装Cookie的加载、解析、手动输入、保存，供任意爬虫项目继承或直接使用
特点：支持 JSON数组 / JSON对象 / 纯文本 三种Cookie格式，domain可配置
作者：Astro
创建时间：2026.05.21
"""

import requests
import json
import os


class CookieManager:
    """
    Cookie管理基类

    使用方式：
        # 方式一：直接使用
        cm = CookieManager(default_domain=".taobao.com")
        cm.load_cookies_from_file("cookies.json")

        # 方式二：继承
        class MyCrawler(CookieManager):
            def __init__(self):
                super().__init__(default_domain=".example.com")
    """

    def __init__(self, default_domain=".163.com"):
        """
        初始化Cookie管理器

        Args:
            default_domain (str): 默认Cookie作用域，如 ".taobao.com"
        """
        self.default_domain = default_domain
        self.session = requests.Session()

    # ==================== Cookie加载 ====================

    def load_cookies_from_file(self, cookie_file="cookies.json"):
        """
        从文件加载Cookie，自动识别格式

        支持格式：
          - JSON数组（浏览器插件导出）: [{"name":"x","value":"y","domain":".163.com"}, ...]
          - JSON对象（简单键值对）: {"MUSIC_U": "xxx", "__csrf": "yyy"}
          - 纯文本（每行一条）: MUSIC_U=xxx

        Args:
            cookie_file (str): Cookie文件路径

        Returns:
            bool: 加载成功返回True，失败返回False
        """
        try:
            if not os.path.exists(cookie_file):
                print(f"Cookie文件不存在: {cookie_file}")
                return False

            with open(cookie_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if content.startswith('[') or content.startswith('{'):
                self._load_json_cookies(content)
            else:
                self._load_text_cookies(content)

            print(f"成功加载Cookie，共{len(self.session.cookies)}个")
            return True

        except Exception as e:
            print(f"加载Cookie失败: {e}")
            return False

    def _load_json_cookies(self, content):
        """
        解析JSON格式的Cookie内容

        Args:
            content (str): JSON字符串
        """
        cookies_data = json.loads(content)

        if isinstance(cookies_data, list):
            # JSON数组格式：[{"name":"x","value":"y","domain":".163.com"}, ...]
            for cookie in cookies_data:
                if 'name' not in cookie or 'value' not in cookie:
                    continue
                # 如果有domain字段，检查是否匹配；没有则用默认domain
                domain = cookie.get('domain', self.default_domain)
                self.session.cookies.set(
                    name=cookie['name'],
                    value=cookie['value'],
                    domain=domain,
                    path=cookie.get('path', '/'),
                    secure=cookie.get('secure', False)
                )

        elif isinstance(cookies_data, dict):
            # JSON对象格式：{"key1": "val1", "key2": "val2"}
            for name, value in cookies_data.items():
                self.session.cookies.set(name, value, domain=self.default_domain)

    def _load_text_cookies(self, content):
        """
        解析纯文本格式的Cookie内容（每行一条 name=value，支持#注释）

        Args:
            content (str): 文本内容
        """
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                if '=' in line:
                    name, value = line.split('=', 1)
                    self.session.cookies.set(
                        name.strip(), value.strip(),
                        domain=self.default_domain
                    )

    # ==================== Cookie字符串解析 ====================

    def set_cookies_from_string(self, cookie_string):
        """
        从Cookie字符串解析并注入Session

        Args:
            cookie_string (str): 浏览器复制的Cookie字符串
                                 格式: "name1=value1; name2=value2; ..."

        Returns:
            bool: 设置成功返回True，失败返回False
        """
        try:
            cookies = {}
            for cookie in cookie_string.split(';'):
                cookie = cookie.strip()
                if '=' in cookie:
                    name, value = cookie.split('=', 1)
                    # split('=', 1) 只按第一个=分割，避免value中的=被切断
                    cookies[name.strip()] = value.strip()
                    self.session.cookies.set(
                        name.strip(), value.strip(),
                        domain=self.default_domain
                    )

            print(f"成功设置Cookie，共{len(cookies)}个")
            return True

        except Exception as e:
            print(f"设置Cookie失败: {e}")
            return False

    # ==================== 手动输入 ====================

    def input_cookies_manually(self):
        """
        交互式手动输入Cookie字符串

        Returns:
            bool: 输入成功返回True，未输入返回False
        """
        print("\n请输入Cookie (格式: name1=value1; name2=value2; ...):")
        print("或者输入单个重要Cookie (如: MUSIC_U=xxx):")
        cookie_string = input().strip()

        if cookie_string:
            return self.set_cookies_from_string(cookie_string)
        return False

    # ==================== Cookie保存 ====================

    def save_cookies_to_file(self, filename):
        """
        将当前Session中的Cookie导出为JSON文件

        Args:
            filename (str): 保存路径

        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            cookies_dict = {}
            for cookie in self.session.cookies:
                cookies_dict[cookie.name] = cookie.value

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(cookies_dict, f, indent=2, ensure_ascii=False)

            print(f"Cookie已保存到: {filename}")
            return True

        except Exception as e:
            print(f"保存Cookie失败: {e}")
            return False

    # ==================== 辅助方法 ====================

    def get_cookie_count(self):
        """返回当前Session中的Cookie数量"""
        return len(self.session.cookies)

    def clear_cookies(self):
        """清空当前Session中的所有Cookie"""
        self.session.cookies.clear()
        print("Cookie已清空")

    def list_cookies(self):
        """列出当前Session中所有Cookie的名称（用于调试）"""
        for cookie in self.session.cookies:
            print(f"  {cookie.name} = {cookie.value[:50]}{'...' if len(cookie.value) > 50 else ''}")
