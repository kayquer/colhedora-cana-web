# Converte .glb em glTF com o buffer embutido (data URI), salvo como .json (servível no artifact).
import json, struct, sys, base64
for src in sys.argv[1:]:
    b = open(src, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    off = 20 + n
    bl = struct.unpack('<I', b[off:off + 4])[0]
    binc = b[off + 8: off + 8 + bl]
    j['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binc).decode()
    dst = src[:-4] + '.json'
    open(dst, 'w', encoding='utf-8').write(json.dumps(j, separators=(',', ':')))
    print(dst, len(b), '->', len(open(dst, 'rb').read()))
