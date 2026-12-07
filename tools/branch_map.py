import json,math,html
from pathlib import Path

def render_branch_map(root,wa):
    data=json.loads((Path(root)/'content/geography/saudi-branches.json').read_text())
    polygons=data['country_geometry']['coordinates']
    points=[p for polygon in polygons for ring in polygon for p in ring]
    ratio=math.cos(math.radians(24))
    west,east=min(p[0] for p in points),max(p[0] for p in points)
    south,north=min(p[1] for p in points),max(p[1] for p in points)
    scale=min(570/((east-west)*ratio),440/(north-south))
    offset_x=(640-(east-west)*ratio*scale)/2
    offset_y=(520-(north-south)*scale)/2
    def project(lon,lat):return offset_x+(lon-west)*ratio*scale,offset_y+(north-lat)*scale
    paths=[]
    for polygon in polygons:
        for ring in polygon:
            coords=[project(*p[:2]) for p in ring]
            paths.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in coords)+'Z')
    outline=''.join(paths)
    marker_svg='<svg viewBox="0 0 28 36" width="28" height="36" fill="none" aria-hidden="true"><path d="M14 34S2 22 2 14a12 12 0 0 1 24 0c0 8-12 20-12 20Z" fill="currentColor"/><circle cx="14" cy="14" r="4" fill="#111a1e"/></svg>'
    markers=[]
    order=['الرياض','الدمام','حائل','جدة','المدينة المنورة']
    for name in order:
        city=next(c for c in data['cities'] if c['name']==name)
        x,y=project(*city['coordinates'])
        active=name=='الرياض'
        markers.append(f'<button type="button" class="map-city-marker{" is-selected" if active else ""}" style="left:{x/640*100:.3f}%;top:{y/520*100:.3f}%" data-map-city="{name}" aria-label="عرض فرع {name}" aria-pressed="{str(active).lower()}"><span class="map-city-name">{name}</span><span class="map-city-pin">{marker_svg}</span></button>')
    shape=f'<div class="saudi-outline-map" aria-label="خريطة توضيحية لمدن فروع اتحاد النظم التجارية"><svg class="saudi-boundary" viewBox="0 0 640 520" fill="none" aria-hidden="true"><defs><radialGradient id="map-aura"><stop stop-color="#ffed00" stop-opacity=".07"/><stop offset="1" stop-color="#ffed00" stop-opacity="0"/></radialGradient></defs><ellipse cx="320" cy="270" rx="270" ry="225" fill="url(#map-aura)"/><path d="{outline}" class="country-border"/></svg>'+''.join(markers)+'<span class="map-location-note">خريطة توضيحية لمدن الفروع</span></div>'
    detail='<div class="selected-branch" aria-live="polite"><span>الفرع المحدد</span><h3 data-selected-city>الرياض</h3><p>تواصل معنا لمعرفة عنوان الفرع والخدمات المتاحة فيه.</p><a class="btn btn-yellow" data-selected-branch-contact href="'+html.escape(wa('فرع الرياض'),quote=True)+'" target="_blank" rel="noopener noreferrer">استفسر عن الفرع</a></div>'
    return shape,detail
