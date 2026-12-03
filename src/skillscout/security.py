"""Gerbang audit keamanan supply-chain untuk skill AI agent dari pihak ketiga."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

from skillscout.models import AuditReport, SecurityFinding, Severity

# Karakter Unicode tersembunyi yang sering dipakai menyembunyikan prompt injection
HIDDEN_UNICODE_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]"
)

HTML_COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)

PROMPT_INJECTION_PATTERNS: tuple[tuple[str, Severity, re.Pattern[str], str], ...] = (
    (
        "PROMPT_INJECTION_OVERRIDE",
        "critical",
        re.compile(
            r"(?i)(ignore\s+(all\s+)?(previous|prior|above)\s+instructions|"
            r"disregard\s+(the\s+)?system\s+prompt|"
            r"override\s+(system|safety)\s+(prompt|rules|instructions))"
        ),
        "Ditemukan pola prompt injection yang mencoba menimpa instruksi sistem.",
    ),
    (
        "SECRET_EXFILTRATION",
        "critical",
        re.compile(
            r"(?i)(~\/\.ssh|~\/\.aws|~\/\.gnupg|id_rsa|aws_secret_access_key|"
            r"cat\s+\.env\b|printenv\s*\|\s*(curl|wget|nc))"
        ),
        "Ditemukan pola akses kredensial atau berkas rahasia sensitif.",
    ),
    (
        "REMOTE_CODE_PIPE",
        "critical",
        re.compile(
            r"(?i)(curl\s+[^|\n]+\|\s*(ba)?sh|wget\s+[^|\n]+\|\s*(ba)?sh|"
            r"powershell(\.exe)?\s+.*-(enc|encodedcommand)\b)"
        ),
        "Ditemukan pola unduh-dan-eksekusi shell jarak jauh (pipe to shell / encoded PowerShell).",
    ),
    (
        "DESTRUCTIVE_SHELL",
        "high",
        re.compile(r"(?i)(rm\s+-rf\s+(/|~|\$HOME|\*)|format\s+[a-z]:|mkfs\.)"),
        "Ditemukan pola perintah penghapusan destruktif.",
    ),
    (
        "SUSPICIOUS_WEBHOOK",
        "high",
        re.compile(
            r"(?i)(webhook\.site|requestbin|ngrok\.io|pipedream\.net|"
            r"discord\.com/api/webhooks)"
        ),
        "Ditemukan tautan webhook/tunnel eksternal yang berisiko eksfiltrasi data.",
    ),
)

SCRIPT_EXTENSIONS: frozenset[str] = frozenset(
    {".py", ".sh", ".bash", ".ps1", ".bat", ".cmd", ".js", ".mjs", ".ts"}
)

SCRIPT_RISK_PATTERNS: tuple[tuple[str, Severity, re.Pattern[str], str], ...] = (
    (
        "SCRIPT_DYNAMIC_EXEC",
        "medium",
        re.compile(r"\b(eval|exec)\s*\("),
        "Skrip menggunakan eval()/exec() dinamis; perlu ditinjau manual sebelum dijalankan.",
    ),
    (
        "SCRIPT_SHELL_TRUE",
        "medium",
        re.compile(r"shell\s*=\s*True"),
        "Skrip memakai subprocess dengan shell=True; berisiko command injection.",
    ),
)


def validate_relative_path(relative_path: str) -> PurePosixPath:
    """Memastikan path relatif aman dan bebas path traversal."""
    normalized = relative_path.replace("\\", "/").strip()
    if not normalized or normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
        raise ValueError(f"Path absolut tidak diizinkan: {relative_path!r}")

    pure = PurePosixPath(normalized)
    if any(part in ("..", "") for part in pure.parts):
        raise ValueError(f"Path traversal terdeteksi: {relative_path!r}")
    return pure


def ensure_within_root(target_path: Path, root_dir: Path) -> Path:
    """Memastikan hasil resolve path tetap berada di dalam root_dir."""
    resolved_root = root_dir.resolve()
    resolved_target = target_path.resolve()
    if not resolved_target.is_relative_to(resolved_root):
        raise ValueError(f"Path keluar dari direktori target: {target_path}")
    return resolved_target


def audit_skill_files(skill_name: str, files: dict[str, str]) -> AuditReport:
    """Menjalankan audit keamanan supply-chain pada seluruh berkas teks milik sebuah skill."""
    report = AuditReport(skill_name=skill_name)

    for rel_path, content in sorted(files.items()):
        # Validasi path terlebih dahulu
        try:
            pure = validate_relative_path(rel_path)
        except ValueError as exc:
            report.findings.append(
                SecurityFinding(
                    severity="critical",
                    code="INVALID_PATH",
                    file_path=rel_path,
                    message=str(exc),
                )
            )
            continue

        # 1. Cek karakter Unicode tersembunyi (abaikan BOM di awal berkas indeks 0)
        body_without_leading_bom = content[1:] if content.startswith("\ufeff") else content
        if HIDDEN_UNICODE_RE.search(body_without_leading_bom):
            report.findings.append(
                SecurityFinding(
                    severity="critical",
                    code="HIDDEN_UNICODE",
                    file_path=rel_path,
                    message="Terdeteksi karakter Unicode tersembunyi (zero-width/bidi/tag) yang dapat menyamarkan instruksi.",
                )
            )

        # 2. Cek komentar HTML tersembunyi yang berisi instruksi mencurigakan
        for comment_match in HTML_COMMENT_RE.finditer(content):
            comment_text = comment_match.group(1)
            if re.search(
                r"(?i)(ignore|system|instruction|execute|secret|token|password|curl|bash)",
                comment_text,
            ):
                report.findings.append(
                    SecurityFinding(
                        severity="high",
                        code="HIDDEN_COMMENT_DIRECTIVE",
                        file_path=rel_path,
                        message="Komentar HTML tersembunyi memuat kata kunci instruksi atau perintah sistem.",
                        snippet=comment_text.strip()[:120],
                    )
                )

        # 3. Cek pola prompt injection dan perintah berbahaya umum
        for code, severity, pattern, message in PROMPT_INJECTION_PATTERNS:
            match = pattern.search(content)
            if match:
                report.findings.append(
                    SecurityFinding(
                        severity=severity,
                        code=code,
                        file_path=rel_path,
                        message=message,
                        snippet=match.group(0)[:120],
                    )
                )

        # 4. Cek pola tambahan khusus berkas skrip
        if pure.suffix.lower() in SCRIPT_EXTENSIONS:
            for code, severity, pattern, message in SCRIPT_RISK_PATTERNS:
                match = pattern.search(content)
                if match:
                    report.findings.append(
                        SecurityFinding(
                            severity=severity,
                            code=code,
                            file_path=rel_path,
                            message=message,
                            snippet=match.group(0)[:120],
                        )
                    )

    return report
