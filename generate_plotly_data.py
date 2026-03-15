import pandas as pd
import json

file_path = "d:\\DAIICT\\Modules\\Ergonomics\\Student Travel and Mobility Needs Around Campus.csv (1)\\Student Travel and Mobility Needs Around Campus.csv"
df = pd.read_csv(file_path)

# Ensure columns match what's in the actual CSV file
# We checked the columns earlier and we can just rename them by position if needed to be perfectly safe,
# or by exact string. To be 100% safe, let's use the first 10 columns by index:
df_raw = df.copy()
df_raw.columns = [
    'timestamp','email','stay','frequency','reasons',
    'transport','challenges','spend','would_use','solve_score'
] + list(df.columns[10:])

df = df_raw.dropna(subset=['stay']).copy()
df['solve_score'] = pd.to_numeric(df['solve_score'], errors='coerce')

# Parse multi-select
def parse_ms(series, label_map=None):
    counts = {}
    for row in series.dropna():
        for item in row.split(','): # assuming comma separated if not semicolon
            item = item.strip()
            if label_map:
                item = next((v for k,v in label_map.items() if k in item), item[:25])
            if item:
                counts[item] = counts.get(item,0)+1
    return pd.Series(counts).sort_values(ascending=False)

ch = parse_ms(df['challenges'], {
    'Lack of Transport':'No Transport','Travel Cost':'High Cost',
    'Time Required':'Time Required',"Dependency on Friends'":"Friends' Dep.",
    'Safety':'Safety','Weather':'Weather'
})

rs = parse_ms(df['reasons'], {
    'Food and cafes':'Food & Cafes','Groceries':'Groceries',
    'Medical':'Medical','Leisure':'Leisure/Social', 'Food':'Food & Cafes'
})

tr = parse_ms(df['transport'], {
    'Walking':'Walking','Auto Rickshaw':'Auto/Cab','Cab':'Auto/Cab','OLA':'Auto/Cab',
    'Personal Bike':'Own Bike','Borrow':'Borrow Veh.','Four wheeler':'4-Wheeler',
    'Two wheeler':'Own Bike'
})

from typing import Dict, Any
out: Dict[str, Any] = {}

# 0. Accommodation
stay = df['stay'].value_counts()
out['acc'] = {'labels': stay.index.tolist(), 'values': stay.values.tolist()}

# 1. Would use by stay
intent_stay = pd.crosstab(df['would_use'], df['stay']).fillna(0)
# we'll return the crosstab as a dict of traces
out['intent_stay'] = {'categories': intent_stay.index.tolist(), 'traces': {}}
for col in intent_stay.columns:
    out['intent_stay']['traces'][col] = intent_stay[col].tolist()

# 2. Travel Freq 
fq = ['Daily','A few times a week','Once a week','Monthly or rarely']
fv = df['frequency'].value_counts().reindex(fq).fillna(0)
out['freq'] = {'x': fv.values.tolist(), 'y': ["Daily", "Few times week", "Once a week", "Monthly/Rarely"]}

# 2.b Spend
sp_o = ['₹0 (I mostly walk)','₹50 - ₹100','₹100 - ₹200','More than ₹200']
sv = df['spend'].value_counts().reindex(sp_o).fillna(0)
out['spend'] = {'x': ["₹0", "₹50-100", "₹100-200", ">₹200"], 'y': sv.values.tolist()}

# 3. Reasons
out['reasons'] = {'x': rs.values.tolist(), 'y': rs.index.tolist()}

# 4. Challenges
out['challenges'] = {'x': ch.values.tolist(), 'y': ch.index.tolist()}

# 5. Transport mode
out['mode'] = {'x': tr.values.tolist(), 'y': tr.index.tolist()}

# 6. Correlation
spend_ord = {'₹0 (I mostly walk)':0,'₹50 - ₹100':1,'₹100 - ₹200':2,'More than ₹200':3}
freq_ord  = {'Monthly or rarely':1,'Once a week':2,'A few times a week':3,'Daily':4}
wu_ord    = {'No':0,'Maybe':1,'Yes':2}
df['spend_n'] = df['spend'].map(spend_ord)
df['freq_n']  = df['frequency'].map(freq_ord)
df['wu_n']    = df['would_use'].map(wu_ord)
num_df = df[['freq_n','spend_n','wu_n','solve_score']].dropna()
num_df.columns = ['Travel Freq','Spend/Trip','Adoption Intent','Solve Score']
corr = num_df.corr().round(2).fillna(0)
out['corr'] = {'z': corr.values.tolist(), 'x': corr.columns.tolist(), 'y': corr.columns.tolist()}

# 7. Box Freq x Solve
box_data = []
for f in fq:
    vals = df[df['frequency']==f]['solve_score'].dropna().tolist()
    if vals: box_data.append({'x': [f]*len(vals), 'y': vals, 'name': f})
out['box'] = box_data

# 8. Violin Would Use x Solve
wu_groups = ['Yes','Maybe','No']
violin_data = []
for wu in wu_groups:
    vals = df[df['would_use']==wu]['solve_score'].dropna().tolist()
    if vals: violin_data.append({'x': [wu]*len(vals), 'y': vals, 'name': wu})
out['violin'] = violin_data

# 9. Stacked Spend x Would Use
sp_o = ['₹0 (I mostly walk)','₹50 - ₹100','₹100 - ₹200','More than ₹200']
sp_l = ['₹0','₹50–100','₹100–200','>₹200']
sct = pd.crosstab(df['spend'], df['would_use']).reindex(sp_o).fillna(0)
for col in ['Yes','Maybe','No']:
    if col not in sct.columns: sct[col] = 0
sct_pct = (sct.div(sct.sum(axis=1), axis=0) * 100).fillna(0)
out['stacked'] = {'x': sp_l, 'traces': {}}
for col in ['Yes','Maybe','No']:
    out['stacked']['traces'][col] = sct_pct[col].tolist()

# 10. Heatmap Freq x Would Use
heat_df = pd.crosstab(df['frequency'], df['would_use']).reindex(index=fq, columns=wu_groups).fillna(0)
out['heatmap'] = {'z': heat_df.values.tolist(), 'x': wu_groups, 'y': ["Daily", "Few times week", "Once a week", "Monthly/Rarely"]}

with open('d:\\DAIICT\\Modules\\Ergonomics\\chart_data.json', 'w', encoding='utf-8') as f:
    json.dump(out, f)
