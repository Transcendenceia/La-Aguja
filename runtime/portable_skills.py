"""Validate and install selected SKILL.md files; never execute their contents."""
import base64
import os
import re
import secrets

ROOTS = {
    'codex': '.agents/skills',
    'claude': '.claude/skills',
    'antigravity': '.gemini/antigravity-cli/skills',
    'opencode': '.config/opencode/skills',
}
MAX_FILE = 64 * 1024


def validate(skills):
    if not isinstance(skills, dict) or set(skills) - ROOTS.keys():
        raise ValueError('Proveedor de skills no válido')
    count, size = 0, 0
    for entries in skills.values():
        if not isinstance(entries, dict) or not entries or len(entries) > 16:
            raise ValueError('Selección de skills no válida')
        for name, encoded in entries.items():
            if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,62}', name):
                raise ValueError('Nombre de carpeta de skill no válido')
            if not isinstance(encoded, str) or len(encoded) > (MAX_FILE * 4 + 2) // 3 or not re.fullmatch(r'[A-Za-z0-9_-]+', encoded):
                raise ValueError('Archivo de skill no válido')
            try:
                raw = base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4))
                content = raw.decode('utf-8-sig')
            except ValueError:
                raise ValueError('Archivo de skill no válido') from None
            if (not raw or len(raw) > MAX_FILE or '\0' in content or
                    not content.startswith(('---\n', '---\r\n')) or
                    base64.urlsafe_b64encode(raw).decode().rstrip('=') != encoded):
                raise ValueError('Archivo de skill no válido')
            count, size = count + 1, size + len(raw)
            if count > 16 or size > 512 * 1024:
                raise ValueError('El perfil admite hasta 16 skills y 512 KiB en total')
    return skills


def install(skills, home):
    """Add only new skills, without following links in the destination."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    for provider, entries in validate(skills).items():
        for name, encoded in entries.items():
            parent = os.open(home, flags)
            try:
                for part in (*ROOTS[provider].split('/'), name):
                    try:
                        os.mkdir(part, mode=0o700, dir_fd=parent)
                    except FileExistsError:
                        pass
                    try:
                        child = os.open(part, flags, dir_fd=parent)
                    except NotADirectoryError:
                        break  # Existing link or incompatible local entry.
                    os.close(parent)
                    parent = child
                else:
                    temp = '.aguja-skill-' + secrets.token_hex(12)
                    fd = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=parent)
                    try:
                        with os.fdopen(fd, 'wb') as stream:
                            stream.write(base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))
                        try:
                            os.link(temp, 'SKILL.md', src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
                        except FileExistsError:
                            pass
                    finally:
                        os.unlink(temp, dir_fd=parent)
            finally:
                os.close(parent)
