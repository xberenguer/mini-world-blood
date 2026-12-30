"""Decode only validated 24-bit RGB source windows. Pillow or OS libpng 1.6."""
import ctypes as c
from ctypes.util import find_library
import struct

class ImageHeader(c.Structure):
    _fields_ = [('opaque', c.c_void_p)] + [(k, c.c_uint32) for k in
                ('version','width','height','format','flags','colormap_entries','warning_or_error')] + [('message', c.c_char*64)]

def decode(path, width=2000, height=2000):
    with path.open('rb') as f:
        if f.read(16) != b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR' or f.read(13)!=struct.pack('>IIBBBBB',width,height,8,2,0,0,0):
            raise ValueError('Expected non-interlaced 8-bit RGB PNG on registered grid')
    try:
        from PIL import Image
    except ImportError:
        return libpng(path,width,height)
    with Image.open(path) as image:
        if image.mode!='RGB' or image.size!=(width,height):
            raise ValueError('Unexpected aerial format')
        return image.tobytes()

def libpng(path,width,height):
    lib=c.CDLL(find_library('png16') or 'libpng16.so.16')
    header=c.POINTER(ImageHeader)
    start=lib.png_image_begin_read_from_memory
    start.argtypes=[header,c.c_void_p,c.c_size_t]
    finish=lib.png_image_finish_read
    finish.argtypes=[header,c.c_void_p,c.c_void_p,c.c_int32,c.c_void_p]
    free=lib.png_image_free
    free.argtypes=[header]
    free.restype=None
    data=path.read_bytes()
    # USDA marks RGB 253 as transparent. Keep that exact missing sentinel,
    # never composite it on black or use it as a material sample.
    if data[37:41]==b'tRNS':
        if data[33:37]!=b'\0\0\0\x06' or data[41:47]!=b'\0\xfd'*3:
            raise ValueError('Unexpected transparency key')
        data=data[:33]+data[51:]
    img=ImageHeader(version=1)
    try:
        if not start(c.byref(img),data,len(data)) or (img.width,img.height,img.format)!=(width,height,2):
            raise ValueError('Unaudited source format')
        img.format=2
        buf=bytearray(width*height*3)
        if not finish(c.byref(img),None,(c.c_ubyte*len(buf)).from_buffer(buf),0,None):
            raise ValueError('PNG decoding failed')
        return buf
    finally:
        free(c.byref(img))
