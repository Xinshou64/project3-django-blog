import os
import secrets


def get_secret_key(base_dir):
    """本地首次启动时生成密钥。密钥文件不加入 Git。"""
    if key := os.environ.get("DJANGO_SECRET_KEY"):
        return key
    path = base_dir / ".local-key"
    if not path.exists():
        path.write_text(secrets.token_urlsafe(48), encoding="ascii")
    return path.read_text(encoding="ascii").strip()
