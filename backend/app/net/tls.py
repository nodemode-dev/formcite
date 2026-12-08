import functools
import os
import ssl

SYSTEM_BUNDLES = (
    "/etc/ssl/certs/ca-certificates.crt",
    "/etc/pki/tls/certs/ca-bundle.crt",
    "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem",
    "/etc/ssl/ca-bundle.pem",
    "/etc/ssl/cert.pem",
)


def bundled() -> str | None:
    try:
        import certifi
    except ImportError:
        return None
    path = certifi.where()
    return path if os.path.isfile(path) else None


@functools.cache
def context() -> ssl.SSLContext:
    made = ssl.create_default_context()
    for path in (*SYSTEM_BUNDLES, bundled()):
        if not path or not os.path.isfile(path):
            continue
        try:
            made.load_verify_locations(cafile=path)
        except (ssl.SSLError, OSError):
            continue
    return made


def roots() -> int:
    return int(context().cert_store_stats().get("x509_ca", 0))


def no_roots_message(host: str) -> str:
    return (
        f"FormCite found no trusted certificates, so it cannot check that {host} is who it says it is. "
        "Set SSL_CERT_FILE to this computer's certificate bundle (for example /etc/ssl/certs/ca-certificates.crt) and start FormCite again."
    )
