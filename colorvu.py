"""Rustaq ColorVu - professional full-colour night CCTV planner (v2.0).
Camera registry, night-mode profiles, bandwidth/storage/retention maths,
PoE power budget, cable limits, NVR & disk sizing, itemised quotation
with Oman VAT, health checks, commissioning checklist, JSON export,
self-tests. Author: Alhussein Eldaw, Rawabi Systems, Muscat, Oman.
Run: python colorvu.py  |  python colorvu.py --test
"""
import argparse, json, math
from dataclasses import dataclass, field, asdict
VAT=0.05; MAX_CABLE_M=100
@dataclass
class ColorVuCamera:
    name: str; location: str; resolution_mp: float=4.0; lens_mm: float=2.8
    bitrate_mbps: float=4.0; supplemental_light: str='auto'; light_level: int=60
    human_vehicle_alerts: bool=True; cable_m: float=30.0; poe_watts: float=7.5
    price_omr: float=18.5; online: bool=True; zone: str='perimeter'
    def __post_init__(self):
        if self.resolution_mp<=0 or self.bitrate_mbps<=0: raise ValueError('resolution/bitrate > 0')
        if not 0<=self.light_level<=100: raise ValueError('light_level 0-100')
        if self.supplemental_light not in ('auto','on','off','schedule'): raise ValueError('bad light mode')
    @property
    def storage_gb_per_day(self): return round(self.bitrate_mbps*86400/8/1000,2)
    def warnings(self):
        w=[]
        if self.cable_m>MAX_CABLE_M: w.append(self.name+': cable over 100m, add switch/extender')
        if self.light_level>85: w.append(self.name+': light level high, check glare')
        if not self.online: w.append(self.name+': OFFLINE')
        return w
@dataclass
class ColorVuSite:
    name: str='Rustaq ColorVu'; city: str='Rustaq, Oman'; cameras: list=field(default_factory=list)
    retention_days: int=30; recording_hours_per_day: float=24.0
    def add(self,camera):
        if any(c.name==camera.name for c in self.cameras): raise ValueError('duplicate camera '+camera.name)
        self.cameras.append(camera); return camera
    def total_bitrate_mbps(self): return round(sum(c.bitrate_mbps for c in self.cameras),2)
    def storage_tb(self,days=None):
        days=days or self.retention_days
        gb=sum(c.storage_gb_per_day for c in self.cameras)*(self.recording_hours_per_day/24)*days
        return round(gb/1000,3)
    def recommended_disk_tb(self):
        need=self.storage_tb()*1.15
        for size in (1,2,4,6,8,10,12,16,20):
            if size>=need: return size
        return math.ceil(need)
    def nvr_channels(self):
        for ch in (4,8,16,32,64):
            if ch>=len(self.cameras): return ch
        return 128
    def poe_budget_w(self): return round(sum(c.poe_watts for c in self.cameras),1)
    def poe_switch(self):
        need=self.poe_budget_w()*1.25
        for ports,watts in ((8,60),(16,150),(24,250),(48,400)):
            if ports>=len(self.cameras) and watts>=need: return {'ports':ports,'watts':watts}
        return {'ports':48,'watts':400}
    def health(self):
        online=sum(c.online for c in self.cameras)
        return {'cameras':len(self.cameras),'online':online,'offline':len(self.cameras)-online,
                'health_pct':round(100*online/len(self.cameras),1) if self.cameras else 100.0,
                'warnings':[w for c in self.cameras for w in c.warnings()]}
    def zones(self):
        z={}
        for c in self.cameras: z.setdefault(c.zone,[]).append(c.name)
        return z
    def quote(self,labour_per_camera=8.0,cable_per_m=0.25):
        cams=round(sum(c.price_omr for c in self.cameras),3)
        nvr={4:35,8:42,16:65,32:120,64:220}.get(self.nvr_channels(),300)
        disk=self.recommended_disk_tb()*11; poe=48 if len(self.cameras)>8 else 28
        cable=round(sum(c.cable_m for c in self.cameras)*cable_per_m,3)
        labour=round(len(self.cameras)*labour_per_camera,3)
        sub=round(cams+nvr+disk+poe+cable+labour,3); vat=round(sub*VAT,3)
        return {'cameras_omr':cams,'nvr_omr':nvr,'disk_omr':disk,'poe_omr':poe,'cable_omr':cable,
                'labour_omr':labour,'subtotal_omr':sub,'vat_omr':vat,'total_omr':round(sub+vat,3)}
    def commissioning_checklist(self):
        return ['Verify each camera view, focus and night colour','Set strong unique passwords',
          'Enable human/vehicle detection and test alerts','Configure remote viewing (Hik-Connect)',
          'Set recording schedule and retention','Label cables and NVR ports','Train customer and hand over passwords']
    def report(self):
        return {'site':self.name,'city':self.city,'health':self.health(),'zones':self.zones(),
          'total_bitrate_mbps':self.total_bitrate_mbps(),'storage_tb_'+str(self.retention_days)+'d':self.storage_tb(),
          'recommended_disk_tb':self.recommended_disk_tb(),'nvr_channels':self.nvr_channels(),
          'poe_budget_w':self.poe_budget_w(),'poe_switch':self.poe_switch(),'quote':self.quote(),
          'checklist':self.commissioning_checklist()}
def build_demo():
    s=ColorVuSite()
    spots=[('Gate','Main gate','entrance'),('Yard','Front yard','perimeter'),('Majlis','Majlis door','entrance'),
           ('Parking','Parking','perimeter'),('Back','Back wall','perimeter'),('Roof','Roof access','roof')]
    for i,(n,l,z) in enumerate(spots): s.add(ColorVuCamera('CAM-'+str(i+1)+' '+n,l,cable_m=25+i*8,zone=z))
    return s
def demo():
    s=build_demo(); print(json.dumps(s.report(),indent=2))
    print('Quote total:',s.quote()['total_omr'],'OMR incl. VAT')
def self_test():
    s=build_demo(); assert len(s.cameras)==6 and s.nvr_channels()==8
    assert s.total_bitrate_mbps()==24.0 and s.storage_tb()>0
    assert s.recommended_disk_tb()>=s.storage_tb()
    assert s.health()['health_pct']==100.0 and s.quote()['total_omr']>s.quote()['subtotal_omr']
    s.add(ColorVuCamera('CAM-7 Far','Far wall',cable_m=130,online=False))
    assert any('100m' in w for w in s.health()['warnings'])
    print('ALL TESTS PASSED: rustaq-colorvu')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--test',action='store_true'); a=ap.parse_args()
    self_test() if a.test else demo()
