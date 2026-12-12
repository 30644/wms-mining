"""
系统数据备份
端点: /api/system/backup | list | download/{filename} | delete/{filename}

安全说明：
- 所有接口仅超级管理员可用（备份文件等同于整库数据）
- 文件名必须通过白名单校验，且解析后的真实路径必须位于备份目录内，
  防止通过 ../ 或 ..\\ 读取、删除、覆盖备份目录以外的文件
"""
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.utils.auth import require_roles_strict

router = APIRouter()

BACKUP_DIR = (Path(__file__).resolve().parent.parent.parent / "backups").resolve()
DB_PATH = (Path(__file__).resolve().parent.parent.parent / "warehouse.db").resolve()

# 仅允许字母、数字、下划线、短横线、点，长度受限
_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,120}$")

_only_super_admin = require_roles_strict("super_admin")


def _ensure_backup_dir():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def _backup_filename():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"backup_{ts}.db"


def _safe_backup_path(filename: str) -> Path:
    """
    将用户传入的文件名校验后解析为备份目录内的绝对路径

    拒绝：包含路径分隔符、非法字符、以及解析后逃逸出备份目录的路径
    """
    if not filename or not _SAFE_NAME_RE.match(filename) or ".." in filename:
        raise HTTPException(status_code=400, detail="非法的备份文件名")

    target = (BACKUP_DIR / filename).resolve()
    try:
        target.relative_to(BACKUP_DIR)
    except ValueError:
        raise HTTPException(status_code=400, detail="非法的备份文件路径")

    if target.parent != BACKUP_DIR:
        raise HTTPException(status_code=400, detail="非法的备份文件路径")

    return target


@router.post("/create", summary="立即备份数据库")
async def create_backup(_=Depends(_only_super_admin)):
    _ensure_backup_dir()
    filename = _backup_filename()
    dst = _safe_backup_path(filename)
    shutil.copy2(str(DB_PATH), str(dst))
    size = dst.stat().st_size
    return {"code": 0, "message": "备份成功", "data": {
        "filename": filename, "size": size,
        "created_at": datetime.fromtimestamp(dst.stat().st_mtime).isoformat()
    }}


@router.get("/list", summary="获取备份文件列表")
async def list_backups(_=Depends(_only_super_admin)):
    _ensure_backup_dir()
    files = []
    for f in sorted(BACKUP_DIR.glob("backup_*.db"), reverse=True):
        stat = f.stat()
        files.append({
            "filename": f.name,
            "size": stat.st_size,
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
        })
    return {"code": 0, "data": {"list": files}}


@router.get("/download/{filename}", summary="下载备份文件")
async def download_backup(filename: str, _=Depends(_only_super_admin)):
    _ensure_backup_dir()
    path = _safe_backup_path(filename)
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="备份文件不存在")
    return FileResponse(str(path), filename=path.name,
                        media_type="application/octet-stream")


@router.delete("/{filename}", summary="删除备份文件")
async def delete_backup(filename: str, _=Depends(_only_super_admin)):
    _ensure_backup_dir()
    path = _safe_backup_path(filename)
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="备份文件不存在")
    os.remove(str(path))
    return {"code": 0, "message": "备份文件已删除"}


@router.post("/{filename}/restore", summary="恢复备份")
async def restore_backup(filename: str, _=Depends(_only_super_admin)):
    _ensure_backup_dir()
    src = _safe_backup_path(filename)
    if not src.exists() or not src.is_file():
        raise HTTPException(status_code=404, detail="备份文件不存在")
    # 先备份当前数据库
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    pre_restore = BACKUP_DIR / f"pre_restore_{ts}.db"
    shutil.copy2(str(DB_PATH), str(pre_restore))
    # 恢复
    shutil.copy2(str(src), str(DB_PATH))
    return {"code": 0, "message": f"已从 {filename} 恢复数据库，恢复前备份为 {pre_restore.name}"}