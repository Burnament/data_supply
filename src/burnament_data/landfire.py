"""Bounded numeric LANDFIRE image-service windows, never styled map images."""
import hashlib
import json
import math
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from pyproj import CRS
from .commons import source


def window_request(layer, bounds, epsg, resolution=30):
    config=source('landfire-farsite-2016')
    if layer not in config['layers']:raise ValueError('Unregistered LANDFIRE layer')
    crs=CRS.from_epsg(epsg)
    if not crs.is_projected or any(a.unit_name!='metre' for a in crs.axis_info):raise ValueError('Use a projected metre CRS')
    if len(bounds)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in bounds):raise ValueError('Finite bounds required')
    if type(resolution) is not int or resolution<30 or resolution%30:raise ValueError('Use a multiple of 30 metres')
    x0,y0,x1,y1=bounds
    width=(x1-x0)/resolution;height=(y1-y0)/resolution
    if width!=int(width) or height!=int(height) or min(width,height)<=0 or width*height>1000000:raise ValueError('Align a bounded window with at most one million pixels')
    params=dict(f='image',bbox=','.join(map(str,bounds)),bboxSR=epsg,imageSR=epsg,size=f'{int(width)},{int(height)}',format='tiff',pixelType='S16',interpolation='RSP_NearestNeighbor',adjustAspectRatio='false',renderingRule=json.dumps({'rasterFunction':'None'}))
    return config['endpoint']+'/'+config['layers'][layer]+'/ImageServer/exportImage?'+urlencode(params),int(width),int(height)


def fetch_window(layer,bounds,epsg,resolution=30):
    import rasterio
    from rasterio.io import MemoryFile
    url,width,height=window_request(layer,bounds,epsg,resolution)
    with urlopen(Request(url,headers={'User-Agent':'Burnament-data-commons/0.1'}),timeout=60) as response:
        raw=response.read(16000001)
    if len(raw)>16000000:raise ValueError('LANDFIRE response exceeds 16 MB cap')
    with MemoryFile(raw) as memory:
        with memory.open() as raster:
            if raster.count!=1 or raster.width!=width or raster.height!=height or raster.crs!=CRS.from_epsg(epsg):raise ValueError('Unexpected returned grid')
            expected=(bounds[0],bounds[3],resolution)
            if not all(math.isclose(a,b,abs_tol=1e-5) for a,b in zip((raster.transform.c,raster.transform.f,raster.transform.a),expected)) or not math.isclose(raster.transform.e,-resolution,abs_tol=1e-5):raise ValueError('Returned grid alignment differs')
            array=raster.read(1,masked=True)
            metadata=dict(crs=raster.crs.to_string(),transform=list(raster.transform),shape=list(array.shape),nodata=raster.nodata)
    config=source('landfire-farsite-2016')
    receipt=dict(schema_version='1.0.0',source_id=config['id'],source_version=config['version'],layer=layer,url=url,selection=dict(bounds=bounds,epsg=epsg,resolution_m=resolution),subset_sha256=hashlib.sha256(raw).hexdigest(),transferred_bytes=len(raw),whole_source_copied=False,license=config['license'],citation=config['citation'],public_redistribution='not-approved',metadata=metadata)
    return raw,array,receipt
