export const formatCurrency = (amount, currency = 'INR') => {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 2,
  }).format(amount);
};

export const formatDate = (dateString) => {
  const date = new Date(dateString);
  return new Intl.DateTimeFormat('en-IN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date);
};

export const getConfidenceColor = (confidence) => {
  if (confidence >= 0.8) return 'text-emerald-600';
  if (confidence >= 0.6) return 'text-amber-600';
  return 'text-rose-600';
};

export const getConfidenceBadge = (confidence) => {
  if (confidence >= 0.8) return 'bg-emerald-100 text-emerald-700 border border-emerald-200';
  if (confidence >= 0.6) return 'bg-amber-100 text-amber-700 border border-amber-200';
  return 'bg-rose-100 text-rose-700 border border-rose-200';
};

export const categories = [
  'Dining',
  'Entertainment',
  'Fuel',
  'Groceries',
  'Healthcare',
  'Insurance',
  'Investment',
  'Shopping',
  'Transfer',
  'Travel',
  'Utilities',
  'Education',
  'Others',
];

export const getCategoryColor = (category) => {
  const colors = {
    Dining: '#EF4444',
    Entertainment: '#8B5CF6',
    Fuel: '#F59E0B',
    Groceries: '#10B981',
    Healthcare: '#EC4899',
    Insurance: '#6366F1',
    Investment: '#14B8A6',
    Shopping: '#3B82F6',
    Transfer: '#06B6D4',
    Travel: '#F97316',
    Utilities: '#6B7280',
    Education: '#84CC16',
    Others: '#64748B',
  };
  return colors[category] || '#64748B';
};
