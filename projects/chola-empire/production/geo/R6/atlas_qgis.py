from qgis.core import QgsProject,QgsVectorLayer,QgsGeometry,QgsProperty,QgsSymbolLayer,QgsFillSymbol,QgsLineSymbol,QgsRectangle
from pathlib import Path
import json
p=QgsProject.instance()
folder=Path('C:/Users/Nirmal/Social Media/Universal Video Production Pipeline/projects/chola-empire/production/geo/R6')
dst=folder/'Chola_Atlas_R6.qgz'
assert not dst.exists() and 'chola-empire' in p.fileName()
sea=next(p.mapLayersByName('Natural Earth • Ocean')[0].getFeatures()).geometry()
coast=sea.intersection(QgsGeometry.fromRect(QgsRectangle(63,-9,117,30)))
assert not coast.isEmpty()
zones=QgsVectorLayer((folder/'Polygon.geojson').as_posix(),'regions','ogr')
out=[];known={}
for f in zones.getFeatures():
 s=f.geometry().asWkt();g=known.get(s)
 if g is None:g=f.geometry().difference(coast);known[s]=g
 if not g.isEmpty() and g.area()>.00001:
  assert g.isGeosValid(),f['shot']
  j=dict(type='Feature',properties={field.name():f[field.name()] for field in f.fields()})
  j['geometry']=json.loads(g.asJson(9))
  out.append(j)
print(len(out))
(folder/'Land_R6.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=out)),encoding='utf-8')
from qgis.core import QgsRasterLayer,QgsCoordinateReferenceSystem,QgsReferencedRectangle,QgsMarkerSymbol
q=QgsProject()
q.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'))
q.setTitle('Chola Empire • R6 • Regional reach')
group=q.layerTreeRoot().addGroup('R6 • Geographic studies')
for src,title in [('Signals','Claim and campaign markers'),('LineString','Campaign and trade directions'),('Land_R6','Regional areas clipped to coast')]:
 layer=QgsVectorLayer((folder/(src+'.geojson')).as_posix(),title,'ogr')
 assert layer.isValid()
 if src=='LineString':
  sym=QgsLineSymbol.createSimple({'line_style':'dash','line_width':'0.82'})
  prop=QgsSymbolLayer.PropertyStrokeColor
 elif src=='Signals':
  sym=QgsMarkerSymbol.createSimple({'name':'circle','color':'255,191,45,245','outline_color':'76,44,22,255','size':'3.5'})
 else:
  sym=QgsFillSymbol.createSimple({'outline_color':'94,61,20,180','outline_width':'0.18'})
  sym.setOpacity(.85)
  sym.symbolLayer(0).setDataDefinedProperty(QgsSymbolLayer.PropertyFillStyle,QgsProperty.fromExpression("CASE WHEN striped = 1 THEN 'b_diagonal' WHEN colour = '#ffcc62' THEN 'dense2' ELSE 'solid' END"))
  prop=QgsSymbolLayer.PropertyFillColor
 if src!='Signals':sym.symbolLayer(0).setDataDefinedProperty(prop,QgsProperty.fromField('colour'))
 layer.renderer().setSymbol(sym)
 assert layer.setSubsetString('"shot" = \'CH035\'')
 print(title,layer.featureCount())
 q.addMapLayer(layer,False);group.addLayer(layer)
bg=q.layerTreeRoot().addGroup('R6 • Atlas backgrounds')
for k in ['world','south','tamil','east','bay','duel','isle']:
 raster=QgsRasterLayer((folder.parent/'R5'/(k+'.png')).as_posix(),k+' • Atlas')
 raster.setCrs(q.crs())
 assert raster.isValid()
 q.addMapLayer(raster,False);node=bg.addLayer(raster)
 node.setItemVisibilityChecked(k=='world')
 if k=='world':area=raster.extent()
q.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(area,q.crs()))
assert q.write(dst.as_posix())
check=QgsProject()
assert check.read(dst.as_posix()) and check.count()==10
print(q.fileName(),check.count(),[l.name() for l in check.mapLayers().values() if not l.isValid()])

