from typing import Any, Dict, List


def detect_spec_version(spec: dict) -> tuple[str, str]:
    """
    Returns (spec_type, spec_version)
    """
    if not isinstance(spec, dict):
        raise ValueError("Swagger spec must be a dict")

    # Swagger 2.0
    if "swagger" in spec:
        return "swagger", spec.get("swagger")

    # OpenAPI 3.x
    if "openapi" in spec:
        return "openapi", spec.get("openapi")

    raise ValueError("Unsupported Swagger/OpenAPI version")

def extract_auth(swagger: Dict[str, Any], version: str) -> Dict[str, Any]:
    auth = {
        "required": False,
        "type": "None",
        "location": "none",
        "name": "",
        "scopes": []
    }

    if version == "2.0":
        sec_defs = swagger.get("securityDefinitions", {})
        if sec_defs:
            name, scheme = next(iter(sec_defs.items()))
            auth["required"] = True
            auth["type"] = scheme.get("type", "None").capitalize()
            auth["location"] = scheme.get("in", "header")
            auth["name"] = scheme.get("name", "")
    else:
        schemes = swagger.get("components", {}).get("securitySchemes", {})
        if schemes:
            name, scheme = next(iter(schemes.items()))
            auth["required"] = True
            auth["type"] = scheme.get("type", "None").capitalize()
            auth["location"] = scheme.get("in", "header")
            auth["name"] = scheme.get("name", "")
            auth["scopes"] = list(
                scheme.get("flows", {})
                .get("authorizationCode", {})
                .get("scopes", {})
                .keys()
            )

    return auth

def extract_servers(swagger: dict, spec_type: str):
    servers = []

    if spec_type == "swagger":
        schemes = swagger.get("schemes", ["https"])
        host = swagger.get("host", "")
        base_path = swagger.get("basePath", "")

        for scheme in schemes:
            servers.append({
                "url": f"{scheme}://{host}{base_path}",
                "description": "default"
            })

    else:  # openapi
        for s in swagger.get("servers", []):
            servers.append({
                "url": s.get("url"),
                "description": s.get("description", "")
            })

    return servers


def extract_endpoints(swagger: dict, spec_type: str):
    endpoints = []

    paths = swagger.get("paths", {})

    for path, methods in paths.items():
        for method, detail in methods.items():
            if method.upper() not in ["GET", "POST", "PUT", "PATCH", "DELETE"]:
                continue

            endpoints.append({
                "path": path,
                "method": method.upper(),
                "summary": detail.get("summary", ""),
                "description": detail.get("description", ""),
                "auth": extract_auth(detail, swagger),
                "parameters": extract_parameters(detail),
                "requestBody": extract_request_body(detail, spec_type),
                "responses": extract_responses(detail)
            })

    return endpoints


def extract_parameters(detail: dict):
    params = []

    for p in detail.get("parameters", []):
        params.append({
            "name": p.get("name"),
            "in": p.get("in"),
            "required": p.get("required", False),
            "type": p.get("type", "object")
        })

    return params

def extract_request_body(detail: dict, spec_type: str):
    if spec_type == "swagger":
        body = next((p for p in detail.get("parameters", []) if p.get("in") == "body"), None)
        if not body:
            return {"required": False}

        return {
            "required": body.get("required", False),
            "contentType": "application/json",
            "schema": body.get("schema", {})
        }

    return {"required": False}


def extract_schema_fields(schema: Dict[str, Any]) -> List[Dict[str, Any]]:
    properties = schema.get("properties", {})
    required_fields = set(schema.get("required", []))

    fields = []

    for name, prop in properties.items():
        fields.append({
            "name": name,
            "type": prop.get("type", "string"),
            "required": name in required_fields,
            "nullable": prop.get("nullable", False),
            "enum": prop.get("enum", []),
            "example": prop.get("example", "")
        })

    return fields

def extract_responses(detail: dict):
    responses = []

    for status, resp in detail.get("responses", {}).items():
        responses.append({
            "status": int(status) if status.isdigit() else status,
            "description": resp.get("description", ""),
            "schema": resp.get("schema", {})
        })

    return responses

