"""
全局配置文件
"""
import os
from datetime import timedelta

# ========== 数据库配置 ==========
# 获取当前app目录的父目录（backend目录）
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(APP_DIR, "warehouse.db")  # 已经在backend目录中


def _load_env_file(env_path: str) -> None:
    """
    极简 .env 加载器（无第三方依赖）

    - 仅解析 KEY=VALUE 形式的行，忽略空行和 # 注释
    - 已存在于环境变量中的键不会被覆盖（环境变量优先级更高）
    """
    if not os.path.exists(env_path):
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = value
    except Exception:  # noqa: BLE001 - 配置加载失败不应阻塞启动
        pass


_load_env_file(os.path.join(APP_DIR, ".env"))

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{DB_PATH}"  # 使用绝对路径
)


# ========== JWT认证配置 ==========
def _resolve_secret_key() -> str:
    """
    解析 JWT 签名密钥

    优先级：环境变量 SECRET_KEY > backend/.jwt_secret 文件 > 自动生成并落盘
    不再使用硬编码的默认密钥，避免被用于伪造管理员令牌。
    """
    env_secret = os.getenv("SECRET_KEY", "").strip()
    if env_secret:
        return env_secret

    secret_file = os.path.join(APP_DIR, ".jwt_secret")
    if os.path.exists(secret_file):
        try:
            with open(secret_file, "r", encoding="utf-8") as f:
                stored = f.read().strip()
            if stored:
                return stored
        except Exception:  # noqa: BLE001
            pass

    import secrets

    generated = secrets.token_urlsafe(48)
    try:
        with open(secret_file, "w", encoding="utf-8") as f:
            f.write(generated)
    except Exception:  # noqa: BLE001 - 只读环境下降级为仅本次进程有效
        pass
    return generated


SECRET_KEY = _resolve_secret_key()
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8小时
REFRESH_TOKEN_EXPIRE_DAYS = 7

# ========== 日志配置 ==========
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = os.getenv("LOG_DIR", "logs")
LOG_FILE = os.path.join(LOG_DIR, "warehouse.log")
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 10

# ========== 跨域配置 ==========
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
    "http://localhost:8081",
    "http://localhost:8082",
    "http://localhost:8083",
    "http://localhost:8084",
    "http://localhost:8085",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8080",
    "http://127.0.0.1:8081",
    "http://127.0.0.1:8082",
    "http://127.0.0.1:8083",
    "http://127.0.0.1:8084",
    "http://127.0.0.1:8085",
]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_METHODS = ["*"]
CORS_ALLOW_HEADERS = ["*"]

# ========== 系统配置 ==========
APP_NAME = "矿山智能仓储系统"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "基于FastAPI的仓储管理后端系统"

# ========== 业务配置 ==========
# 超级管理员角色
SUPER_ADMIN_ROLE = "super_admin"

# 系统角色
SYSTEM_ROLES = [
    "super_admin",          # 超级管理员
    "employee",             # 车间普通员工
    "team_leader",          # 车间班长
    "department_leader",    # 部门领导
    "warehouse_manager",    # 库管
    "finance",              # 财务
    "procurement_officer",  # 采购员
    "warehouse_operator",   # 库管（执行出入库操作）
    "receiving_inspector",  # 到货审核员（验收物资）
    "technical_officer",    # 技术员
    "requester",            # 申请人
    "approver",             # 审批人
    "viewer",               # 查看员
    "electrical_inspector",  # 电气验收员
    "mechanical_inspector",  # 机械验收员
    "logistics_inspector",   # 后勤验收员
]

# 不需要认证的接口
UNAUTHENTICATED_PATHS = [
    "/api/auth/login",
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
]

# ========== 密码策略 ==========
MIN_PASSWORD_LENGTH = 8
PASSWORD_REQUIRE_UPPERCASE = True
PASSWORD_REQUIRE_LOWERCASE = True
PASSWORD_REQUIRE_DIGITS = True
PASSWORD_REQUIRE_SPECIAL = False  # 特殊字符可选

# ========== 分页配置 ==========
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 10000

# ========== 用友NC6.5对接配置 ==========
NC_API_URL = os.getenv("NC_API_URL", "http://localhost:8080/nc-api")
NC_API_TIMEOUT = int(os.getenv("NC_API_TIMEOUT", "30"))  # 30秒超时
NC_MAX_RETRY = int(os.getenv("NC_MAX_RETRY", "3"))  # 最多重试3次
NC_API_TOKEN = os.getenv("NC_API_TOKEN", "your-nc-token")  # NC API令牌

# ========== 库存并发控制配置 ==========
INVENTORY_LOCK_TIMEOUT = int(os.getenv("INVENTORY_LOCK_TIMEOUT", "10"))  # 库存锁超时时间
INVENTORY_CHECK_INTERVAL = int(os.getenv("INVENTORY_CHECK_INTERVAL", "3600"))  # 库存一致性检查间隔（秒）

# ========== AI智能搜索配置 ==========
# 密钥通过环境变量或 backend/.env 提供（DEEPSEEK_API_KEY / AI_API_KEY）
AI_API_KEY = os.getenv("DEEPSEEK_API_KEY", "") or os.getenv("AI_API_KEY", "")
AI_API_URL = os.getenv("AI_API_URL", "https://api.deepseek.com/chat/completions")
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")

# ========== 通义千问视觉识别配置 ==========
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_API_URL = os.getenv("QWEN_API_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions")
QWEN_VL_MODEL = os.getenv("QWEN_VL_MODEL", "qwen-vl-max")

# ========== 业务风控配置 ==========
# 禁止重复审核
PREVENT_DUPLICATE_APPROVAL = True
# 禁止修改已审核单据
PREVENT_MODIFY_APPROVED_ORDER = True
# 禁止超量领用
PREVENT_EXCESS_requisition = True
# 禁止负库存
PREVENT_NEGATIVE_INVENTORY = True