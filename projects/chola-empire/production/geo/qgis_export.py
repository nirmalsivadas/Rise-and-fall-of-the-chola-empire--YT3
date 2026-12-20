from qgis.core import *
from pathlib import Path
p=QgsProject.instance()
g=Path(p.fileName()).parent
assert p.fileName().endswith('chola-empire/production/geo/Chola_Atlas_D1.qgz')
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor
import json
w=g/'work'
layers={l.name().split(' • ')[-1]:l for l in p.mapLayers().values()}
r=layers['Rivers']
r.setSubsetString('"name" IN (\'Cauvery\',\'Kolidam\',\'Ganges\',\'Ganga\',\'Padma\',\'Godavari\',\'Krishna\',\'Palar\',\'Mahanadi\',\'Pennar\',\'Tungabhadra\',\'Kistna\',\'Brahmaputra\')')
print(set(str(f['name']) for f in r.getFeatures()))
r.renderer().symbol().setColor(QColor('#527779'))
o=layers['Ocean']
o.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'80,110,125,255','outline_style':'no'}))
region=QgsRectangle(59,-12,119,32)
riverlines=[]
for f in r.getFeatures():
 geo=f.geometry().clipped(region)
 if not geo.isEmpty():
  riverlines.append([f['name'],json.loads(geo.asJson(6))])
(w/'hydro.json').write_text(json.dumps(riverlines))
mask=o.clone()
mask.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'0,0,0,255','outline_style':'no'}))
exts={}
for b in p.bookmarkManager().bookmarks():
 k=b.name()[2:5]
 ms=QgsMapSettings()
 ms.setDestinationCrs(p.crs())
 ms.setOutputSize(QSize(3840,2160))
 ms.setExtent(b.extent())
 ms.setBackgroundColor(QColor('white'))
 ms.setFlag(QgsMapSettings.Antialiasing,True)
 e=ms.visibleExtent()
 exts[k]=[e.xMinimum(),e.yMinimum(),e.xMaximum(),e.yMaximum()]
 for layer,tag in [(mask,'land'),(layers['Shaded relief'],'relief')]:
  ms.setLayers([layer])
  j=QgsMapRendererParallelJob(ms)
  j.start()
  j.waitForFinished()
  assert not j.errors()
  assert j.renderedImage().convertToFormat(24).save(str(w/(k+tag+'.png')))
(w/'frames.json').write_text(json.dumps(exts))
print(len(exts),p.write())
