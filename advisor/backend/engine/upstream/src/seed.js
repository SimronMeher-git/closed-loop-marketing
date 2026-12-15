export const months = ['2027-01', '2027-02', '2027-03'];
export const channels = ['Paid Social', 'Paid Search', 'Creators'];
export const scenarios = {
  Base: { cpa: 1, aov: 1 },
  Optimistic: { cpa: 0.85, aov: 1.08 },
  Pessimistic: { cpa: 1.2, aov: 0.92 },
};

export function seed() {
  return {
    version: 2,
    ceiling: 7500000,
    nextId: 20,
    campaigns: [
      { id: 'social', name: 'Discovery Reels', channel: 'Paid Social', objective: 'Introduce Moss & Lime to new buyers through short-form video.', cpa: 480, aov: 850, status: 'Active' },
      { id: 'search', name: 'High-Intent Search', channel: 'Paid Search', objective: 'Convert shoppers actively searching for body wash.', cpa: 320, aov: 920, status: 'Active' },
      { id: 'creator', name: 'Creator First Look', channel: 'Creators', objective: 'Build trial through creator-led product demonstrations.', cpa: 565, aov: 900, status: 'Active' },
    ],
    lines: [
      ...[900000, 900000, 900000].map((amount, i) => ({ id: 'S'+i, campaign: 'social', month: months[i], amount, baseline: amount, status: 'Approved' })),
      ...[800000, 900000, 1000000].map((amount, i) => ({ id: 'H'+i, campaign: 'search', month: months[i], amount, baseline: amount, status: 'Approved' })),
      ...[500000, 400000, 400000].map((amount, i) => ({ id: 'C'+i, campaign: 'creator', month: months[i], amount, baseline: amount, status: 'Approved' })),
    ],
    owners: [
      { name: 'Asha · Brand', capacity: 60 },
      { name: 'Kabir · Creative', capacity: 48 },
      { name: 'Meera · Growth', capacity: 64 },
    ],
    tasks: [
      { id: 'T1', campaign: 'social', title: 'Approve launch brief', owner: 'Asha · Brand', due: '2027-01-06', hours: 8, dependency: '', status: 'Done' },
      { id: 'T2', campaign: 'social', title: 'Edit discovery reels', owner: 'Kabir · Creative', due: '2027-01-12', hours: 24, dependency: 'T1', status: 'Done' },
      { id: 'T3', campaign: 'search', title: 'Refresh high-intent keyword set', owner: 'Meera · Growth', due: '2027-03-10', hours: 18, dependency: '', status: 'To do' },
    ],
    assets: [
      { id: 'hero', name: 'Moss & Lime hero', folder: 'Launch / Web', owner: 'Kabir · Creative', tags: 'moss-lime, hero, owned', status: 'Approved', versions: [{ number: 1, file: 'hero.webp', campaign: 'search', note: 'Launch master', feedback: 'Approved for owned web.' }] },
      { id: 'social-card', name: 'Discovery creative', folder: 'Launch / Paid Social', owner: 'Kabir · Creative', tags: 'moss-lime, reels, paid-social', status: 'Review', versions: [{ number: 1, file: 'social.webp', campaign: 'social', note: 'First review', feedback: '' }] },
      { id: 'texture', name: 'Product texture', folder: 'Launch / Web / Detail', owner: 'Kabir · Creative', tags: 'moss-lime, product-detail, owned', status: 'Draft', versions: [{ number: 1, file: 'detail.webp', campaign: 'creator', note: 'Studio detail', feedback: '' }] },
    ],
    page: { headline: 'A fresh start for your shower', body: 'Meet Moss & Lime body wash from Jal & Grove. A bright lime scent and a crisp green finish for your daily routine.', cta: 'Explore Moss & Lime', asset: 'hero', version: 1, campaign: 'search', status: 'Draft', feedback: '', published: null },
    actuals: {
      S0: { spend: 780000, impressions: 1600000, clicks: 14500, conversions: 900, revenue: 765000 },
      H0: { spend: 710000, impressions: 910000, clicks: 24500, conversions: 2550, revenue: 2346000 },
      C0: { spend: 450000, impressions: 880000, clicks: 12800, conversions: 820, revenue: 738000 },
    },
    transfers: [],
  };
}
