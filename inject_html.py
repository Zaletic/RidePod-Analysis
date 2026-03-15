import re
import json

with open('d:\\DAIICT\\Modules\\Ergonomics\\chart_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

with open('d:\\DAIICT\\Modules\\Ergonomics\\DAU_RidePod_Research_Report_5.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

# Add Plotly.js to the head
html_content = html_content.replace('</head>', '  <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>\n</head>')

# Replace specific chart titles to match what we are Plotting
html_content = html_content.replace('Correlation Matrix — Key Survey Variables', 'Correlation Matrix (Heatmap)')
html_content = html_content.replace('Travel Frequency &amp; Spend per Trip', 'Travel Frequency') # Since we only render freq
html_content = html_content.replace('Would Use RidePod? (by accommodation)', 'Would Use RidePod? (Grouped by Stay)')
html_content = html_content.replace('Demand Signal — Frequency × Adoption Heatmap + Score Distribution', 'Demand Signal — Frequency × Adoption Heatmap')

# We know there are exactly 11 card-body tags containing images
chart_ids = [
    'chart-0', # Accommodation Type
    'chart-1', # Intent by stay
    'chart-2', # Freq
    'chart-3', # Reasons
    'chart-4', # Challenges
    'chart-5', # Mode
    'chart-6', # Correlation
    'chart-7', # Box
    'chart-8', # Violin
    'chart-9', # Stacked Spend
    'chart-10' # Heatmap Freq
]

def replacer(match):
    global chart_ids
    if not chart_ids:
        return match.group(0)
    chart_id = chart_ids.pop(0)
    
    if chart_id == 'chart-2':
        return f'<div class="card-body" style="display: flex; gap: 20px;"><div id="chart-2a" style="width: 50%; height: 320px;"></div><div id="chart-2b" style="width: 50%; height: 320px;"></div></div>'
    
    return f'<div class="card-body"><div id="{chart_id}" style="width: 100%; height: 320px;"></div></div>'

html_content = re.sub(r'<div class="card-body">\s*<img[^>]+>\s*</div>', replacer, html_content)


js: str = "<script>\n"
js += "document.addEventListener('DOMContentLoaded', function() {\n"
js += "const darkLayout = { paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)', font: { color: '#E8F0FE', family: '\"Space Grotesk\", sans-serif' }, margin: { t: 30, b: 40, l: 50, r: 20 }, xaxis: { gridcolor: 'rgba(0, 212, 255, 0.1)', zerolinecolor: 'rgba(0, 212, 255, 0.1)' }, yaxis: { gridcolor: 'rgba(0, 212, 255, 0.1)', zerolinecolor: 'rgba(0, 212, 255, 0.1)' } };\n"

# 0. Acc
js += f"Plotly.newPlot('chart-0', [{{values: {data['acc']['values']}, labels: {data['acc']['labels']}, type: 'pie', hole: .55, marker: {{ colors: ['#00D4FF', '#FF6B35', '#4ADE80'], line: {{color: '#132236', width: 2}} }}, textinfo: 'percent', hoverinfo: 'label+value'}}], {{ ...darkLayout, showlegend: true, legend: {{orientation: 'h', y: -0.2}} }}, {{displayModeBar: false}});\n"

# 1. Intent by stay
c1_data: "list[str]" = []
colors_c1 = ['#4ADE80', '#00D4FF', '#FDE047', '#FF6B35', '#A78BFA']
for i, (stay_name, y_vals) in enumerate(data['intent_stay']['traces'].items()):
    c1_data.append(f"{{name: '{stay_name}', x: {data['intent_stay']['categories']}, y: {y_vals}, type: 'bar', marker: {{color: '{colors_c1[i]}'}}}}")
js += f"Plotly.newPlot('chart-1', [{','.join(c1_data)}], {{ ...darkLayout, barmode: 'group', showlegend: true, legend: {{orientation: 'h', y: -0.2}} }}, {{displayModeBar: false}});\n"

# 2. Freq & Spend
js += f"Plotly.newPlot('chart-2a', [{{y: {data['freq']['y'][::-1]}, x: {data['freq']['x'][::-1]}, type: 'bar', orientation: 'h', marker: {{ color: ['#004477', '#0088CC', '#00D4FF', '#FF6B35'] }} }}], {{ ...darkLayout, title: {{text: 'Travel Frequency', font: {{color: '#E8F0FE', size: 14}}}}, margin: {{ t: 40, b: 40, l: 100, r: 20 }} }}, {{displayModeBar: false}});\n"
js += f"Plotly.newPlot('chart-2b', [{{x: {data['spend']['x']}, y: {data['spend']['y']}, type: 'bar', marker: {{ color: ['#4ADE80', '#FDE047', '#FF6B35', '#FF2D55'] }} }}], {{ ...darkLayout, title: {{text: 'Spend per Trip', font: {{color: '#E8F0FE', size: 14}}}}, margin: {{ t: 40, b: 40, l: 40, r: 20 }} }}, {{displayModeBar: false}});\n"

# 3. Reasons
js += f"Plotly.newPlot('chart-3', [{{y: {data['reasons']['y'][::-1]}, x: {data['reasons']['x'][::-1]}, type: 'bar', orientation: 'h', marker: {{ color: '#a78bfa' }} }}], {{ ...darkLayout, margin: {{ t: 30, b: 40, l: 120, r: 20 }} }}, {{displayModeBar: false}});\n"

# 4. Chal
js += f"Plotly.newPlot('chart-4', [{{y: {data['challenges']['y'][::-1]}, x: {data['challenges']['x'][::-1]}, type: 'bar', orientation: 'h', marker: {{ color: '#00D4FF' }} }}], {{ ...darkLayout, margin: {{ t: 30, b: 40, l: 120, r: 20 }} }}, {{displayModeBar: false}});\n"

# 5. Mode
js += f"Plotly.newPlot('chart-5', [{{y: {data['mode']['y'][::-1]}, x: {data['mode']['x'][::-1]}, type: 'bar', orientation: 'h', marker: {{ color: '#4ADE80' }} }}], {{ ...darkLayout, margin: {{ t: 30, b: 40, l: 100, r: 20 }} }}, {{displayModeBar: false}});\n"

# 6. Correlation
js += f"Plotly.newPlot('chart-6', [{{z: {data['corr']['z']}, x: {data['corr']['x']}, y: {data['corr']['y']}, type: 'heatmap', colorscale: [['0.0', '#0f1e30'],['1.0', '#00D4FF']], showscale: true }}], {{ ...darkLayout }}, {{displayModeBar: false}});\n"

# 7. Box Freq
box_data: "list[str]" = []
for idx, trace in enumerate(data['box']):
    box_data.append(f"{{y: {trace['y']}, type: 'box', name: '{trace['name']}'}}")
js += f"Plotly.newPlot('chart-7', [{','.join(box_data)}], {{ ...darkLayout, showlegend: false }}, {{displayModeBar: false}});\n"

# 8. Violin Intent
v_data: "list[str]" = []
for idx, trace in enumerate(data['violin']):
    v_data.append(f"{{y: {trace['y']}, type: 'violin', name: '{trace['name']}'}}")
js += f"Plotly.newPlot('chart-8', [{','.join(v_data)}], {{ ...darkLayout, showlegend: false }}, {{displayModeBar: false}});\n"

# 9. Stacked
s_data: "list[str]" = []
for idx, intent_val in enumerate(['Yes', 'Maybe', 'No']):
    s_data.append(f"{{name: '{intent_val}', x: {data['stacked']['x']}, y: {data['stacked']['traces'][intent_val]}, type: 'bar', marker: {{color: '{colors_c1[idx]}'}}}}")
js += f"Plotly.newPlot('chart-9', [{','.join(s_data)}], {{ ...darkLayout, barmode: 'stack', showlegend: true, legend: {{orientation: 'h', y: -0.2}} }}, {{displayModeBar: false}});\n"

# 10. Heatmap Freq x Intent
js += f"Plotly.newPlot('chart-10', [{{z: {data['heatmap']['z']}, x: {data['heatmap']['x']}, y: {data['heatmap']['y']}, type: 'heatmap', colorscale: [['0.0', '#0f1e30'],['1.0', '#00D4FF']], showscale: false }}], {{ ...darkLayout }}, {{displayModeBar: false}});\n"


js += "});\n"
js += "</script>\n"

html_content = html_content.replace('</body>', js + '</body>')
html_content = html_content.replace('<title>DAU RidePod · Research Analysis</title>', '<title>Interactive DAU RidePod Research Analysis</title>')
html_content = html_content.replace('<h1 class="hero-title">Student Mobility<br>at DAU Campus</h1>', '<h1 class="hero-title">Interactive Student Mobility<br>at DAU Campus</h1>')

with open('d:\\DAIICT\\Modules\\Ergonomics\\Interactive_RidePod_Report.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Successfully generated Interactive HTML.')
