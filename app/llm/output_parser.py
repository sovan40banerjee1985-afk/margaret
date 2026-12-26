from app.core.exceptions import LLMError
def signals(out,allowed):
    if not isinstance(out,dict) or not isinstance(out.get("signals"),list): raise LLMError("bad signals")
    return {x for x in out["signals"] if isinstance(x,str)}&set(allowed)
