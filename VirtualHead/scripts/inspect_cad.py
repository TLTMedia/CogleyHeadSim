import zipfile
import xml.etree.ElementTree as ET

z = zipfile.ZipFile('Printing and Assembly/BambuPrintfile.3mf')
for name in z.namelist():
    if name.endswith('.model') or name.endswith('.xml') or name.endswith('.json') or name.endswith('.config'):
        data = z.read(name)
        if b'name=' in data:
            try:
                root = ET.fromstring(data)
                for elem in root.iter():
                    if 'name' in elem.attrib:
                        print(f"{name} -> {elem.attrib.get('id')}: {elem.attrib.get('name')}")
            except Exception as e:
                pass
