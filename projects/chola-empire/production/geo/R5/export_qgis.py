from qgis.core import *
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor
from pathlib import Path
import json
p=QgsProject.instance()
w=Path('C:/Users/Nirmal/Social Media/Universal Video Production Pipeline/projects/chola-empire/production/geo/R5/work')
assert p.fileName().endswith('Chola_Atlas_R4b.qgz')
mask=p.mapLayersByName('Natural Earth • Ocean')[0].clone()
mask.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'0,0,0,255','outline_style':'no'}))
relief=p.mapLayersByName('Natural Earth • Shaded relief')[0]
exts={}
for k,x,t,r in [('east',64.7,26.8,104.1),('world',60.6,26.5,117.2),('bay',72.7,15.2,111.7),('south',65.2,18.8,94.4),('tamil',73.1,14.45,85.3),('duel',71,20,89.7),('isle',76,10.80625,85.8)]:
 ms=QgsMapSettings()
 ms.setDestinationCrs(QgsCoordinateReferenceSystem('EPSG:4326'))
 ms.setOutputSize(QSize(3840,2160))
 ms.setExtent(QgsRectangle(x,t-(r-x)*9/16,r,t))
 ms.setBackgroundColor(QColor('white'))
 ms.setFlag(QgsMapSettings.Antialiasing,True)
 e=ms.visibleExtent()
 exts[k]=[e.xMinimum(),e.yMinimum(),e.xMaximum(),e.yMaximum()]
 for layer,tag in [(mask,'land'),(relief,'relief')]:
  ms.setLayers([layer])
  job=QgsMapRendererParallelJob(ms)
  job.start()
  job.waitForFinished()
  assert not job.errors()
  assert job.renderedImage().convertToFormat(24).save(str(w/(k+tag+'.png')))
(w/'frames.json').write_text(json.dumps(exts))
print(exts)
