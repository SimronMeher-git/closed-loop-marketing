import { months, channels, scenarios, seed } from './seed.js';

export const margin = 0.55;
const fail = message => { throw new Error(message); };
const required = (value, label) => {
  if (typeof value !== 'string' || !value.trim()) fail(label + ' is required.');
  return value.trim();
};
const integer = (value, label, min = 0) => {
  if (value === '' || value === null || !Number.isSafeInteger(Number(value)) || Number(value) < min || Number(value) > 1e10) {
    fail(label + ' must be a whole number from ' + min + ' to 10 billion.');
  }
  return Number(value);
};
const find = (list, id, type) => list.find(item => item.id === id) ?? fail(type + ' could not be found.');
const check = (condition, message) => { if (!condition) fail(message); };

export const latest = asset => asset.versions.at(-1);
export const approved = state => state.lines.filter(line => line.status === 'Approved');
export const sum = (rows, key) => rows.reduce((total, row) => total + row[key], 0);
export const budget = state => sum(approved(state), 'amount');
export const capacityUsed = (state, owner, month) => sum(state.tasks.filter(task => task.owner === owner && task.due.startsWith(month)), 'hours');

export function restore(saved) {
  if (saved?.version === 2) return saved;
  const initial = seed();
  if (saved?.version !== 1) return initial;

  const state = structuredClone(saved);
  const byId = new Map(approved(state).map(line => [line.id, line]));
  for (const line of byId.values()) line.baseline = line.amount;
  for (const transfer of state.transfers.filter(item => item.status === 'Approved')) {
    byId.get(transfer.from).baseline += transfer.amount;
    byId.get(transfer.to).baseline -= transfer.amount;
  }
  const seededAssets = new Map(initial.assets.map(asset => [asset.id, latest(asset).campaign]));
  for (const asset of state.assets) {
    for (const version of asset.versions) version.campaign = seededAssets.get(asset.id) ?? '';
  }
  for (const page of [state.page, state.page.published].filter(Boolean)) {
    page.campaign = state.assets.find(asset => asset.id === page.asset)
      ?.versions.find(version => version.number === page.version)?.campaign ?? '';
  }
  state.version = 2;
  return state;
}

export const fundedMonth = (state, campaign, month) =>
  approved(state).some(line => line.campaign === campaign && line.month === month && line.amount > 0);

export function rows(state, scenario = 'Base') {
  const assumptions = scenarios[scenario];
  return approved(state).map(line => {
    const campaign = find(state.campaigns, line.campaign, 'Campaign');
    const actual = state.actuals[line.id] ?? { spend: 0, impressions: 0, clicks: 0, conversions: 0, revenue: 0 };
    const remaining = line.amount - actual.spend;
    const incremental = Math.floor(remaining / (campaign.cpa * assumptions.cpa));
    return {
      ...line, name: campaign.name, channel: campaign.channel, ...actual, remaining,
      target: Math.floor(line.amount / campaign.cpa),
      targetRevenue: Math.floor(line.amount / campaign.cpa) * campaign.aov,
      forecastConversions: actual.conversions + incremental,
      forecastRevenue: actual.revenue + Math.round(incremental * campaign.aov * assumptions.aov),
    };
  });
}

export function kpis(records) {
  const spend = sum(records, 'spend');
  const clicks = sum(records, 'clicks');
  const impressions = sum(records, 'impressions');
  const conversions = sum(records, 'conversions');
  const revenue = sum(records, 'revenue');
  const planned = sum(records, 'amount');
  const baseline = sum(records, 'baseline');
  return {
    spend, clicks, impressions, conversions, revenue, baseline, planned,
    revision: planned - baseline, baselineVariance: baseline - spend, variance: planned - spend,
    utilization: planned ? spend / planned : null, ctr: impressions ? clicks / impressions : null,
    cvr: clicks ? conversions / clicks : null, cpa: conversions ? spend / conversions : null,
    roas: spend ? revenue / spend : null, roi: spend ? (revenue * margin - spend) / spend : null,
  };
}

function checkTransfer(state, from, to, amount) {
  check(from.id !== to.id && from.month === to.month, 'Select two different budget lines in the same month.');
  check(from.status === 'Approved' && to.status === 'Approved', 'Both budget lines must be approved.');
  const remaining = from.amount - amount;
  check(remaining >= (state.actuals[from.id]?.spend ?? 0), 'Transfer exceeds the source budget remaining after actual spend.');
  check(remaining > 0 || !state.tasks.some(task => task.campaign === from.campaign && task.due.startsWith(from.month)),
    'Transfer would leave campaign tasks unfunded. Keep a positive allocation in the source month.');
}

function pageAsset(state) {
  const asset = find(state.assets, state.page.asset, 'Asset');
  const version = latest(asset);
  check(asset.status === 'Approved' && version.number === state.page.version, 'Select and save the current approved asset version.');
  return version;
}

export function apply(state, action) {
  const next = structuredClone(state);
  const id = prefix => prefix + next.nextId++;
  switch (action.type) {
    case 'createCampaign': {
      const name = required(action.name, 'Campaign name');
      check(!next.campaigns.some(c => c.name.toLowerCase() === name.toLowerCase()), 'Campaign name already exists.');
      check(channels.includes(action.channel), 'Choose a channel.');
      next.campaigns.push({ id: id('P'), name, channel: action.channel, objective: required(action.objective, 'Brief / objective'), cpa: integer(action.cpa, 'Target CPA', 1), aov: integer(action.aov, 'Order value', 1), status: 'Draft' });
      break;
    }
    case 'requestBudget': {
      find(next.campaigns, action.campaign, 'Campaign');
      check(months.includes(action.month), 'Choose a launch month.');
      check(!next.lines.some(line => line.campaign === action.campaign && line.month === action.month && line.status !== 'Rejected'), 'This campaign already has a budget line for this month.');
      const amount = integer(action.amount, 'Allocation', 1);
      check(amount <= next.ceiling - budget(next), 'Allocation exceeds the remaining approved portfolio ceiling.');
      next.lines.push({ id: id('B'), campaign: action.campaign, month: action.month, amount, status: 'Review' });
      break;
    }
    case 'decideBudget': {
      const line = find(next.lines, action.id, 'Budget line');
      check(line.status === 'Review' && ['Approved','Rejected'].includes(action.decision), 'Only a pending budget can be approved or rejected.');
      if (action.decision === 'Approved') {
        check(budget(next) + line.amount <= next.ceiling, 'Approval would exceed the ₹75 lakh ceiling.');
        line.baseline = line.amount;
      }
      line.status = action.decision;
      const campaign = find(next.campaigns, line.campaign, 'Campaign');
      if (line.status === 'Approved' && ['Draft','Rejected'].includes(campaign.status)) campaign.status = 'Approved';
      if (line.status === 'Rejected' && campaign.status === 'Draft') campaign.status = 'Rejected';
      break;
    }
    case 'campaignStatus': {
      const campaign = find(next.campaigns, action.id, 'Campaign');
      check((campaign.status === 'Approved' && action.status === 'Active') ||
        (campaign.status === 'Active' && action.status === 'Complete'), 'Campaign status transition is unavailable.');
      check(action.status !== 'Active' || approved(next).some(line => line.campaign === campaign.id && line.amount > 0), 'Campaign needs a funded allocation to start.');
      check(action.status !== 'Complete' || next.tasks.filter(task => task.campaign === campaign.id).every(task => task.status === 'Done'), 'Complete campaign tasks before closing.');
      campaign.status = action.status;
      break;
    }
    case 'addTask': {
      const campaign = find(next.campaigns, action.campaign, 'Campaign');
      check(['Approved','Active'].includes(campaign.status), 'Campaign must be approved or active.');
      const owner = next.owners.find(item => item.name === action.owner) ?? fail('Choose an owner.');
      const month = action.due?.slice(0, 7);
      const date = new Date(action.due);
      check(/^\d{4}-\d{2}-\d{2}$/.test(action.due) && Number.isFinite(date.valueOf()) && date.toISOString().slice(0,10) === action.due, 'Enter a valid due date.');
      check(fundedMonth(next, campaign.id, month), 'The deadline must be in a funded campaign month.');
      const hours = integer(action.hours, 'Planned hours', 1);
      check(capacityUsed(next, owner.name, month) + hours <= owner.capacity, owner.name + ' does not have enough capacity in ' + month + '.');
      if (action.dependency) {
        const dependency = find(next.tasks, action.dependency, 'Predecessor');
        check(dependency.campaign === campaign.id && dependency.due <= action.due, 'Predecessor must belong to the campaign and be due no later than this task.');
      }
      next.tasks.push({ id: id('T'), campaign: campaign.id, title: required(action.title, 'Task title'), owner: owner.name, due: action.due, hours, dependency: action.dependency || '', status: 'To do' });
      break;
    }
    case 'completeTask': {
      const task = find(next.tasks, action.id, 'Task');
      check(task.status === 'To do', 'Task is already done.');
      check(fundedMonth(next, task.campaign, task.due.slice(0, 7)), 'Restore a positive allocation to this campaign month before completing the task.');
      check(!task.dependency || find(next.tasks, task.dependency, 'Predecessor').status === 'Done', 'Complete the predecessor first.');
      task.status = 'Done';
      break;
    }
    case 'recordActuals': {
      const line = find(next.lines, action.id, 'Budget line');
      const campaign = find(next.campaigns, line.campaign, 'Campaign');
      check(line.status === 'Approved' && ['Active','Complete'].includes(campaign.status), 'Actuals require an approved line on an active or completed campaign.');
      const actual = {};
      for (const key of ['spend','impressions','clicks','conversions','revenue']) actual[key] = integer(action[key], key[0].toUpperCase() + key.slice(1));
      check(actual.spend <= line.amount, 'Actual spend exceeds the approved line budget.');
      check(actual.conversions <= actual.clicks && actual.clicks <= actual.impressions, 'The funnel requires impressions ≥ clicks ≥ conversions.');
      check(actual.conversions > 0 || actual.revenue === 0, 'Revenue requires at least one conversion.');
      next.actuals[line.id] = actual;
      break;
    }
    case 'proposeTransfer': {
      const from = find(next.lines, action.from, 'Source budget');
      const to = find(next.lines, action.to, 'Destination budget');
      const amount = integer(action.amount, 'Transfer', 1);
      checkTransfer(next, from, to, amount);
      next.transfers.push({ id: id('X'), from: from.id, to: to.id, amount, reason: required(action.reason, 'Decision rationale'), status: 'Review' });
      break;
    }
    case 'decideTransfer': {
      const transfer = find(next.transfers, action.id, 'Transfer');
      check(transfer.status === 'Review' && ['Approved','Rejected'].includes(action.decision), 'Only pending transfers can be decided.');
      if (action.decision === 'Approved') {
        const from = find(next.lines, transfer.from, 'Source budget');
        const to = find(next.lines, transfer.to, 'Destination budget');
        checkTransfer(next, from, to, transfer.amount);
        from.amount -= transfer.amount;
        to.amount += transfer.amount;
      }
      transfer.status = action.decision;
      break;
    }
    case 'reviseAsset': {
      const asset = find(next.assets, action.id, 'Asset');
      const tags = required(action.tags, 'Tags').split(',').map(tag => tag.trim().toLowerCase()).filter(Boolean);
      check(tags.length && tags.every(tag => /^[a-z0-9 -]+$/.test(tag)), 'Use comma-separated tags containing letters, numbers, spaces or hyphens.');
      const file = required(action.file, 'Creative');
      check(['hero.webp','social.webp','detail.webp'].includes(file), 'Choose a bundled creative.');
      const campaign = action.campaign ?? latest(asset).campaign;
      find(next.campaigns, campaign, 'Creative campaign');
      asset.tags = [...new Set(tags)].join(', ');
      asset.versions.push({ number: latest(asset).number + 1, file, campaign, tags: asset.tags, note: required(action.note, 'Version note'), feedback: '' });
      asset.status = 'Draft';
      break;
    }
    case 'assetStatus': {
      const asset = find(next.assets, action.id, 'Asset');
      check((['Draft','Rejected'].includes(asset.status) && action.status === 'Review') ||
        (asset.status === 'Review' && ['Approved','Rejected'].includes(action.status)), 'Asset status transition is unavailable.');
      if (action.status !== 'Review') latest(asset).feedback = required(action.feedback, 'Creative review feedback');
      asset.status = action.status;
      break;
    }
    case 'savePage': {
      const asset = find(next.assets, action.asset, 'Asset');
      const version = latest(asset);
      next.page = { ...next.page, headline: required(action.headline, 'Headline'), body: required(action.body, 'Body'), cta: required(action.cta, 'CTA'), asset: asset.id, version: version.number, campaign: version.campaign, status: 'Draft', feedback: '' };
      break;
    }
    case 'pageStatus': {
      const page = next.page;
      if (action.status === 'Review') check(['Draft','Rejected'].includes(page.status), 'Only a draft can be submitted.');
      if (['Approved','Rejected'].includes(action.status)) {
        check(page.status === 'Review', 'Content must be in review.');
        if (action.status === 'Approved') pageAsset(next);
        page.feedback = action.status === 'Rejected' ? required(action.feedback, 'Content review feedback') : String(action.feedback ?? '');
      }
      if (action.status === 'Published') {
        check(page.status === 'Approved', 'Content must be approved before publishing.');
        const version = pageAsset(next);
        page.published = { headline: page.headline, body: page.body, cta: page.cta, asset: page.asset, version: page.version, campaign: version.campaign, file: version.file };
      }
      check(['Review','Approved','Rejected','Published'].includes(action.status), 'Choose a valid content status.');
      page.status = action.status;
      break;
    }
    default: fail('Unknown action.');
  }
  return next;
}
