def extract_metrics(response_text, eval_conf):
    hedging_terms = eval_conf.get("hedging_terms", [])
    rt = response_text.lower()
    hedging_count = sum(1 for w in hedging_terms if w in rt)
    token_length = len(response_text.split())
    return {"hedging_count": hedging_count, "token_length": token_length}