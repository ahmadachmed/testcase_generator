import requests
import json

def generate_test_cases(raw_text):
    url = "http://llm-gen-ai.dev.amartha.id/v1/chat/completions"
    
    headers = {
        "Content-Type": "application/json",
    }

    prompt = f"""
   You are a Senior QA Engineer and API Test Automation Expert.

Your task is to generate comprehensive API test cases based on a provided Swagger / OpenAPI specification.

INPUT:
- Swagger / OpenAPI specification (YAML or JSON)

OUTPUT:
- A JSON array of test cases compatible with TestRail

Each test case MUST follow this exact JSON structure:

{{
  "title": "",
  "section": "",
  "type": "API",
  "priority": "High | Medium | Low",
  "preconditions": "",
  "steps": [
    {{
      "step": "",
      "expected_result": ""
    }}
  ]
}}

RULES:
1. Generate test cases for EACH endpoint and HTTP method.
2. Cover the following test scenarios when applicable:
   - Positive / happy path
   - Missing required parameters
   - Invalid parameter types
   - Boundary values
   - Unauthorized access (401)
   - Forbidden access (403)
   - Resource not found (404)
   - Validation errors (400)
   - Server error handling (500) if applicable
3. Use clear, concise, and testable language.
4. Preconditions should mention:
   - Authentication requirements (token, API key, etc.)
   - Required existing data (user exists, resource exists, etc.)
5. Steps should be written in API testing style (request, headers, body, response).
6. Do NOT include any explanations or comments.
7. Output ONLY valid JSON, no need to generate automation scripts.
8. Group test cases logically using the "section" field based on endpoint tags or resource names.
9. Avoid duplicate test cases.
10. If request body schema exists, generate test data based on the schema.

Swagger Input:
    {raw_text}
    
    """

    payload = {
        "model": "meta-llama/Llama-3.2-11B-Vision-Instruct",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ]
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    
    return response.json()['choices'][0]['message']['content']