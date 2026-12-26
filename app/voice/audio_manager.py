MAX_BYTES=10_000_000
def check(data):
    if not data: raise ValueError("Empty audio")
    if len(data)>MAX_BYTES: raise ValueError("Audio is too large")
    return data
