from __future__ import annotations

LANGUAGES = {
    "en": "English",
    "ru": "Русский",
    "zh": "中文",
}

# Example free endpoint/model (user can change). OpenRouter provides free-tier models;
# availability may vary by region/provider.
DEFAULT_EXAMPLE_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_EXAMPLE_MODEL = "qwen/qwen-2.5-7b-instruct:free"

TEXT = {
    "en": {
        "app_subtitle": "Defensive Security Audit",
        "app_desc": "Scan a URL or local code path you own/are authorized to test. Generates defensive findings and documentation.",
        "target": "Target (URL or folder/file path):",
        "endpoint": "Analysis endpoint (chat/completions URL):",
        "api_key": "API key:",
        "model": "Model:",
        "remember_key": "Remember API key in local encrypted config",
        "ownership_label": "Ownership / permission attestation (edit placeholders):",
        "run_scan": "Run Defensive Scan",
        "clear_output": "Clear Output",
        "save_settings": "Save Settings",
        "instructions_btn": "Instructions",
        "language": "Language:",
        "theme": "Theme:",
        "light": "Light",
        "dark": "Dark",
        "ready": "Ready. Enter a target and analysis endpoint settings.",
        "output_label": "Scan output / report preview:",
        "report_placeholder": "Report will appear here after scan.\n",
        "settings_saved": "Settings saved locally.",
        "err_target": "Please enter a URL or folder/file path.",
        "err_api_key": "Please enter your API key.",
        "err_save": "Could not save settings: {e}",
        "ownership_required": "Ownership/permission attestation is required.",
        "ownership_placeholders": "Please replace all placeholders in the attestation.",
        "ownership_words": "Attestation must clearly state ownership or explicit permission.",
        "ownership_auth": "Attestation must clearly authorize the defensive review.",
        "ownership_short": "Attestation is too short.",
        "collecting": "Collecting target content...",
        "collected": "Content collected. Running analysis...",
        "scan_complete": "Scan complete. Report saved: {name}",
        "scan_complete_msg": "Scan complete.\n\nReport saved to:\n{path}",
        "error": "Error.",
        "starting_scan": "Starting defensive scan for: {target}\n",
        "instructions_title": "Instructions",
        "instructions_body": """SafeScope - Defensive Security Audit

1. Authorization
- Scan only targets you own or have explicit written permission to test.
- Fill in the ownership/permission attestation. Placeholders must be replaced.

2. Target
- Enter a website URL (http/https) or a local folder/file path.
- Localhost/local-network URLs are blocked by default.

3. Analysis endpoint
- Use a chat-completions compatible endpoint ending with /chat/completions.
- Enter your API key and model name.
- Example (free-tier, availability varies by region/provider):
  Endpoint: {endpoint}
  Model: {model}
  You can use any compatible provider/model available in your region.

4. Run scan
- Click "Run Defensive Scan". The app collects content, sends it for defensive analysis, and generates a Markdown report in the reports folder.

5. Settings and storage
- Settings/config are stored in the app's data folder inside the application root.
- API key is saved only if "Remember API key" is enabled (stored encrypted locally).
- Downloaded dependencies (launcher mode) are stored inside the application root.

6. Uninstall
- Run uninstall.exe in the application folder to remove app data/dependencies created by SafeScope.

Safety
- This tool is for defensive review only. It includes guardrails, but no automated filter is perfect.
- Do not use for unauthorized testing, exploitation, or bypassing security controls.""",
        "ownership_template": """I, [YOUR NAME], confirm on [DATE] that I own or have explicit written permission to test "[PROJECT/WEBSITE NAME]". I authorize this defensive security review. Signature/handle: [YOUR SIGNATURE].""",
    },
    "ru": {
        "app_subtitle": "Защитный аудит безопасности",
        "app_desc": "Проверяйте URL или локальный код, которым вы владеете или на который есть разрешение. Создаёт защитные находки и документацию.",
        "target": "Цель (URL или путь к папке/файлу):",
        "endpoint": "Endpoint анализа (URL chat/completions):",
        "api_key": "API ключ:",
        "model": "Модель:",
        "remember_key": "Запомнить API ключ в локальном зашифрованном конфиге",
        "ownership_label": "Подтверждение владения / разрешения (замените плейсхолдеры):",
        "run_scan": "Запустить защитный скан",
        "clear_output": "Очистить вывод",
        "save_settings": "Сохранить настройки",
        "instructions_btn": "Инструкция",
        "language": "Язык:",
        "theme": "Тема:",
        "light": "Светлая",
        "dark": "Тёмная",
        "ready": "Готово. Введите цель и настройки endpoint анализа.",
        "output_label": "Вывод сканирования / предпросмотр отчёта:",
        "report_placeholder": "Отчёт появится здесь после сканирования.\n",
        "settings_saved": "Настройки сохранены локально.",
        "err_target": "Введите URL или путь к папке/файлу.",
        "err_api_key": "Введите API ключ.",
        "err_save": "Не удалось сохранить настройки: {e}",
        "ownership_required": "Требуется подтверждение владения/разрешения.",
        "ownership_placeholders": "Замените все плейсхолдеры в подтверждении.",
        "ownership_words": "Подтверждение должно явно указывать владение или разрешение.",
        "ownership_auth": "Подтверждение должно явно разрешать защитную проверку.",
        "ownership_short": "Подтверждение слишком короткое.",
        "collecting": "Сбор содержимого цели...",
        "collected": "Содержимое собрано. Выполняется анализ...",
        "scan_complete": "Сканирование завершено. Отчёт сохранён: {name}",
        "scan_complete_msg": "Сканирование завершено.\n\nОтчёт сохранён:\n{path}",
        "error": "Ошибка.",
        "starting_scan": "Запуск защитного сканирования: {target}\n",
        "instructions_title": "Инструкция",
        "instructions_body": """SafeScope - Защитный аудит безопасности

1. Авторизация
- Сканируйте только цели, которыми владеете или на которые есть явное письменное разрешение.
- Заполните подтверждение владения/разрешения. Все плейсхолдеры нужно заменить.

2. Цель
- Введите URL сайта (http/https) или локальный путь к папке/файлу.
- Localhost/локальные сетевые URL по умолчанию блокируются.

3. Endpoint анализа
- Используйте совместимый endpoint chat/completions, заканчивающийся на /chat/completions.
- Введите API ключ и имя модели.
- Пример (бесплатный уровень, доступность зависит от региона/провайдера):
  Endpoint: {endpoint}
  Model: {model}
  Можно использовать любой совместимый провайдер/модель, доступные в вашем регионе.

4. Запуск скана
- Нажмите "Запустить защитный скан". Приложение соберёт содержимое, выполнит защитный анализ и создаст Markdown-отчёт в папке reports.

5. Настройки и хранение
- Настройки/конфиг хранятся в папке данных внутри корня приложения.
- API ключ сохраняется только если включено "Запомнить API ключ" (локально, в зашифрованном виде).
- Загружаемые зависимости (режим лаунчера) хранятся внутри корня приложения.

6. Удаление
- Запустите uninstall.exe в папке приложения для удаления данных/зависимостей, созданных SafeScope.

Безопасность
- Инструмент только для защитной проверки. Есть защитные ограничения, но никакой автоматический фильтр не идеален.
- Не используйте для несанкционированного тестирования, эксплуатации или обхода средств защиты.""",
        "ownership_template": """Я, [ВАШЕ ИМЯ], подтверждаю [ДАТА], что владею или имею явное письменное разрешение на тестирование "[НАЗВАНИЕ ПРОЕКТА/САЙТА]". Я разрешаю эту защитную проверку безопасности. Подпись/ник: [ПОДПИСЬ].""",
    },
    "zh": {
        "app_subtitle": "防御性安全审计",
        "app_desc": "扫描您拥有或已获明确授权测试的 URL 或本地代码路径。生成防御性发现和文档。",
        "target": "目标（URL 或文件夹/文件路径）：",
        "endpoint": "分析端点（chat/completions URL）：",
        "api_key": "API 密钥：",
        "model": "模型：",
        "remember_key": "将 API 密钥保存在本地加密配置中",
        "ownership_label": "所有权/授权声明（请替换占位符）：",
        "run_scan": "运行防御扫描",
        "clear_output": "清除输出",
        "save_settings": "保存设置",
        "instructions_btn": "使用说明",
        "language": "语言：",
        "theme": "主题：",
        "light": "浅色",
        "dark": "深色",
        "ready": "就绪。请输入目标和分析端点设置。",
        "output_label": "扫描输出 / 报告预览：",
        "report_placeholder": "扫描完成后将在此显示报告。\n",
        "settings_saved": "设置已本地保存。",
        "err_target": "请输入 URL 或文件夹/文件路径。",
        "err_api_key": "请输入 API 密钥。",
        "err_save": "无法保存设置：{e}",
        "ownership_required": "需要所有权/授权声明。",
        "ownership_placeholders": "请替换声明中的所有占位符。",
        "ownership_words": "声明必须明确说明所有权或明确授权。",
        "ownership_auth": "声明必须明确授权进行防御性审查。",
        "ownership_short": "声明太短。",
        "collecting": "正在收集目标内容...",
        "collected": "内容已收集。正在进行分析...",
        "scan_complete": "扫描完成。报告已保存：{name}",
        "scan_complete_msg": "扫描完成。\n\n报告已保存到：\n{path}",
        "error": "错误。",
        "starting_scan": "开始防御扫描：{target}\n",
        "instructions_title": "使用说明",
        "instructions_body": """SafeScope - 防御性安全审计

1. 授权
- 仅扫描您拥有或已获得明确书面许可的目标。
- 填写所有权/授权声明，必须替换所有占位符。

2. 目标
- 输入网站 URL（http/https）或本地文件夹/文件路径。
- 默认阻止 localhost/本地网络 URL。

3. 分析端点
- 使用以 /chat/completions 结尾的兼容 chat-completions 端点。
- 输入 API 密钥和模型名称。
- 示例（免费层级，可用性因地区/提供商而异）：
  Endpoint: {endpoint}
  Model: {model}
  您可以使用所在地区可用的任何兼容提供商/模型。

4. 运行扫描
- 点击“运行防御扫描”。应用将收集内容、执行防御性分析，并在 reports 文件夹生成 Markdown 报告。

5. 设置与存储
- 设置/配置存储在应用根目录内的数据文件夹中。
- 仅在启用“记住 API 密钥”时保存 API 密钥（本地加密存储）。
- 下载的依赖项（启动器模式）存储在应用根目录内。

6. 卸载
- 运行应用文件夹中的 uninstall.exe，删除 SafeScope 创建的数据/依赖项。

安全
- 本工具仅用于防御性审查。包含保护边界，但自动过滤并不完美。
- 请勿用于未经授权的测试、利用或绕过安全控制。""",
        "ownership_template": """我，[您的姓名]，在[日期]确认，我拥有或已获得对“[项目/网站名称]”进行测试的明确书面许可。我授权进行此次防御性安全审查。签名/昵称：[签名]。""",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    table = TEXT.get(lang) or TEXT["en"]
    val = table.get(key) or TEXT["en"].get(key) or key
    if kwargs:
        try:
            return val.format(**kwargs)
        except Exception:
            return val
    return val
