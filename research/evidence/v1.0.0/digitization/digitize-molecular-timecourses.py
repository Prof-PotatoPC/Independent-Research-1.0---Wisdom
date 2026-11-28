#!/usr/bin/env python3
"""Rebuild the molecular tables from transcribed plot coordinates and source assets."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
from urllib.request import Request, urlopen

import fitz
import numpy as np
from PIL import Image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--assets-dir', type=Path, default=Path('molecular-assets'))
parser.add_argument('--output-dir', type=Path, default=Path('.'))
args = parser.parse_args()
WORK = args.assets_dir
OUT = args.output_dir
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

CAMP_ARTICLE = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3299535/#F4'
ADHI_ARTICLE = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4800024/#F2'
ADHI_SI = 'https://doi.org/10.1021/ja212170b.s001'
CAL = {
    # x0 and x1 are coordinates at first and last labeled x ticks. y0 and y1
    # are coordinates of displayed lower and upper calibration ticks.
    'camp_4a': ('camp-f4.jpg', 52.7, 382.3, 0, 600, 241.1, 3.2, 0, 1, 'linear'),
    'camp_4b': ('camp-f4.jpg', 52.7, 381.5, 0, 100, 532.8, 285.8, 0, 1, 'linear'),
    'camp_4c': ('camp-f4.jpg', 52.7, 381.5, 0, 100, 805.5, 558.5, .01, 1, 'log10'),
    'adhi_2b': ('adhikari-f2.jpg', 617.4, 1045.6, 0, 1200, 342.4, 21.7, 0, 1.2, 'linear'),
    'adhi_s1': ('adhikari-s1.png', 78.4, 491.1, 0, 1200, 298.5, 44.0, 0, 1, 'linear'),
    'adhi_s7': ('adhikari-s7.png', 68.5, 475.2, 0, 12, 338.7, 29.6, 0, 1.4, 'linear'),
    'adhi_s10': ('adhikari-s10.png', 68.8, 382.2, 0, 600, 306.8, 26.4, .00001, 1, 'log10'),
}
CAMP_IMAGE = 'https://cdn.ncbi.nlm.nih.gov/pmc/blobs/20da/3299535/1fb2ef499c51/nihms-276245-f0004.jpg'
ADHI_IMAGE = 'https://cdn.ncbi.nlm.nih.gov/pmc/blobs/a5ba/4800024/3976e762fbc3/nihms398339f2.jpg'
ADHI_SI_PDF = 'https://ndownloader.figshare.com/files/4139014'
ARTIFACT = {k: (CAMP_IMAGE if k.startswith('camp') else ADHI_IMAGE if k == 'adhi_2b' else ADHI_SI_PDF) for k in CAL}
ASSETS = {
    'camp-f4.jpg': (CAMP_IMAGE, 'cfd51c5c67e3b3fce8646006e3bc71a9b6576853bcf966f09addf7384fc4a371'),
    'adhikari-f2.jpg': (ADHI_IMAGE, 'f45560a93f642109d02ca5939557b15144275c632692bd437e703f26d2c0007e'),
    'adhikari-si.pdf': (ADHI_SI_PDF, '18d8973b1196688d534cfb86282573caa61b8079d23b325acc5d9a98a778cebf'),
}
for name, (url, expected_hash) in ASSETS.items():
    path = WORK / name
    if not path.exists():
        with urlopen(Request(url, headers={'User-Agent': 'Molecular public data extraction'}), timeout=30) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != expected_hash:
            raise ValueError(f'Unexpected source content from {url}')
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError(f'Source content changed: {path}')

with fitz.open(WORK / 'adhikari-si.pdf') as pdf:
    for page_idx, raster_idx, asset in (
        (5, 0, 'adhikari-s1.png'), (11, 0, 'adhikari-s7.png'), (13, 1, 'adhikari-s10.png')
    ):
        xref = pdf[page_idx].get_images()[raster_idx][0]
        (WORK / asset).write_bytes(pdf.extract_image(xref)['image'])

IM = {asset: np.asarray(Image.open(WORK / asset).convert('RGB'), dtype=float) for asset, *_ in CAL.values()}

def x_at(panel, t):
    _, x0, x1, lo, hi, *_ = CAL[panel]
    return x0 + (t-lo)*(x1-x0)/(hi-lo)

def t_at(panel, x):
    _, x0, x1, lo, hi, *_ = CAL[panel]
    return lo + (x-x0)*(hi-lo)/(x1-x0)

def fraction_at(panel, y):
    _, _, _, _, _, y0, y1, lo, hi, scale = CAL[panel]
    prop = (y-y0)/(y1-y0)
    if scale == 'log10':
        return 10**(math.log10(lo)+prop*math.log10(hi/lo))
    return lo+prop*(hi-lo)

def nearest_pixel_read(panel, time, guess, color, *, radius=3, exclude_center=False):
    """Independent channel/gray scan around a visually checked ordinate."""
    image = IM[CAL[panel][0]]
    x = int(round(x_at(panel, time)))
    low = max(0, round(guess)-radius)
    high = min(image.shape[0], round(guess)+radius+1)
    offsets = (-2, -1, 1, 2) if exclude_center else (-1,0,1)
    cols = np.clip(x+np.asarray(offsets), 0, image.shape[1]-1)
    raw = image[low:high, cols, :]
    red, green, blue = raw.transpose(2,0,1)
    if color == 'red':
        # Camp's red is muted. This is a chroma score, not a red-pixel cut-off.
        score = red - (green+blue)/2
    elif color == 'blue':
        score = blue - (red+green)/2
    elif color == 'gray':
        score = 255 - (red+green+blue)/3
    else:
        score = 255 - np.maximum(np.maximum(red,green),blue) - .8*np.abs(red-blue)
    levels = score.mean(axis=1)
    high_score = levels.max()
    if high_score < (7 if color in {'red','blue'} else 19):
        return None
    keep = (levels >= high_score-7) & (levels > 0)
    return float(np.average(np.arange(low, high)[keep], weights=levels[keep]))

OBS = []
SUPP_RATES = []
INFO = []

def add_condition(curve, source, role, enzyme, nominal, force, force_sd, force_note, signal, notes):
    INFO.append(dict(curve_id=curve, source_family=source, protocol_role=role, enzyme_preparation=enzyme,
                     nominal_concentration=nominal, force_pN=force, force_sd_pN=force_sd,
                     force_note=force_note, observable=signal, replicate_count='',
                     unit_of_observation='published condition aggregate', notes=notes))

def row(curve, role, panel, t, y, *, repeat_panel='', repeat_y=None,
        bar_pixels=None, quality='resolved', x=None, resolution_px=2):
    if x is None:
        x = x_at(panel, t)
    s = fraction_at(panel, y)
    q = max(abs(s-fraction_at(panel,y-resolution_px)),abs(s-fraction_at(panel,y+resolution_px)))
    repeat = None if repeat_y is None else fraction_at(repeat_panel, repeat_y)
    bar_bounds = (
        (None, None) if bar_pixels is None else tuple(sorted(fraction_at(panel, yy) for yy in bar_pixels))
    )
    observed_x_step = abs(t_at(panel, x+1.5)-t_at(panel, x))
    res = max(q, abs(s-repeat)) if repeat is not None else q
    url = CAMP_ARTICLE if panel.startswith('camp') else ADHI_ARTICLE if panel=='adhi_2b' else ADHI_SI
    warning = ''
    if repeat is not None and abs(s-repeat)>2.5*q:
        warning = 'cross-read difference exceeds graphical allowance; review before quantitative use'
    record = dict(observation_id=f'{curve}_t{t:04d}', curve_id=curve, protocol_role=role,
                  source_url=url, asset_url=ARTIFACT[panel], calibration_id=panel,
                  input_class='D', value_status=quality, time_s=t, time_pixel=round(x, 3),
                  read_time_s=round(t_at(panel, x), 3), time_digitization_allowance_s=round(observed_x_step,4),
                  signal_fraction=round(s,6), read_signal_pixel=y, repeat_calibration_id=repeat_panel,
                  repeat_signal_pixel=repeat_y, repeat_signal_fraction='' if repeat is None else round(repeat,6),
                  abs_repeat_difference_fraction='' if repeat is None else round(abs(s-repeat),6),
                  digitization_allowance_fraction=round(res,6),
                  published_error_bar_lower_fraction='' if bar_bounds[0] is None else round(bar_bounds[0],6),
                  published_error_bar_upper_fraction='' if bar_bounds[1] is None else round(bar_bounds[1],6),
                  note=warning)
    OBS.append(record)

CAMP_ENZYME = 'crude C. histolyticum bacterial collagenase'
CAMP_C = '5.56 µM nominal (main Methods; see assay note on unit inconsistency)'
CAMP_SIG = 'fraction of enzyme-ejectable collagen-linked beads remaining'
for label, force, sd, role, force_note in (
    ('zero',0,'','fit','Nominal magnet-off zero; ~0.06 pN Brownian tether force estimated.'),
    ('3p6',3.6,1.1,'fit','Force mean ± SD in article.'),
    ('9p4',9.4,1.3,'holdout','Force mean ± SD in article.'),
    ('control','','','background_fit','High force without enzyme; exact control force not stated in Fig. 4.')
):
    add_condition('camp4_'+label,'camp2011',role,CAMP_ENZYME if label!='control' else 'none',
                  CAMP_C if label!='control' else '0',force,sd,force_note,CAMP_SIG,
                  'Pepsin-extracted recombinant human type I collagen, antibody tethers, magnetic force; pooled plate counts unavailable.')

early_t=list(range(0,101,10))
camp_b = {
    '3p6':[286,340,355.5,366,376,382.5,390.5,398,404,409.5,414.5],
    '9p4':[286,303.5,330.5,349,375.5,390,399.5,409.5,419,426,433],
    'control':[285.8,285.9,285.9,286,286.7,287,287.6,288,288.5,289,289.6],
}
# An independently read detail panel uses a logarithmic ordinate.
camp_c = {
    '3p6':[558.5,572,576,579.5,582.5,584.8,588.5,590,592.5,595.5,597.5],
    '9p4':[558.5,563.5,569.5,575,582,587.5,592,596.5,601.5,604.5,607.5],
    'control':[558.5,558.7,558.8,558.8,558.9,559,559.1,559.2,559.3,559.4,559.5],
}
# Near-origin values are reads of plotted connecting strokes, not new bead
# observations. The dashed high-force sham is merged with the top gridline.
camp_near_origin = {
    '3p6': [(2,297.0,560.5),(4,308.2,563.0),(6,319.1,565.8),(8,330.6,568.7)],
    '9p4': [(2,289.1,None),(4,292.6,559.8),(6,295.6,560.4),(8,299.1,561.2)],
}
camp_tail_t=list(range(120,601,20))
camp_a = {
    '3p6':[135,145,152,160,168,173,178,186,191,197,198.5,205,209,212,216,220,223,226,229,231,232.5,234.5,236.5,239,240.5],
    '9p4':[147,157,166,174,181,187,191,196,201,204,209,213,216,219,222,225,227,230,232,233.5,235,237,238.5,240,241],
    'control':[7,7,8,8,9,10,11,12,13,14,15,15,16,16,17,18,19,19,20,20,20,20,21,21,22],
}
for label, color, role in [('3p6','red','fit'),('9p4','black','holdout'),('control','gray','background_fit')]:
    curve='camp4_'+label
    for t, y, yp in camp_near_origin.get(label, []):
        # At 2 s the black 4C stroke merges with the origin. A channel rescan
        # confirms the resolved linear-panel stroke instead.
        rep_id = 'camp_4c'
        if yp is None:
            rep_id = 'camp_4b'
            yp = nearest_pixel_read(rep_id, t, y, color, radius=2, exclude_center=True)
        row(curve,role,'camp_4b',t,y,repeat_panel=rep_id if yp is not None else '',
            repeat_y=None if yp is None else round(yp,3),quality='within_segment_rescan_only')
    for t, y, yp in zip(early_t,camp_b[label],camp_c[label]):
        if label == 'control' and t not in (0,40,80,100):
            continue
        row(curve,role,'camp_4b',t,y,repeat_panel='camp_4c',repeat_y=yp,
            quality='normalized_boundary' if t==0 else 'aggregate_centerline')
    for t, y in zip(camp_tail_t,camp_a[label]):
        if label == 'control' and t%40!=0:
            continue
        if label != 'control' and t>=580:
            continue
        yp=nearest_pixel_read('camp_4a',t,y,color,radius=5,exclude_center=True)
        if yp is None:
            continue
        # Use the independent raster pass as primary whenever the stroke is resolved.
        row(curve,role,'camp_4a',t,round(yp,3),repeat_panel='camp_4a',repeat_y=y,
            quality='aggregate_centerline',resolution_px=3)
# Fig 4B only has identifiable separate nominal-zero observations at these positions.
for t,y,yp,error in [(0,285.8,558.6,None),(30,491.3,659.8,(477,504)),
                      (60,532.4,None,(523.8,532.8)),(90,532.7,None,(526.5,532.8))]:
    ap={0:3.2,30:197.8,60:241.0,90:241.0}[t]
    row('camp4_zero','fit','camp_4b',t,y,repeat_panel='camp_4c' if yp is not None else 'camp_4a',
        repeat_y=yp if yp is not None else ap, bar_pixels=error,
        quality='normalized_boundary' if t==0 else 'axis_overlap' if t>=60 else 'aggregate_marker')

ADHI_ENZYME='crude C. histolyticum collagenase, Sigma C1639'
ADHI_SIG='fraction of beads remaining after fitted nonspecific background subtraction and normalization'
for name, force, role in [('0p25',.25,'fit'),('5p2',5.2,'fit'),('15',15,'holdout')]:
    add_condition('adhi2b_'+name,'adhikari2012',role,ADHI_ENZYME,'0.9 U/mL',force,'',
                  'Nominal magnetic-tweezer force; pointwise force uncertainty unavailable.',ADHI_SIG,
                  'Full-length human heterotrimeric type I collagen, surface-tethered trimers. Fields and beads are nested, not replicates.')
for name, force in [('0p25',.25),('6p2',6.2),('16p8',16.8)]:
    add_condition('adhi_s1_'+name,'adhikari2012','background_fit','none','0',force,'',
                  'Only 0.25 pN is a force match to Fig. 2b.', 'fraction of beads remaining',
                  'Enzyme-free controls, Supporting Information Fig. S1.')

# Read actual markers. None is intentionally unavailable (occlusion or indistinguishable fit).
adhi_t = [0,30,60,90,120,150,180,210,240,270,300,360,420,480,540,600,720,900,1200]
main = {
    '0p25':[75,220,209,247,250,310,305,301,312,293,327,336,335,330,330,338,None,None,None],
    '5p2':[75,125,159,188,205,226,234,254,268,276,285,300,308,316,323,327,335,None,None],
    '15':[75,157,183,211,231,254,273,284,287,299,295,312,320,326,335,343,344,344,344],
}
# An independent native-raster reading of the supplement replot; this does not add observations.
semi = {
    '0p25':[26.4,45,43.5,51,54.5,77,74,74,81,68,98,120,111.5,97.5,102.2,126.5,None,None,None],
    '5p2':[26.4,30.5,35.5,40,42.5,47,49.3,53.5,57.5,60.5,63.5,71.7,77,82,90.5,92.3,None,None,None],
    '15':[26.4,35.5,39.5,44.6,47.8,54,59.8,64,65,70.5,68.5,79.5,85.5,93.7,111,158,None,None,None],
}
visbar = {
    '0p25':{30:(207,234),90:(235,259),120:(240,260),150:(304,316),210:(295,307),240:(307,319),270:(288,302)},
    '5p2':{60:(145,172),90:(181,202),150:(215,240),180:(225,243),210:(245,263),240:(263,275),300:(278,293),
           360:(296,307),420:(303,314),480:(311,323),540:(319,330),600:(322,334),720:(331,338)},
    '15':{90:(201,222),120:(222,242),150:(246,263),180:(266,282),210:(277,291),240:(282,296),300:(289,301),
          360:(307,318),420:(313,326),540:(331,338)}
}
for name, color, role in [('0p25','red','fit'),('5p2','blue','fit'),('15','black','holdout')]:
    for t,y,yp in zip(adhi_t,main[name],semi[name]):
        if y is None:
            continue
        if yp is not None:
            repeat_panel = 'adhi_s10'
        else:
            repeat_panel='adhi_2b'
            yp=nearest_pixel_read('adhi_2b',t,y,color,radius=3)
        row('adhi2b_'+name,role,'adhi_2b',t,y,repeat_panel=repeat_panel if yp is not None else '',
            repeat_y=None if yp is None else round(yp,3),bar_pixels=visbar[name].get(t),
            quality='normalized_boundary' if t==0 else 'axis_overlap' if y>=340 else 'aggregate_marker',
            resolution_px=2.5)

for label,color,values in [
   ('0p25','blue',[44,46,43,44,44,45,46,48,50,61,58,62]),
   ('6p2','black',[44,47,46,45,52,45,46,46,48,47,54,None]),
   ('16p8','red',[44,44,48,47,48,50,51,54,55,56,64,70]),
]:
    for t,y in zip([0,60,120,180,240,300,360,420,480,600,900,1200],values):
        if y is None:
            continue
        yp=nearest_pixel_read('adhi_s1',t,y,color,radius=4)
        row('adhi_s1_'+label,'background_fit','adhi_s1',t,y,repeat_panel='adhi_s1' if yp is not None else '',
            repeat_y=None if yp is None else round(yp,3),
            quality='normalized_boundary' if t==0 else 'overlapping_colors' if t<500 else 'aggregate_marker',resolution_px=3)

for index,(x,y,bar) in enumerate([(75.5,272,(265,279)),(136.5,192.5,(173.5,211)),
                                    (245,232.5,(220,244)),(278.5,230,(222,237)),
                                    (339.5,245.5,(239.5,251.5)),(414,279,(274.5,283.5))],1):
    rate=fraction_at('adhi_s7',y)
    bar_low,bar_high=sorted(fraction_at('adhi_s7',p) for p in bar)
    force=t_at('adhi_s7',x)
    SUPP_RATES.append(dict(observation_id=f'adhi_s7_rate_{index:02d}',input_class='D',protocol_role='secondary_concentration_context',
        source_url=ADHI_SI,asset_url=ADHI_SI_PDF,calibration_id='adhi_s7',supplemental_panel='Fig. S7 (p. S12)',
        enzyme_concentration_U_per_mL=.36,force_pN=round(force,4),rate_per_min=round(rate,6),
        read_force_pixel=x,read_rate_pixel=y,bar_lower_per_min=round(bar_low,6),bar_upper_per_min=round(bar_high,6),
        force_digitization_allowance_pN=.0443,rate_digitization_allowance_per_min=.0091,
        note='Published fitted rate at a separate enzyme concentration; source fit-bootstrap errors.'))

def write(name, records):
    with (OUT/name).open('w',newline='',encoding='utf-8') as file:
        writer=csv.DictWriter(file,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

write('molecular-timecourses.csv',OBS)
write('molecular-conditions.csv',INFO)
write('adhikari-s7-rate-context.csv',SUPP_RATES)
write('molecular-axis-calibrations.csv',[
    dict(calibration_id=key, source_asset=asset, asset_url=ARTIFACT[key], x0_pixel=x0,x1_pixel=x1,
         x0_value=t0,x1_value=t1,x_unit='pN' if key=='adhi_s7' else 's',
         y0_pixel=y0,y1_pixel=y1,y0_value=f0,y1_value=f1,
         y_unit='min^-1' if key=='adhi_s7' else 'fraction', y_transform=scale)
    for key,(asset,x0,x1,t0,t1,y0,y1,f0,f1,scale) in CAL.items()
])
