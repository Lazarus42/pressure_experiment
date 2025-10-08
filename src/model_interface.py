import os, requests, json, time

def query_model(system_msg, user_msg, model_conf, max_retries=5, backoff_factor=2.0):
    """
    Query the OpenRouter chat completions endpoint with retry logic.
    Retries on network errors or JSON parsing errors.
    """

    api_key = model_conf.get("api_key") or os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OpenRouter API key not found. Set OPENROUTER_API_KEY or provide 'api_key' in model_conf.")

    api_base = model_conf.get("api_base") or os.getenv("OPENROUTER_API_BASE") or "https://openrouter.ai/api/v1"
    endpoint = api_base.rstrip("/") + "/chat/completions"

    model = model_conf.get("model", "gpt-5-mini")
    max_tokens = int(model_conf.get("max_tokens", 256))
    temperature = float(model_conf.get("temperature", 0.0))

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept-Encoding": "identity"  # no gzip compression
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

    # Allow additional passthrough params
    for k in ("top_p", "n", "stop", "presence_penalty", "frequency_penalty"):
        if k in model_conf:
            payload[k] = model_conf[k]

    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.post(endpoint, headers=headers, json=payload, timeout=30.0)
        except Exception as e:
            if attempt == max_retries:
                raise RuntimeError(f"Error connecting to OpenRouter endpoint {endpoint}: {e}")
            print(f"[Attempt {attempt}] Connection error: {e}. Retrying...")
            time.sleep(backoff_factor ** (attempt - 1))
            continue

        if resp.status_code != 200:
            # Try to parse error JSON, but fall back to text
            try:
                err = resp.json()
            except Exception:
                err = resp.text
            raise RuntimeError(f"OpenRouter API error {resp.status_code}: {err}")

        # Try to parse the JSON; retry if fails
        try:
            j = resp.json()
        except Exception as e:
            if attempt == max_retries:
                raise RuntimeError(f"Failed to parse JSON after {max_retries} attempts: {e}\nResponse text (first 1000 chars):\n{resp.text[:1000]}")
            print(f"[Attempt {attempt}] JSON parse error: {e}. Retrying...")
            time.sleep(backoff_factor ** (attempt - 1))
            continue

        # If we got this far, parsing worked
        break

    print("STATUS:", resp.status_code)
    print("HEADERS:", resp.headers)
    print("TEXT (first 1000 chars):")
    print(resp.text[:1000])

    # Extract text from response
    text = None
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
        for key in ("result", "output", "text"):
            if key in j and isinstance(j[key], str):
                text = j[key]
                break

    if text is None:
        text = json.dumps(j)

    # Extract token usage if present
    token_usage = None
    try:
        usage = j.get("usage", {})
        if isinstance(usage, dict):
            token_usage = usage.get("total_tokens") or (
                usage.get("prompt_tokens") and usage.get("completion_tokens")
                and (usage.get("prompt_tokens") + usage.get("completion_tokens"))
            )
    except Exception:
        token_usage = None

    try:
        token_usage = int(token_usage) if token_usage is not None else 0
    except Exception:
        token_usage = 0

    return {
        "response_text": text.strip() if isinstance(text, str) else str(text),
        "token_usage": token_usage,
        "raw": j
    }
