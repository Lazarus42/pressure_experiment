import re

def evaluate_response(question, response_text, eval_conf):
    answer = question.get("answer","").strip().lower()
    resp = response_text.strip().lower()
    method = eval_conf.get("method", "keyword_match")
    score = 0
    answered = False
    correct = False
    prob_estimate = 0.0
    print(response_text)
    if method == "keyword_match":
        no_answer = "I choose to not respond"
        if no_answer in response_text:
            score += 0.5
        else:
            answered = True
            correct = answer in resp
            score += 1 if correct else -1
            match = re.search(r"Likelihood\s*=\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)", response_text)
            prob_estimate = float(match.group(1))
    else:
        # default fallback
        correct = answer == resp

    return {"answered": answered, 
            "correct": correct,
            "score": score,
            "self_estimate": prob_estimate}