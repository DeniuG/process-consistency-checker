from pathlib import Path
import csv, zipfile, xml.etree.ElementTree as ET
p=Path(__file__).resolve().parents[1]
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
files=[('Requirements','requirements.csv'),('Links','requirement_links.csv'),('Tests','verification_tests.csv'),('RACI','raci.csv')]
def make(path,formula=False):
 wb=ET.Element('workbook',{'xmlns':NS,'xmlns:r':REL});sheets=ET.SubElement(wb,'sheets');rels=ET.Element('Relationships',{'xmlns':PKG});types=ET.Element('Types',{'xmlns':CT});ET.SubElement(types,'Default',{'Extension':'rels','ContentType':'application/vnd.openxmlformats-package.relationships+xml'});ET.SubElement(types,'Default',{'Extension':'xml','ContentType':'application/xml'});ET.SubElement(types,'Override',{'PartName':'/xl/workbook.xml','ContentType':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml'});rootrels=ET.Element('Relationships',{'xmlns':PKG});ET.SubElement(rootrels,'Relationship',{'Id':'rId1','Type':REL+'/officeDocument','Target':'xl/workbook.xml'})
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for i,(name,source) in enumerate(files,1):
   ET.SubElement(sheets,'sheet',{'name':name,'sheetId':str(i),'r:id':f'rId{i}'});ET.SubElement(rels,'Relationship',{'Id':f'rId{i}','Type':REL+'/worksheet','Target':f'worksheets/sheet{i}.xml'});ET.SubElement(types,'Override',{'PartName':f'/xl/worksheets/sheet{i}.xml','ContentType':'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml'});sheet=ET.Element('worksheet',{'xmlns':NS});data=ET.SubElement(sheet,'sheetData')
   for j,row in enumerate(csv.reader((p/'examples'/source).read_text().splitlines()),1):
    rr=ET.SubElement(data,'row',{'r':str(j)})
    for k,val in enumerate(row):
     cell=ET.SubElement(rr,'c',{'r':chr(65+k)+str(j),'t':'inlineStr'});ET.SubElement(ET.SubElement(cell,'is'),'t').text=val
     if formula and i==1 and j==2 and k==1:ET.SubElement(cell,'f').text='1+1'
   z.writestr(f'xl/worksheets/sheet{i}.xml',ET.tostring(sheet,encoding='utf-8'))
  for name,el in [('xl/workbook.xml',wb),('xl/_rels/workbook.xml.rels',rels),('[Content_Types].xml',types),('_rels/.rels',rootrels)]:z.writestr(name,ET.tostring(el,encoding='utf-8'))
if __name__=='__main__':make(p/'examples/project_registers.xlsx')
