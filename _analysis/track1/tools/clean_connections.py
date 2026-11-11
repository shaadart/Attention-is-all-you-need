# removes port connections that point at routes not present in the session
import xml.etree.ElementTree as ET,sys
f=sys.argv[1];t=ET.parse(f);r=t.getroot()
names={x.get('name') for x in r.find('Routes')};n=0
for port in r.iter('Port'):
    for c in list(port.findall('Connection')):
        o=c.get('other','')
        if '/' in o and ':' not in o.split('/')[0] and o.rsplit('/',1)[0] not in names: port.remove(c);n+=1
t.write(f,encoding='UTF-8',xml_declaration=True);print('removed',n)
