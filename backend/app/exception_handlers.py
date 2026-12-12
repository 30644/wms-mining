"""
全局异常处理
"""
import uuid

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.utils.logger import logger

GENERIC_SERVER_ERROR_MESSAGE = "服务器内部错误，请稍后重试或联系管理员"


async def global_exception_handler(request: Request, exc: Exception):
    """
    全局异常处理器

    安全说明：不把内部异常信息（SQL 语句、文件路径、堆栈片段）返回给前端，
    只返回可追踪的 error_id，具体原因写入服务端日志。
    """
    error_id = uuid.uuid4().hex[:12]
    logger.error(
        f"全局异常捕获 | error_id={error_id} | 路径: {request.url.path} | 异常: {str(exc)}"
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": GENERIC_SERVER_ERROR_MESSAGE,
            "detail": f"错误编号：{error_id}（请将编号提供给管理员定位问题）"
        }
    )


async def http_exception_handler(request: Request, exc: Exception):
    """
    HTTP异常处理器

    安全说明：5xx 统一隐去内部详情（部分路由会把 str(e) 塞进 detail），
    4xx 保留业务提示供前端展示。
    """
    status_code = getattr(exc, "status_code", 500)
    detail = getattr(exc, "detail", None)

    if status_code >= 500:
        error_id = uuid.uuid4().hex[:12]
        logger.error(
            f"HTTP异常(5xx) | error_id={error_id} | 状态码: {status_code} | "
            f"路径: {request.url.path} | 信息: {detail}"
        )
        return JSONResponse(
            status_code=status_code,
            content={
                "code": status_code,
                "message": GENERIC_SERVER_ERROR_MESSAGE,
                "detail": f"错误编号：{error_id}"
            }
        )

    logger.warning(f"HTTP异常 | 状态码: {status_code} | 路径: {request.url.path} | 信息: {detail}")

    return JSONResponse(
        status_code=status_code,
        content={
            "code": status_code,
            "message": detail,
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    参数验证异常处理器
    """
    errors = exc.errors()
    error_messages = []
    
    for error in errors:
        field = '.'.join(str(x) for x in error['loc'][1:])
        error_messages.append(f"{field}: {error['msg']}")
    
    logger.warning(f"参数验证失败 | 路径: {request.url.path} | 错误: {error_messages}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "code": 422,
            "message": "参数验证失败",
            "detail": error_messages
        }
    )


async def integrity_error_handler(request: Request, exc: IntegrityError):
    """
    数据库完整性异常处理器（如唯一约束冲突）
    """
    logger.warning(f"数据库完整性错误 | {str(exc)}")
    
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "code": 409,
            "message": "数据已存在或违反约束条件",
            "detail": "请检查输入数据是否重复或不符合要求"
        }
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """
    SQLAlchemy异常处理器
    """
    logger.error(f"数据库异常 | {str(exc)}")
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "数据库操作失败",
            "detail": "请稍后重试或联系管理员"
        }
    )
