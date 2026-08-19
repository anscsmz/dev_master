"""统一异常模块：自定义业务异常 + 注册 FastAPI 异常处理器。

功能说明：
- BizError：业务异常（携带 code 与 message）。未捕获时统一转换为信封 {code,data,message}。
- register_exception_handlers(app)：注册全局异常处理器，覆盖校验失败、未认证、无权限、
  不存在、冲突、参数错误、文件异常、服务器错误，错误码表见实施方案 §4.5。

统一响应信封：{ "code": int, "message": str, "data": any }
- 成功：code=0；失败：非零业务码（见下）。
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class BizError(Exception):
    """业务异常基类。

    :param code: 业务码（与实施方案 §4.5 错误码表一致）
    :param message: 提示信息
    :param status: 对应 HTTP 状态码
    """

    def __init__(self, code: int = 5000, message: str = "服务器内部错误", status: int = 500):
        self.code = code
        self.message = message
        self.status = status
        super().__init__(message)


def _envelope(code: int, message: str, data=None):
    """构造统一响应信封。"""
    return {"code": code, "message": message, "data": data}


def register_exception_handlers(app: FastAPI) -> None:
    """注册全局异常处理器，确保错误也以信封结构返回（前端按 code 判断）。"""

    @app.exception_handler(BizError)
    async def biz_handler(request: Request, exc: BizError):
        return JSONResponse(status_code=exc.status, content=_envelope(exc.code, exc.message))

    @app.exception_handler(HTTPException)
    async def http_handler(request: Request, exc: HTTPException):
        # Starlette HTTPException 映射到业务码（401->1001, 403->1003, 404->1004）
        code_map = {401: 1001, 403: 1003, 404: 1004}
        code = code_map.get(exc.status_code, exc.status_code)
        return JSONResponse(status_code=exc.status_code, content=_envelope(code, str(exc.detail)))

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        # 请求参数校验失败（422 -> 业务码 2001）
        # 注意：exc.errors() 可能包含原始请求体字节（bytes），直接用 json.dumps 会报
        # "Object of type bytes is not JSON serializable"，故用 jsonable_encoder 规整。
        return JSONResponse(status_code=422, content=_envelope(2001, "请求参数校验失败", data=jsonable_encoder(exc.errors())))

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception):
        # 兜底：未捕获异常统一为 5000
        return JSONResponse(status_code=500, content=_envelope(5000, "服务器内部错误"))
