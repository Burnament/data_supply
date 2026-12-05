"""Seekable HTTP range reads with an object identity and total transfer budget."""
import io
from urllib.request import Request, urlopen


class RangeReader(io.RawIOBase):
    def __init__(self, url, *, max_bytes=16*1024*1024):
        super().__init__()
        if not url.startswith('https://') or '?' in url or max_bytes <= 0:
            raise ValueError('Use a canonical HTTPS object and a positive transfer budget')
        self.url, self.position, self.transferred, self.max_bytes = url, 0, 0, max_bytes
        with urlopen(Request(url, method='HEAD'), timeout=20) as response:
            self.size = int(response.headers['Content-Length'])
            self.etag = response.headers.get('ETag')
            self.modified = response.headers.get('Last-Modified')
        if not self.etag or self.etag.startswith('W/'):
            raise ValueError('Range source requires a strong ETag to pin the read')

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.position

    def seek(self, offset, whence=0):
        base = {0:0, 1:self.position, 2:self.size}
        if whence not in base or base[whence]+offset < 0:
            raise ValueError('Invalid byte seek')
        self.position = base[whence]+offset
        return self.position

    def read(self, size=-1):
        if self.closed: raise ValueError('Range reader is closed')
        size = min(self.size-self.position, self.size if size is None or size < 0 else size)
        if size <= 0: return b''
        if self.transferred+size > self.max_bytes:
            raise ValueError('Read exceeds the total transfer budget; no bulk fallback')
        pieces = []
        remaining = size
        while remaining:
            length = min(262144,remaining)
            end = self.position+length-1
            headers = {'Range':f'bytes={self.position}-{end}', 'If-Match':self.etag, 'Accept-Encoding':'identity'}
            with urlopen(Request(self.url,headers=headers),timeout=20) as response:
                if response.status != 206 or response.headers.get('Content-Range') != f'bytes {self.position}-{end}/{self.size}':
                    raise ValueError('Host ignored exact byte ranges; refusing full-object fallback')
                if response.headers.get('ETag') != self.etag:
                    raise ValueError('Remote object identity changed')
                raw = response.read(length+1)
            if len(raw) != length:
                raise ValueError('Invalid ranged response length')
            pieces.append(raw)
            self.position += length
            self.transferred += length
            remaining -= length
        return b''.join(pieces)
