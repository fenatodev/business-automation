"""Interface simplificada para operadores de pequenas empresas.

Página amigável, sem jargão técnico, focada em experiência do usuário.
Não exige token Bearer no frontend (usa login simples com email/senha).
"""

from pathlib import Path
import ipaddress

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse

from app.dependencies import require_operator
from app.dependencies import AccessIdentity

router = APIRouter(prefix="/simple", include_in_schema=False)

_ASSETS = Path(__file__).resolve().parents[1] / "simple_ui"
_ALLOWED_HOSTS = {"localhost", "127.0.0.1", "::1", "testserver"}

_HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'self' https://fonts.googleapis.com https://fonts.gstatic.com; "
        "script-src 'self'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "connect-src 'self'; "
        "form-action 'self'; "
        "base-uri 'none'; "
        "frame-ancestors 'none'; "
        "object-src 'none'"
    ),
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


def _local_only(request: Request) -> None:
    """Restringe acesso a redes privadas (loopback, Tailscale, LAN local).
    Não expor na rede pública sem auth.
    """
    client = request.client
    hostname = request.url.hostname
    if client is not None and client.host == "testclient":
        if hostname == "testserver":
            return
    else:
        try:
            ip = ipaddress.ip_address(client.host)
            # Permite loopback e redes privadas (RFC 1918 + CGNAT Tailscale)
            if ip.is_loopback or ip.is_private:
                return
        except ValueError:
            pass
    raise HTTPException(status_code=404, detail="Not found")


def _static_response(request: Request, filename: str, media_type: str):
    _local_only(request)
    return FileResponse(
        _ASSETS / filename,
        media_type=media_type,
        headers=_HEADERS,
    )


@router.get("")
def simple_page(request: Request):
    return _static_response(request, "index.html", "text/html")


@router.get("/login.html")
def login_page(request: Request):
    return _static_response(request, "login.html", "text/html")


@router.get("/register.html")
def register_page(request: Request):
    return _static_response(request, "register.html", "text/html")


@router.get("/auth.js")
def auth_script(request: Request):
    return _static_response(request, "auth.js", "text/javascript")


@router.get("/app.js")
def simple_script(request: Request):
    return _static_response(request, "app.js", "text/javascript")


@router.get("/styles.css")
def simple_styles(request: Request):
    return _static_response(request, "styles.css", "text/css")


@router.get("/termos.html")
def termos_page(request: Request):
    return _static_response(request, "termos.html", "text/html")


@router.get("/privacidade.html")
def privacidade_page(request: Request):
    return _static_response(request, "privacidade.html", "text/html")


@router.get("/landing.html")
def landing_page(request: Request):
    return _static_response(request, "landing.html", "text/html")
