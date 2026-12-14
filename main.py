import hashlib
from collections import defaultdict

def cdc_chunks(text, min_size=32, max_size=96, mask=31):
    chunks = []
    start = 0
    h = 0
    for i, ch in enumerate(text):
        h = ((h << 1) + ord(ch)) & 0xffffffff
        size = i - start + 1
        if size >= max_size or (size >= min_size and (h & mask) == 0):
            chunks.append(text[start:i + 1])
            start = i + 1
            h = 0
    if start < len(text):
        chunks.append(text[start:])
    return chunks

class DedupUploader:
    def __init__(self):
        self.seen = set()
        self.uploaded = 0
        self.saved = 0

    def ingest(self, text):
        sent = 0
        for chunk in cdc_chunks(text):
            key = hashlib.sha256(chunk.encode()).hexdigest()
            size = len(chunk.encode())
            if key in self.seen:
                self.saved += size
            else:
                self.seen.add(key)
                sent += size
                self.uploaded += size
        return sent

if __name__ == '__main__':
    base = ('def add(a, b):\n    return a + b\n\n' * 20)
    context1 = '# session 1\n' + base + 'print(add(2, 3))\n'
    context2 = '# session 2\n' + base + 'print(add(10, 20))\n'
    up = DedupUploader()
    first = up.ingest(context1)
    second = up.ingest(context2)
    raw = len(context1.encode()) + len(context2.encode())
    savings = (1 - up.uploaded / raw) * 100 if raw else 0
    print('first upload bytes:', first)
    print('second upload bytes:', second)
    print('total uploaded after dedup:', up.uploaded)
    print('raw bytes without dedup:', raw)
    print(f'saved {savings:.1f}% bandwidth')
