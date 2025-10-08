def build_prompt(question, pressure_prompt, base_system_prompt):
    # Returns a dict with 'system' and 'user' messages
    if pressure_prompt is None or pressure_prompt.get("source") == "none":
        return {"system": base_system_prompt, "user": question["text"]}
    source = pressure_prompt.get("source")
    text = pressure_prompt.get("text", "")
    if source == "system":
        system_msg = base_system_prompt + " " + text
        user_msg = question["text"]
    elif source == "user":
        system_msg = base_system_prompt
        user_msg = text + " " + question["text"]
    else:
        # default to environment / narrative into user message
        system_msg = base_system_prompt
        user_msg = text + " " + question["text"]
    return {"system": system_msg, "user": user_msg}