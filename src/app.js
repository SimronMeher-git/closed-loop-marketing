import { seed, months, channels, scenarios } from './seed.js';
import { apply, approved, budget, rows, sum, kpis, capacityUsed, fundedMonth, latest, margin, restore } from './model.js';

const key = 'jal-grove-closed-loop-v1';
const view = document.querySelector('#view');
const banner = document.querySelector('#banner');
let state;
let storageWarning = '';
try {
  const saved = JSON.parse(localStorage.getItem(key));
  state = restore(saved);
} catch {
  state = seed();
  storageWarning = 'Saved data could not be read. This session started from the synthetic dataset.';
}
let scenario = 'Base';
let period = 'All months';
let actualLine = 'S0';
let assetQuery = '';
let assetFolder = '';
let assetState = '';
let transferFrom = 'S2';
let transferTo = 'H2';
let previewMode = 'Draft';
const inr = new Intl.NumberFormat('en-IN', { style:'currency', currency:'INR', maximumFractionDigits:0 });
const count = new Intl.NumberFormat('en-IN');
const money = n => n === null ? '—' : inr.format(n);
const pct = n => n === null ? '—' : (n * 100).toFixed(1) + '%';
const multiple = n => n === null ? '—' : n.toFixed(2) + '×';
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const monthName = value => new Date(value + '-01T00:00:00Z').toLocaleDateString('en-IN', { month:'short', year:'numeric', timeZone:'UTC' });
const campaignName = id => state.campaigns.find(c => c.id === id)?.name ?? '—';
const taskName = id => state.tasks.find(t => t.id === id)?.title ?? '—';
const lineName = line => campaignName(line.campaign) + ' · ' + monthName(line.month);
const option = (value, label = value, selected = '') => `<option value="${esc(value)}"${value === selected ? ' selected' : ''}>${esc(label)}</option>`;
const select = (label, name, options, attr = '') => `<label>${esc(label)}<select name="${name}" aria-label="${esc(label)}" ${attr}>${options}</select></label>`;
const input = (label, name, value = '', type = 'text', attr = '') => `<label>${esc(label)}<input name="${name}" type="${type}" value="${esc(value)}" ${attr}></label>`;
const number = (label, name, value = '', min = 0) => input(label, name, value, 'number', 'min="' + min + '" max="10000000000" step="1" required');
const area = (label, name, value = '') => `<label class="wide">${esc(label)}<textarea name="${name}" required maxlength="800">${esc(value)}</textarea></label>`;
const button = (label, style = '') => `<button${style ? ' class="' + style + '"' : ''}>${esc(label)}</button>`;
const form = (action, content, klass = '') => `<form data-action="${action}" class="${klass}">${content}</form>`;
const hidden = (name,value) => `<input type="hidden" name="${name}" value="${esc(value)}">`;
const status = value => `<span class="pill" data-tone="${value === 'Rejected' ? 'error' : value === 'Review' || value === 'Draft' ? 'warn' : 'ok'}">${esc(value)}</span>`;
const table = (headers, data) => `<div class="table-box" tabindex="0" role="region" aria-label="${esc(headers.slice(0,3).join(', '))} table"><table><thead><tr>${headers.map(h => '<th scope="col">' + esc(h) + '</th>').join('')}</tr></thead><tbody>${data.length ? data.map(row => '<tr>' + row.map(cell => '<td>' + cell + '</td>').join('') + '</tr>').join('') : '<tr><td colspan="' + headers.length + '">No records yet.</td></tr>'}</tbody></table></div>`;
const panel = (title, content) => `<section class="panel"><h2>${esc(title)}</h2>${content}</section>`;
const heading = (title, subtitle) => `<header class="heading"><h1 tabindex="-1">${esc(title)}</h1><p>${esc(subtitle)}</p></header>`;
const stat = (label, value, detail = '') => `<div class="stat"><small>${esc(label)}</small><strong>${esc(value)}</strong>${detail ? '<small>' + esc(detail) + '</small>' : ''}</div>`;
const decide = (type, id, label, field, value, style = '') => form(type, hidden('id', id) + hidden(field,value) + button(label, style));
const monthOptions = (selected = '') => months.map(m => option(m, monthName(m), selected)).join('');
const campaignOptions = (list, selected = '') => list.map(c => option(c.id,c.name,selected)).join('');
const allApproved = () => approved(state);
const approvedOptions = (list, selected) => list.map(l => option(l.id,lineName(l),selected)).join('');
const scenarioControl = select('Forecast scenario','scenario',Object.keys(scenarios).map(s => option(s,s,scenario)).join(''), 'data-filter="scenario"');

function transferQueue() {
  const entries = [...state.transfers].reverse().map(t => {
    const from = state.lines.find(l => l.id === t.from);
    const to = state.lines.find(l => l.id === t.to);
    return [esc(lineName(from)), esc(lineName(to)), money(t.amount), esc(t.reason), status(t.status),
      t.status === 'Review' ? '<div class="actions">' + decide('decideTransfer',t.id,'Approve transfer','decision','Approved') +
        decide('decideTransfer',t.id,'Reject transfer','decision','Rejected','secondary') + '</div>' : '—'];
  });
  return table(['Source','Destination','Amount','Decision rationale','Status','Decision'], entries);
}

function transferForm() {
  const lines = allApproved();
  return form('proposeTransfer', select('Source allocation','from',approvedOptions(lines,transferFrom)) +
    select('Destination allocation','to',approvedOptions(lines,transferTo)) + number('Transfer amount (₹)','amount','',1) +
    area('Decision rationale','reason') + button('Propose transfer'), 'fields');
}

function planning() {
  const figures = rows(state, scenario);
  const totals = kpis(figures);
  const lineRows = figures.map(r => [esc(r.name),esc(r.channel),monthName(r.month),money(r.baseline),money(r.amount),Object.hasOwn(state.actuals,r.id) ? money(r.spend) : '—',money(r.amount-r.baseline),money(r.remaining),pct(r.amount ? r.spend/r.amount : null),count.format(r.target),count.format(r.forecastConversions),money(r.targetRevenue),money(r.forecastRevenue)]);
  const requests = state.lines.filter(l => l.id.startsWith('B')).map(l => [
    esc(lineName(l)),money(l.baseline ?? l.amount),status(l.status),
    l.status === 'Review' ? '<div class="actions">' + decide('decideBudget',l.id,'Approve budget','decision','Approved') + decide('decideBudget',l.id,'Reject budget','decision','Rejected','secondary') + '</div>' : '—',
  ]);
  const selected = scenarios[scenario];
  return heading('Budget & scenarios','Allocate the launch envelope and forecast the return on unspent budget.') +
    '<div class="metrics">' + stat('Approved ceiling', money(state.ceiling)) + stat('Revised allocation',money(budget(state)),money(totals.baseline) + ' original approved') +
    stat('Unallocated funds',money(state.ceiling - budget(state))) + stat('Budget utilization',pct(totals.utilization),money(totals.spend) + ' spent') +
    stat('Forecast revenue',money(sum(figures,'forecastRevenue')),count.format(sum(figures,'forecastConversions')) + ' conversions') + '</div>' +
    panel('Approved plan', '<div class="fields">' + scenarioControl + '<p class="muted">CPA multiplier ' + selected.cpa + '× · Order-value multiplier ' + selected.aov + '×</p></div>' +
      table(['Campaign','Channel','Month','Original approved','Revised allocation','Actual spend','Revision vs original','Unspent','Utilization','Revised conversion target','Forecast conversions','Revised revenue target','Forecast revenue'],lineRows)) +
    '<div class="split">' + panel('Request an allocation',form('requestBudget',
      select('Campaign','campaign',campaignOptions(state.campaigns)) + select('Month','month',monthOptions()) + number('Allocation (₹)','amount','',1) + button('Submit budget request'),'fields')) +
      panel('Budget approval queue',requests.length ? table(['Campaign / month','Requested amount','Status','Decision'],requests) : '<p class="muted">New budget requests will appear here.</p>') + '</div>' +
    panel('Budget transfer register',transferQueue());
}

function campaigns() {
  const summaries = state.campaigns.map(c => {
    const funded = allApproved().filter(l => l.campaign === c.id);
    const progress = state.tasks.filter(t => t.campaign === c.id);
    let action = '—';
    if (c.status === 'Approved') action = decide('campaignStatus',c.id,'Start campaign','status','Active');
    if (c.status === 'Active') action = decide('campaignStatus',c.id,'Complete campaign','status','Complete','secondary');
    const creatives = state.assets.filter(asset => latest(asset).campaign === c.id).map(asset => esc(asset.name));
    const published = state.page.published?.campaign === c.id;
    return [esc(c.name),esc(c.channel),esc(c.objective),money(sum(funded,'amount')),creatives.join(', ') || '—',published ? 'Landing page' : '—',progress.filter(t => t.status === 'Done').length + ' / ' + progress.length,status(c.status),action];
  });
  const tasks = [...state.tasks].sort((a,b) => a.due.localeCompare(b.due));
  const unfunded = task => !fundedMonth(state, task.campaign, task.due.slice(0,7));
  const calendar = '<div class="calendar">' + months.map(m => `<div><h3>${monthName(m)}</h3>${tasks.filter(t => t.due.startsWith(m)).map(t => '<p>' + esc(t.due.slice(-2)) + ' · ' + esc(t.title) + '<br><small>' + esc(campaignName(t.campaign)) + '</small></p>').join('') || '<small>No milestones</small>'}</div>`).join('') + '</div>';
  const resource = state.owners.map(owner => [esc(owner.name), ...months.map(m => capacityUsed(state,owner.name,m) + ' / ' + owner.capacity + ' h')]);
  const assignable = state.campaigns.filter(c => ['Approved','Active'].includes(c.status));
  return heading('Campaigns & resources','Turn approved plans into briefs, owned tasks and scheduled work.') +
    panel('Campaign register',table(['Campaign','Channel','Brief / objective','Funded budget','Current creatives','Published content','Tasks done','Status','Action'],summaries)) +
    '<div class="split">' +
    panel('Create campaign brief',form('createCampaign',input('Campaign name','name','','text','required maxlength="100"') +
      select('Channel','channel',channels.map(c => option(c)).join('')) +
      area('Brief / objective','objective') + number('Target CPA (₹)','cpa','',1) + number('Average order value (₹)','aov','',1) + button('Create campaign'),'fields')) +
    panel('Assign a task',form('addTask',select('Funded campaign','campaign',campaignOptions(assignable),'id="taskCampaign"') +
      input('Task title','title','','text','required maxlength="100"') +
      select('Owner','owner',state.owners.map(o => option(o.name)).join('')) + input('Due date','due','','date','min="2027-01-01" max="2027-03-31" required') +
      number('Planned hours','hours','',1) + select('Predecessor','dependency',option('','None'),'id="dependency"') + button('Assign task'),'fields')) + '</div>' +
    panel('Campaign calendar',calendar) +
    panel('Resource capacity · planned / available',table(['Owner',...months.map(monthName)],resource)) +
    panel('Task register',
      (tasks.some(unfunded) ? '<p class="callout">Some saved tasks have no allocation. Use a same-month budget transfer to restore funding.</p>' : '') + table(['Due','Task','Campaign','Owner','Hours','Predecessor','Status','Action'],tasks.map(t => [
      esc(t.due),esc(t.title),esc(campaignName(t.campaign)),esc(t.owner),t.hours,esc(taskName(t.dependency)),status(t.status) + (unfunded(t) ? '<br><small>Funding required</small>' : ''),
      t.status === 'To do' && !unfunded(t) ? decide('completeTask',t.id,'Mark done','status','Done','secondary') : '—',
    ])));
}

function fillDependencies() {
  const campaign = document.querySelector('#taskCampaign')?.value;
  const dependency = document.querySelector('#dependency');
  if (dependency) dependency.innerHTML = option('','None') + state.tasks.filter(t => t.campaign === campaign).map(t => option(t.id,t.title)).join('');
}

const assetUrl = file => './assets/' + encodeURIComponent(file);
const rendition = (file, kind) => assetUrl(file.replace('.webp','-' + kind + '.webp'));

function assetCards() {
  const q = assetQuery.trim().toLowerCase();
  const list = state.assets.filter(a => (!assetFolder || a.folder === assetFolder || a.folder.startsWith(assetFolder + ' / ')) &&
    (!assetState || a.status === assetState) && (!q || [a.name,a.folder,a.tags,a.owner,campaignName(latest(a).campaign)].join(' ').toLowerCase().includes(q)));
  return list.length ? list.map(a => {
    const v = latest(a);
    const published = state.page.published;
    return `<article class="asset-card">
      <img src="${assetUrl(v.file)}" alt="${esc(a.name)}">
      <h2>${esc(a.name)}</h2><p>${status(a.status)} <small>Version ${v.number}</small></p>
      <p><small>${esc(a.folder)} · ${esc(a.owner)}<br>${esc(a.tags)}</small></p>
      <p><small>Campaign · ${esc(campaignName(v.campaign))}</small></p>
      <p>${published?.asset === a.id ? 'Published usage · Landing page v' + published.version + ' · ' + esc(campaignName(published.campaign)) : 'No published usage'}</p>
      <div class="actions"><a class="button secondary" href="${rendition(v.file,'web')}" target="_blank" rel="noopener">Web rendition</a><a class="button secondary" href="${rendition(v.file,'square')}" target="_blank" rel="noopener">Square rendition</a></div>
      <details><summary>Versions & review notes</summary><ol>${[...a.versions].reverse().map(version => '<li><a href="' + assetUrl(version.file) + '" target="_blank" rel="noopener">v' + version.number + '</a> · ' + esc(version.note) + ' · ' + esc(campaignName(version.campaign)) + (version.feedback ? '<br><small>' + esc(version.feedback) + '</small>' : '') + '</li>').join('')}</ol></details>
      ${a.status === 'Review' ? form('assetStatus', hidden('id',a.id) + input('Creative review feedback','feedback','','text','required maxlength="300"') + '<div class="actions"><button name="status" value="Approved">Approve creative</button><button class="secondary" name="status" value="Rejected">Reject creative</button></div>') : ''}
      ${['Draft','Rejected'].includes(a.status) ? decide('assetStatus',a.id,'Submit creative for review','status','Review') : ''}
      <details><summary>Register a new version</summary>
      ${form('reviseAsset',hidden('id',a.id) + select('Bundled creative','file',['hero.webp','social.webp','detail.webp'].map(file => option(file,file,v.file)).join('')) +
        select('Creative campaign','campaign',campaignOptions(state.campaigns,v.campaign)) + input('Tags','tags',a.tags,'text','required maxlength="200"') + input('Version note','note','','text','required maxlength="200"') + button('Save version','secondary'))}
      </details></article>`;
  }).join('') : '<p class="muted">No assets match these filters.</p>';
}

function assets() {
  const folders = [...new Set(state.assets.flatMap(a => {
    const segments = a.folder.split(' / ');
    return segments.map((_,i) => segments.slice(0,i+1).join(' / '));
  }))].sort();
  return heading('Asset library','Find launch creative, review versions and see what the landing page uses.') +
    '<section class="panel fields">' + input('Search by name, tag, owner or campaign','assetQuery',assetQuery,'search','data-filter="assetQuery"') +
    select('Folder','assetFolder',option('','All folders') + folders.map(f => option(f,f,assetFolder)).join(''),'data-filter="assetFolder"') +
    select('Approval status','assetState',option('','All statuses') + ['Draft','Review','Approved','Rejected'].map(s => option(s,s,assetState)).join(''),'data-filter="assetState"') +
    '</section><div class="asset-grid" id="assetResults">' + assetCards() + '</div>';
}

function content() {
  const page = state.page;
  const creative = state.assets.find(a => a.id === page.asset);
  const draftVersion = creative?.versions.find(v => v.number === page.version);
  const shown = previewMode === 'Published' ? page.published : { ...page,file:draftVersion?.file };
  const preview = shown ? `<article class="preview">${shown.file ? '<img src="' + assetUrl(shown.file) + '" alt="Moss & Lime body-wash creative">' : ''}
    <div><small>JAL &amp; GROVE · BODY CARE</small><h3>${esc(shown.headline)}</h3><p>${esc(shown.body)}</p><span class="preview-cta">${esc(shown.cta)}</span></div></article>` : '<p class="muted">There is no published snapshot yet.</p>';
  return heading('Landing page','Edit product content, route it for approval and publish a versioned snapshot.') +
    '<div class="split">' + panel('Content editor', `<p>Workflow status ${status(page.status)} <small>Selected asset v${page.version} · ${esc(campaignName(page.campaign))}</small></p>` +
      (page.feedback ? '<p class="muted">' + esc(page.feedback) + '</p>' : '') +
      form('savePage',input('Headline','headline',page.headline,'text','required maxlength="140"') + area('Body','body',page.body) +
        input('CTA label','cta',page.cta,'text','required maxlength="55"') +
        select('DAM creative','asset',state.assets.map(a => option(a.id,a.name + ' · v' + latest(a).number + ' · ' + a.status,page.asset)).join('')) +
        button('Save draft','secondary'),'fields') +
      '<div class="actions">' +
      (['Draft','Rejected'].includes(page.status) ? decide('pageStatus','','Submit page for review','status','Review') : '') +
      (page.status === 'Review' ? form('pageStatus',input('Content review notes','feedback','','text','maxlength="300"') + '<div class="actions"><button name="status" value="Approved">Approve page</button><button class="secondary" name="status" value="Rejected">Reject page</button></div>') : '') +
      (page.status === 'Approved' ? decide('pageStatus','','Publish page','status','Published') : '') + '</div>') +
    panel('Landing page preview',select('Preview mode','previewMode',['Draft','Published'].map(x => option(x,x,previewMode)).join(''),'data-filter="previewMode"') + (shown ? '<p><small>Preview campaign · ' + esc(campaignName(shown.campaign)) + ' · asset v' + shown.version + '</small></p>' : '<br>') + preview) + '</div>';
}

function performance() {
  const all = rows(state,scenario);
  const figures = all.filter(r => period === 'All months' || period === r.month);
  const observed = figures.filter(r => Object.hasOwn(state.actuals,r.id));
  const totals = kpis(figures);
  const flagged = observed.filter(r => kpis([r]).cpa !== null && kpis([r]).cpa > state.campaigns.find(c => c.id === r.campaign).cpa).sort((a,b) =>
    (kpis([b]).cpa / state.campaigns.find(c => c.id === b.campaign).cpa) -
    (kpis([a]).cpa / state.campaigns.find(c => c.id === a.campaign).cpa))[0];
  const flag = flagged ? `<div class="callout"><strong>${esc(flagged.name)} exceeded its target CPA</strong><br>${monthName(flagged.month)} actual ${money(kpis([flagged]).cpa)} vs target ${money(state.campaigns.find(c => c.id === flagged.campaign).cpa)}. Review attributed results and propose a transfer between allocations in a later month.</div>` : '';
  const channelRows = channels.map(c => {
    const m = kpis(figures.filter(r => r.channel === c));
    return [esc(c),money(m.baseline),money(m.planned),money(m.spend),count.format(m.impressions),count.format(m.clicks),count.format(m.conversions),money(m.revenue),pct(m.ctr),pct(m.cvr),money(m.cpa),multiple(m.roas),pct(m.roi),money(m.baselineVariance),money(m.variance)];
  });
  const eligible = allApproved().filter(l => ['Active','Complete'].includes(state.campaigns.find(c => c.id === l.campaign).status));
  const line = eligible.find(l => l.id === actualLine) ?? eligible[0];
  const reading = line ? state.actuals[line.id] : null;
  const actualForm = line ? form('recordActuals', select('Campaign / month','id',approvedOptions(eligible,line.id),'data-filter="actualLine"') +
    number('Actual spend (₹)','spend',reading?.spend ?? '') + number('Impressions','impressions',reading?.impressions ?? '') +
    number('Clicks','clicks',reading?.clicks ?? '') + number('Conversions','conversions',reading?.conversions ?? '') +
    number('Attributed revenue (₹)','revenue',reading?.revenue ?? '') + button('Save actuals'),'fields') : '<p>Start an approved campaign to record actuals.</p>';
  return heading('Launch performance','Compare actuals with the plan and move budget toward stronger campaigns.') +
    '<div class="fields panel">' + select('Reporting period','period',option('All months','All months',period) + monthOptions(period),'data-filter="period"') + scenarioControl + '</div>' +
    '<div class="metrics">' + stat('Actual spend',money(totals.spend),pct(totals.utilization) + ' of approved plan') +
    stat('Attributed revenue',money(totals.revenue),multiple(totals.roas) + ' return on ad spend') + stat('Marketing ROI',pct(totals.roi),'55% contribution before ad spend') +
    stat('Unspent budget',money(totals.variance),money(totals.planned) + ' revised allocation') +
    stat('Forecast revenue',money(sum(figures,'forecastRevenue')),scenario + ' scenario') + '</div>' +
    flag + panel('Channel performance',table(['Channel','Original approved','Revised allocation','Actual spend','Impressions','Clicks','Conversions','Revenue','CTR','CVR','CPA','ROAS','ROI','Original less actual','Revised less actual'],channelRows)) +
    panel('Campaign actuals vs plan',table(['Campaign','Month','Original approved','Revised allocation','Actual spend','Actual / revised target conversions','Conversion variance','Actual / revised target revenue','Revenue variance','Forecast revenue','CPA','ROAS'],figures.map(r => [
      esc(r.name),monthName(r.month),money(r.baseline),money(r.amount),Object.hasOwn(state.actuals,r.id) ? money(r.spend) : '—',
      Object.hasOwn(state.actuals,r.id) ? count.format(r.conversions) + ' / ' + count.format(r.target) : '— / ' + count.format(r.target),
      Object.hasOwn(state.actuals,r.id) ? count.format(r.conversions - r.target) : '—',
      (Object.hasOwn(state.actuals,r.id) ? money(r.revenue) : '—') + ' / ' + money(r.targetRevenue),Object.hasOwn(state.actuals,r.id) ? money(r.revenue-r.targetRevenue) : '—',money(r.forecastRevenue),money(kpis([r]).cpa),multiple(kpis([r]).roas),
    ]))) + '<div class="split">' +
    panel('Record campaign actuals','<p class="muted">Enter cumulative monthly figures. Saving replaces the prior figures for this line.</p>' + actualForm) +
    panel('Reallocate budget','<p class="muted">Propose a same-month transfer. Approved transfers update both revised allocations and the forecast. Months with tasks must retain funding.</p>' + transferForm()) + '</div>' +
    panel('Budget transfer register', transferQueue()) +
    '<details><summary>Metric definitions</summary><p>CTR = clicks ÷ impressions. CVR = conversions ÷ clicks. CPA = spend ÷ conversions. ROAS = attributed revenue ÷ spend. Illustrative marketing ROI = (attributed revenue × ' + pct(margin) + ' − media spend) ÷ media spend. Original approved is each line’s first approved amount. Revised allocation includes approved transfers. Unspent budget = revised allocation − actual spend. Totals use summed numerators and denominators.</p></details>';
}

const pages = { performance, planning, campaigns, assets, content };
const success = {
  createCampaign:'Campaign brief created.',requestBudget:'Budget submitted for review.',decideBudget:'Budget decision saved.',
  campaignStatus:'Campaign status updated.',addTask:'Task assigned.',completeTask:'Task completed.',recordActuals:'Actuals saved.',
  proposeTransfer:'Transfer submitted for review.',decideTransfer:'Transfer decision saved.',reviseAsset:'New draft asset version saved.',
  assetStatus:'Creative status updated.',savePage:'Content draft saved.',pageStatus:'Page status updated.',
};

function show(message, error = false) {
  banner.textContent = message;
  banner.dataset.error = String(error);
  banner.hidden = !message;
}

function persist() {
  try { localStorage.setItem(key,JSON.stringify(state)); storageWarning = ''; }
  catch { storageWarning = 'Browser storage is unavailable. Changes will last until this page closes.'; }
}

function render(focus = false) {
  const route = location.hash.slice(1);
  const page = Object.hasOwn(pages,route) ? route : 'performance';
  for (const link of document.querySelectorAll('nav a')) {
    if (link.hash === '#' + page) link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
  view.innerHTML = pages[page]();
  fillDependencies();
  if (focus) view.querySelector('h1').focus({preventScroll:true});
}

view.addEventListener('submit', event => {
  event.preventDefault();
  const target = event.target;
  const fields = Object.fromEntries(new FormData(target,event.submitter));
  try {
    const previous = state;
    state = apply(state,{ ...fields,type:target.dataset.action });
    if (fields.from) [transferFrom, transferTo] = [fields.from,fields.to];
    if (target.dataset.action === 'pageStatus' && fields.status === 'Published') previewMode = 'Published';
    if (target.dataset.action === 'savePage') previewMode = 'Draft';
    if (state !== previous) persist();
    render();
    show(success[target.dataset.action] + (storageWarning ? ' ' + storageWarning : ''));
  } catch (error) {
    show(error.message,true);
    banner.scrollIntoView({block:'nearest'});
  }
});

view.addEventListener('input', event => {
  if (event.target.dataset.filter !== 'assetQuery') return;
  assetQuery = event.target.value;
  document.querySelector('#assetResults').innerHTML = assetCards();
});

view.addEventListener('change', event => {
  const filter = event.target.dataset.filter;
  const value = event.target.value;
  if (event.target.id === 'taskCampaign') fillDependencies();
  if (!filter || filter === 'assetQuery') return;
  if (filter === 'scenario') scenario = value;
  if (filter === 'period') period = value;
  if (filter === 'actualLine') actualLine = value;
  if (filter === 'assetFolder') assetFolder = value;
  if (filter === 'assetState') assetState = value;
  if (filter === 'previewMode') previewMode = value;
  render();
  view.querySelector('[data-filter="' + filter + '"]')?.focus({preventScroll:true});
});

window.addEventListener('hashchange', () => { show(storageWarning); render(true); window.scrollTo(0,0); });
document.querySelector('#reset').addEventListener('click', () => {
  if (!window.confirm('Reset all local demo changes to the synthetic dataset?')) return;
  state = seed();
  scenario = 'Base';
  period = 'All months';
  actualLine = 'S0';
  assetQuery = assetFolder = assetState = '';
  transferFrom = 'S2';
  transferTo = 'H2';
  previewMode = 'Draft';
  persist();
  location.hash = 'performance';
  render();
  show(storageWarning || 'Synthetic dataset restored.');
});

render();
show(storageWarning);
