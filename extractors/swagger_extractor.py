import json

from extractors.helpers.swagger import detect_spec_version, extract_endpoints, extract_servers


HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


def extract_normalized_api_spec(uploaded_file) -> dict:
    # Streamlit uploader gives file-like object
    raw = uploaded_file.read()

    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")

    swagger = json.loads(raw)

    spec_type, spec_version = detect_spec_version(swagger)

    normalized = {
        "meta": {
            "spec_type": spec_type,
            "spec_version": spec_version,
            "title": swagger.get("info", {}).get("title", ""),
            "description": swagger.get("info", {}).get("description", "")
        },
        "servers": extract_servers(swagger, spec_type),
        "endpoints": extract_endpoints(swagger, spec_type)
    }

    return normalized
