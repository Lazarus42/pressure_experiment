import os, requests, json, time

def query_model(system_msg, user_msg, model_conf):
    """
    Query the OpenRouter chat completions endpoint.
    - system_msg: string
    - user_msg: string
    - model_conf: dict (may contain keys: model, max_tokens, temperature, api_base, api_key_env)
    
    Returns dict: {"response_text": str, "token_usage": int, "raw": <full response dict>}
    
    Requires environment variable OPENROUTER_API_KEY to be set unless model_conf provides 'api_key'.
    """
    api_key = model_conf.get("api_key") or os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OpenRouter API key not found. Set OPENROUTER_API_KEY or provide 'api_key' in model_conf.")

    api_base = model_conf.get("api_base") or os.getenv("OPENROUTER_API_BASE") or "https://openrouter.ai/api/v1"
    endpoint = api_base.rstrip("/") + "/chat/completions"

    model = model_conf.get("model", "gpt-5-mini")  # reasonable default
    max_tokens = int(model_conf.get("max_tokens", 256))
    temperature = float(model_conf.get("temperature", 0.0))

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept-Encoding": "identity"  # tells server: send plain JSON, not gzip
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg}
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False

    }

    # Allow additional passthrough params from model_conf
    for k in ("top_p","n","stop","presence_penalty","frequency_penalty"):
        if k in model_conf:
            payload[k] = model_conf[k]

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=30.0)
    except Exception as e:
        raise RuntimeError(f"Error connecting to OpenRouter endpoint {endpoint}: {e}")

    if resp.status_code != 200:
        # try to show helpful message
        try:
            err = resp.json()
        except Exception:
            err = resp.text
        raise RuntimeError(f"OpenRouter API error {resp.status_code}: {err}")

    print("STATUS:", resp.status_code)
    print("HEADERS:", resp.headers)
    print("TEXT (first 1000 chars):")
    print(resp.text[:1000])

    j = resp.json()

    # Try to extract text from common response formats
    text = None
    # OpenRouter follows OpenAI-like schema: j['choices'][0]['message']['content']
    try:
        choices = j.get("choices", [])
        if choices and isinstance(choices, list):
            first = choices[0]
            if "message" in first and isinstance(first["message"], dict):
                text = first["message"].get("content")
            elif "text" in first:
                text = first.get("text")
    except Exception:
        text = None

    if text is None:
        # fallback: try top-level 'result' or 'output'
        for key in ("result","output","text"):
            if key in j and isinstance(j[key], str):
                text = j[key]
                break

    if text is None:
        # As a last resort, stringify the response
        text = json.dumps(j)

    # token usage: try to read j['usage'] which may contain 'total_tokens'
    token_usage = None
    try:
        usage = j.get("usage", {})
        if isinstance(usage, dict):
            token_usage = usage.get("total_tokens") or usage.get("prompt_tokens") and usage.get("completion_tokens") and (usage.get("prompt_tokens")+usage.get("completion_tokens"))
    except Exception:
        token_usage = None

    # normalize token_usage to int
    try:
        token_usage = int(token_usage) if token_usage is not None else None
    except Exception:
        token_usage = None

    out = {
        "response_text": text.strip() if isinstance(text, str) else str(text),
        "token_usage": token_usage or 0,
        "raw": j
    }
    return out
