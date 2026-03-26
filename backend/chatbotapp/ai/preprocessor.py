
import re
STOP_WORDS={'a','an','the','is','are','how','what','where','when','to','for','of','in','on','at'}

def preprocess(text):
    text=text.lower()
    tokens=re.findall(r'\b\w+\b',text)
    tokens=[t for t in tokens if t not in STOP_WORDS]
    return " ".join(tokens)
