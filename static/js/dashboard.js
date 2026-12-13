// Build charts from real notebook outputs supplied by Flask, not sample metrics.
const data = JSON.parse(document.querySelector('#dashboard-data').textContent);
const matrixSelect = document.querySelector('#matrix-model');
const matrixHost = document.querySelector('#matrix');
const rocSelect = document.querySelector('#roc-mode');
const rocHost = document.querySelector('#roc-chart');
const rocLegend = document.querySelector('#roc-legend');
const colors = ['#287a45', '#087e83', '#3568b8', '#a66608', '#8054a3', '#b42318', '#4b8654', '#58695e', '#a94078', '#6b5943'];
const pretty = value => String(value).replaceAll('_', ' ');
const translate = (en, ar) => document.documentElement.lang === 'ar' ? ar : en;

function cell(tag, value, scope) {
  const item = document.createElement(tag);
  item.textContent = value;
  if (scope) item.scope = scope;
  return item;
}

function matrixTone(value) {
  if (value >= 200) return ['#183d2b', '#fff'];
  if (value >= 150) return ['#287a45', '#fff'];
  if (value >= 90) return ['#a8d5a2', '#183d2b'];
  if (value >= 40) return ['#cce7ca', '#183d2b'];
  if (value > 0) return ['#e4f3e6', '#183d2b'];
  return ['#f9fbf8', '#34443b'];
}

function drawMatrix() {
  const matrix = data.matrices[matrixSelect.value];
  if (!matrix) return;
  const table = document.createElement('table');
  table.className = 'matrix-table';
  const head = table.createTHead().insertRow();
  head.append(cell('th', translate('Actual / predicted', 'الفعلي / المتوقع'), 'col'));
  matrix.labels.forEach(label => head.append(cell('th', pretty(label), 'col')));
  const body = table.createTBody();
  matrix.values.forEach((row, i) => {
    const tr = body.insertRow();
    tr.append(cell('th', pretty(matrix.rows[i]), 'row'));
    row.forEach((value, j) => {
      const td = cell('td', value);
      const [background, color] = matrixTone(value);
      td.style.backgroundColor = background;
      td.style.color = color;
      if (matrix.rows[i] === matrix.labels[j]) td.classList.add('correct');
      tr.append(td);
    });
  });
  matrixHost.replaceChildren(table);
}
if (matrixSelect) { matrixSelect.addEventListener('change', drawMatrix); drawMatrix(); }

// Use SVG instead of a chart library, so the dashboard works offline.
const svgNS = 'http://www.w3.org/2000/svg';
function svgNode(name, attrs, label) {
  const node = document.createElementNS(svgNS, name);
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
  if (label !== undefined) node.textContent = label;
  return node;
}
function drawROC() {
  const mode = rocSelect.value;
  const model = mode === 'crop' ? data.default : mode;
  const curves = data.curves.filter(curve => mode === 'micro'
    ? curve.curve === 'micro'
    : curve.curve !== 'micro' && curve.model === model);
  const svg = svgNode('svg', {viewBox:'0 0 660 390', 'aria-hidden':'true'});
  const x = value => 58 + 560 * value;
  const y = value => 338 - 300 * value;
  for (let i = 0; i <= 5; i++) {
    const value = i / 5;
    svg.append(svgNode('line', {x1:x(value),x2:x(value),y1:y(0),y2:y(1),stroke:'#dfe8df'}));
    svg.append(svgNode('line', {x1:x(0),x2:x(1),y1:y(value),y2:y(value),stroke:'#dfe8df'}));
    svg.append(svgNode('text', {x:x(value),y:357,fill:'#58695e','font-size':11,'text-anchor':'middle'},value.toFixed(1)));
    svg.append(svgNode('text', {x:49,y:y(value)+4,fill:'#58695e','font-size':11,'text-anchor':'end'},value.toFixed(1)));
  }
  svg.append(svgNode('line',{x1:x(0),y1:y(0),x2:x(1),y2:y(1),stroke:'#82978a','stroke-dasharray':'6 6'}));
  svg.append(svgNode('text',{x:338,y:380,fill:'#58695e','font-size':13,'text-anchor':'middle'},translate('False positive rate', 'معدل الإيجابيات الخاطئة')));
  svg.append(svgNode('text',{x:15,y:188,fill:'#58695e','font-size':13,'text-anchor':'middle',transform:'rotate(-90 15 188)'},translate('True positive rate', 'معدل الإيجابيات الصحيحة')));
  rocLegend.replaceChildren();
  curves.forEach((curve, i) => {
    const color = colors[i % colors.length];
    const points = curve.points.map(([fpr,tpr]) => `${x(fpr)},${y(tpr)}`).join(' ');
    svg.append(svgNode('polyline',{points,fill:'none',stroke:color,'stroke-width':2,'stroke-linejoin':'round'}));
    const label = document.createElement('span');
    const dot = document.createElement('i');
    dot.className = 'dot'; dot.style.background = color;
    label.append(dot,document.createTextNode(pretty(mode === 'micro' ? curve.model : curve.curve)));
    rocLegend.append(label);
  });
  rocHost.replaceChildren(svg);
}
if (rocSelect) { rocSelect.addEventListener('change', drawROC); drawROC(); }
