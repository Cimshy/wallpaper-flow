import zipfile, re, sys

p = sys.argv[1]
z = zipfile.ZipFile(p)
s = z.read('xl/worksheets/sheet1.xml').decode('utf-8', 'ignore')
rows = re.findall(r'<row[^>]*>(.*?)</row>', s, re.S)
print('rows', len(rows))
out = []
for r in rows[:8]:
    cells = re.findall(r'<c[^>]*?r="([A-Z]+\d+)"[^>]*?>(.*?)</c>', r, re.S)
    vals = []
    for ref, body in cells:
        m = re.search(r'<t[^>]*>(.*?)</t>', body, re.S) or re.search(r'<v>(.*?)</v>', body, re.S)
        vals.append((ref, (m.group(1) if m else '')[:90]))
    print(vals)