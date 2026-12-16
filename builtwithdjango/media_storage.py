import re
from urllib.parse import urlsplit


def media_config(options, public_host):
    """Keep S3 writes on the API endpoint and serve R2 media via its HTTPS domain."""
    endpoint = options["endpoint_url"].rstrip("/")
    if not (urlsplit(endpoint).hostname or "").endswith(".r2.cloudflarestorage.com"):
        if public_host:
            raise ValueError("R2_MEDIA_HOST requires an R2 endpoint")
        return f"{endpoint}/{options['bucket_name']}/", options

    if not endpoint.startswith("https://") or not re.fullmatch(
        r"(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}", public_host
    ):
        raise ValueError("R2 requires an HTTPS endpoint and a bare R2_MEDIA_HOST hostname")

    return f"https://{public_host}/", {
        **options,
        "endpoint_url": endpoint,
        "custom_domain": public_host,
        "region_name": "auto",
        "default_acl": None,
        "querystring_auth": False,
        "signature_version": "s3v4",
    }
